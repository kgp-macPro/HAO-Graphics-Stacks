#!/usr/bin/env python3
"""Guarded userspace overlay snapshots: native bless --deploy / --rollback."""
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
import argparse,ctypes,fcntl,hashlib,importlib.util,json,os,platform,plistlib,stat,subprocess,sys,tempfile

FORMAT=1
DEFAULT_ROOTS=('System/Library/Extensions','System/Library/KernelCollections',
               'System/Library/PrivateFrameworks/RenderBox.framework','usr/lib/hao')
VERSION='System/Library/CoreServices/SystemVersion.plist'
DENIED=('System/Library/KernelCollections','System/Library/PrelinkedKernels',
        'System/Library/CoreServices/boot.efi','System/Cryptexes','usr/lib/dyld')

def require(ok,message):
    if not ok: raise RuntimeError(message)

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for data in iter(lambda:stream.read(1<<20),b''): h.update(data)
    return h.hexdigest()

def run(*args):
    r=subprocess.run([str(x) for x in args],capture_output=True)
    require(r.returncode==0,'command failed: '+str(args[0])+'\n'+(r.stdout+r.stderr).decode(errors='replace'))
    return r.stdout

def disk(*args): return plistlib.loads(run('/usr/sbin/diskutil',*args))
def snapshots(point): return disk('apfs','listSnapshots',point,'-plist')['Snapshots']

def selected(rows):
    found=[r for r in rows if r.get('RootTo')]
    require(len(found)==1,'next-boot snapshot is ambiguous')
    return found[0]

def find_snapshot(rows,identity):
    found=[r for r in rows if r['SnapshotUUID'].upper()==identity['SnapshotUUID'].upper()]
    require(len(found)==1 and found[0]['SnapshotXID']==identity['SnapshotXID'],'recorded fallback UUID/XID is missing or different')
    if identity.get('SnapshotName'): require(found[0]['SnapshotName']==identity['SnapshotName'],'fallback name differs')
    return found[0]

def relative(value):
    p=Path(value)
    require(not p.is_absolute() and '..' not in p.parts and str(p) not in ('','.','/'),'expected a relative System path: '+str(value))
    return p.as_posix()

def userspace_path(value):
    p=relative(value)
    require(p.startswith(('System/','usr/lib/')),'overlay contains a Data/EFI path: '+p)
    require(not any(part.endswith('.kext') for part in Path(p).parts),'kernel-extension writes require image/BootKC integration: '+p)
    require(not any(p==d or p.startswith(d+'/') for d in DENIED),'boot/kernel/cryptex path is outside this tool: '+p)
    return p

def containers(paths):
    result=set()
    for value in paths:
        parts=Path(value).parts
        for i,part in enumerate(parts):
            if part.endswith(('.framework','.bundle','.app')):
                result.add(Path(*parts[:i+1]).as_posix());break
    return sorted(result)

def facts():
    root=disk('info','-plist','/')
    require(root.get('APFSSnapshot') and root.get('APFSVolumeGroupID'),'run preparation on the intended booted APFS Golden Gate system')
    all_containers=disk('apfs','list','-plist')['Containers']
    matches=[]
    for c in all_containers:
        if c['ContainerReference']!=root['APFSContainerReference']:continue
        for v in c['Volumes']:
            if 'System' not in v.get('Roles',[]):continue
            info=disk('info','-plist',v['DeviceIdentifier'])
            if info.get('APFSVolumeGroupID')==root['APFSVolumeGroupID']:matches.append((c,v,info))
    require(len(matches)==1,'cannot identify the running System backing volume')
    c,v,info=matches[0]
    return {'system_uuid':v['APFSVolumeUUID'],'group_uuid':root['APFSVolumeGroupID'],
            'container_uuid':c['APFSContainerUUID'],'system_device':v['DeviceIdentifier'],
            'root_uuid':root['APFSSnapshotUUID'],'root_name':root['APFSSnapshotName']}

def target(plan):
    matches=[]
    for c in disk('apfs','list','-plist')['Containers']:
        for v in c['Volumes']:
            if v.get('APFSVolumeUUID','').upper()==plan['target']['system_uuid'].upper():matches.append((c,v))
    require(len(matches)==1,'recorded System volume is missing or ambiguous')
    c,v=matches[0];info=disk('info','-plist',v['DeviceIdentifier'])
    require('System' in v.get('Roles',[]) and c['APFSContainerUUID']==plan['target']['container_uuid']
            and info.get('APFSVolumeGroupID')==plan['target']['group_uuid'],'target System/container/group identity differs')
    preboot=[p for p in c['Volumes'] if 'Preboot' in p.get('Roles',[])]
    require(len(preboot)==1,'target Preboot volume is ambiguous')
    return v['DeviceIdentifier'],preboot[0]['DeviceIdentifier']

def write_prerequisites():
    require(platform.machine()=='x86_64' and os.geteuid()==0,'use sudo on the Intel maintenance/build host')
    value=ctypes.c_uint32(0);lib=ctypes.CDLL('/usr/lib/libSystem.B.dylib')
    require(lib.csr_get_active_config(ctypes.byref(value))==0 and value.value&0x802==0x802,
            'existing HAO filesystem/authenticated-root prerequisites are not met; do not relax settings to force this operation')

@contextmanager
def mounted(device,point,*,snapshot=None,writable=False):
    info=disk('info','-plist',device);previous=info.get('MountPoint');restore=False
    if snapshot:
        require(not writable,'snapshot views must be read-only')
        root=disk('info','-plist','/')
        if (root.get('APFSSnapshot') and snapshot.get('SnapshotUUID') and
                root.get('APFSSnapshotUUID','').upper()==snapshot['SnapshotUUID'].upper()):
            require(root.get('APFSSnapshotName')==snapshot['SnapshotName'],
                    'booted snapshot name differs from requested snapshot')
            require(root.get('APFSVolumeGroupID') and root.get('APFSContainerReference') and
                    root['APFSVolumeGroupID']==info.get('APFSVolumeGroupID') and
                    root['APFSContainerReference']==info.get('APFSContainerReference') and
                    not root.get('WritableVolume'),
                    'booted snapshot does not match the read-only target System group/container')
            yield Path('/');return
    if not snapshot and previous:
        if not writable:
            yield Path(previous);return
        require(previous!='/' and not info.get('WritableVolume'),'backing System is already mounted writable; stop other work first')
        run('/usr/sbin/diskutil','unmount',device);restore=True
    point.mkdir(mode=0o700)
    # Match the earlier X299 mount helper: diskutil registers a read-only
    # backing volume with Disk Arbitration; mount_apfs handles snapshots/RW.
    if not snapshot and not writable:
        args=['/usr/sbin/diskutil','mount','readOnly','-mountOptions','nobrowse','-mountPoint',point,device]
    else:
        args=['/sbin/mount_apfs']
        if snapshot:args+=['-s',snapshot['SnapshotName']]
        args+=['-o','rw,nobrowse' if writable else 'rdonly,nobrowse','/dev/'+device,point]
    try:
        run(*args)
        try:
            lines=[l for l in run('/sbin/mount').decode().splitlines() if ' on '+str(point)+' ' in l]
            require(len(lines)==1,'mount not found')
            if snapshot:require(snapshot['SnapshotName'] in lines[0] and 'read-only' in lines[0],'wrong snapshot mount')
            else:
                actual=disk('info','-plist',point)
                require(actual['DeviceIdentifier']==device and bool(actual.get('WritableVolume'))==writable,'wrong backing-volume mount')
            yield point
        finally:run('/sbin/umount',point)
    finally:
        if restore:
            # Disk Arbitration may remove an empty /Volumes mount directory
            # after unmounting it on a maintenance host.
            Path(previous).mkdir(parents=True,exist_ok=True)
            run('/usr/sbin/diskutil','mount','readOnly','-mountOptions','nobrowse','-mountPoint',previous,device)

def file_flags(st):
    # Native Darwin inventories must always read the real BSD flags. Linux
    # supplies no st_flags; its offline transaction tests have no BSD flags.
    flags=st.st_flags if sys.platform=='darwin' else getattr(st,'st_flags',0)
    return flags&~0x20

def inventory(root,roots,files):
    paths=set(files)
    for rel in roots:
        start=root/rel
        if not start.exists() and not start.is_symlink():continue
        paths.add(rel)
        if start.is_dir() and not start.is_symlink():
            for directory,dirs,names in os.walk(start,followlinks=False):
                for name in dirs+names:paths.add((Path(directory)/name).relative_to(root).as_posix())
    result={}
    for rel in sorted(paths):
        path=root/rel
        if not path.exists() and not path.is_symlink():continue
        st=path.lstat();row={'mode':stat.S_IMODE(st.st_mode),'uid':st.st_uid,'gid':st.st_gid,'flags':file_flags(st)}
        if stat.S_ISLNK(st.st_mode):row.update(kind='link',target=os.readlink(path))
        elif stat.S_ISREG(st.st_mode):row.update(kind='file',sha256=sha(path))
        elif stat.S_ISDIR(st.st_mode):row.update(kind='dir')
        else:raise RuntimeError('unsupported file kind: '+rel)
        result[rel]=row
    return result

def same_outside(left,right,allowed):
    different=[p for p in sorted(set(left)|set(right)) if p not in allowed and left.get(p)!=right.get(p)]
    require(not different,'baseline/backing changed outside overlay scope: '+', '.join(different[:20]))

def strict(root,paths):
    for rel in paths:run('/usr/bin/codesign','--verify','--deep','--strict',root/rel)

def executable_present(root,rel):
    folder=root/rel;name=Path(rel).stem
    for info in (folder/'Contents/Info.plist',folder/'Resources/Info.plist',folder/'Versions/A/Resources/Info.plist'):
        if info.is_file():
            name=plistlib.loads(info.read_bytes()).get('CFBundleExecutable',name);break
    return any(p.is_file() for p in (folder/name,folder/'Versions/A'/name,folder/'Contents/MacOS'/name))

def signature_paths(root,paths):
    # OpenCL/OpenGL restoration can add signed libraries/resources to a
    # framework whose main image exists only in the system cache. Verify its
    # staged Mach-O libraries, not a nonexistent standalone framework image.
    return [p for p in paths if not (p.endswith('.framework') and not executable_present(root,p))]

def preboot_hashes(device,group,temp):
    with mounted(device,temp) as mount:
        base=mount/group
        names=['Library/Preferences/SystemConfiguration/com.apple.Boot.plist',VERSION,'System/Library/CoreServices/boot.efi',
               'boot/'+VERSION,'cryptex1/current/SystemVersion.plist']
        for section in ('boot/System/Library/KernelCollections','System/Library/KernelCollections'):
            folder=base/section
            if folder.is_dir():names += [(p.relative_to(base).as_posix()) for p in folder.glob('*.kc')]
        result={n:sha(base/n) for n in sorted(set(names)) if (base/n).is_file()}
        require(result and any(n.endswith('BootKernelExtensions.kc') for n in result),'target Preboot BootKC was not found')
        return result

def bless(root,uuid=None):
    # Proven X299 command form: never use apfs_systemsnapshot -r.
    args=['--snapshot',uuid] if uuid else ['--create-snapshot']
    run('/usr/sbin/bless','--folder',root/'System/Library/CoreServices','--bootefi',*args)
    row=selected(snapshots(root))
    if uuid:require(row['SnapshotUUID']==uuid,'requested snapshot UUID was not selected')
    return row

def load_lp(plan):
    src=Path(plan['hao_source'])
    require(sha(src/'livepatch.py')==plan['hao_sha256'],'HAO filesystem journal changed since --check')
    spec=importlib.util.spec_from_file_location('hao_snapshot_livepatch',src/'livepatch.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    overlays=[]
    rows=plan.get('inherited_overlays',[])+plan['overlays']
    for index,row in enumerate(rows):
        require(sha(Path(row['path'])/'manifest.json')==row['manifest_sha256'],'overlay manifest changed since --check')
        overlay=module.load_overlay(row['path'])
        for path in overlay['files']:userspace_path(path)
        require(not overlay.get('dirs'),'explicit directory edits are outside this userspace trial tool')
        if index<len(plan.get('inherited_overlays',[])):
            overlay=dict(overlay,files={p:m for p,m in overlay['files'].items() if p in row['keep']},inherited=True)
        overlays.append(overlay)
    # Earlier checked deployments may supply files missing from the restored
    # backing volume. A new overlay supersedes those paths explicitly; never
    # replay an older signed driver over the new one.
    later=set()
    for overlay in reversed(overlays):
        if overlay.get('inherited'):
            overlay['files']={p:m for p,m in overlay['files'].items() if p not in later}
        later.update(overlay['files'])
    return module,overlays

def new_plan(args):
    require(args.hao and args.overlay and args.fallback_uuid and args.fallback_xid is not None,'first --check requires --hao, --overlay, --fallback-uuid and --fallback-xid')
    t=facts();src=args.hao.resolve()/'tools/hao/src'
    require((src/'livepatch.py').is_file(),'HAO checkout lacks tools/hao/src/livepatch.py')
    fallback=find_snapshot(snapshots('/'),{'SnapshotUUID':args.fallback_uuid,'SnapshotXID':args.fallback_xid})
    plan={'format':FORMAT,'target':t,'fallback':fallback,'build':args.expected_build,
          'hao_source':str(src),'hao_sha256':sha(src/'livepatch.py'),
          'overlays':[{'path':str(p.resolve()),'manifest_sha256':sha(p.resolve()/'manifest.json')} for p in args.overlay]}
    if args.inherit_state:
        previous=json.loads((args.inherit_state/'plan.json').read_text())
        receipt=json.loads((args.inherit_state/'deployed.json').read_text())
        require(previous['format']==FORMAT and all(previous['target'][k]==t[k] for k in ('system_uuid','group_uuid','container_uuid')),'inherited state belongs to another System volume')
        require(receipt['candidate']['SnapshotUUID']==fallback['SnapshotUUID'],'inherited state is not the selected stable fallback')
        plan['inherited_overlays']=previous.get('inherited_overlays',[])+[
            dict(row,keep=sorted(json.loads((Path(row['path'])/'manifest.json').read_text())['files'])) for row in previous['overlays']]
        plan['inherited_from']=str(args.inherit_state.resolve())
    lp,overlays=load_lp(plan);paths=sorted({p for o in overlays for p in o['files']})
    plan['files']=sorted(set(paths+[VERSION,'usr/lib/dyld']))
    plan['roots']=sorted(set(DEFAULT_ROOTS)|set(containers(paths))|{relative(p) for p in args.preserve_dir})
    if args.inherit_state:
        plan['roots']=sorted(set(plan['roots'])|set(previous['roots']))
        plan['files']=sorted(set(plan['files'])|set(previous['files']))
    plan['signature_roots']=containers(paths)
    for overlay in overlays:
        for rel in overlay['files']:
            with (Path(overlay['folder'])/'files'/rel).open('rb') as stream:magic=stream.read(4)
            if magic in (b'\xcf\xfa\xed\xfe',b'\xfe\xed\xfa\xcf',b'\xce\xfa\xed\xfe',b'\xfe\xed\xfa\xce',b'\xca\xfe\xba\xbe',b'\xbe\xba\xfe\xca'):
                plan['signature_roots'].append(rel)
    plan['signature_roots']=sorted(set(plan['signature_roots']))
    plan['overlay_paths']=paths
    plan['new_overlay_paths']=sorted({p for o in overlays if not o.get('inherited') for p in o['files']})
    plan['prepared_at']=datetime.now().astimezone().isoformat()
    return plan

def save(path,data):
    temporary=path.with_name('.'+path.name+'.tmp');temporary.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n');temporary.replace(path)
    if os.geteuid()==0 and os.environ.get('SUDO_UID'):
        os.chown(path,int(os.environ['SUDO_UID']),int(os.environ.get('SUDO_GID','0')))

def full_check(plan,state,temp):
    system,preboot=target(plan);lp,overlays=load_lp(plan)
    require(disk('info','-plist','/').get('APFSVolumeGroupID')==plan['target']['group_uuid'],'deploy/check must run on the intended booted system')
    with mounted(system,temp/'catalogue') as catalogue:
        find_snapshot(snapshots(catalogue),plan['fallback'])
        with mounted(system,temp/'fallback',snapshot=plan['fallback']) as root:
            require(plistlib.loads((root/VERSION).read_bytes())['ProductBuildVersion']==plan['build'],'fallback macOS build differs')
            base=inventory(root,plan['roots'],plan['files'])
            if 'baseline_inventory' in plan:require(base==plan['baseline_inventory'],'recorded stable baseline inventory changed')
            current=inventory(Path('/'),plan['roots'],plan['files'])
            same_outside(base,current,set(plan['overlay_paths']))
            baseline_signed=[]
            for rel in containers(plan['overlay_paths'])+['System/Library/PrivateFrameworks/RenderBox.framework']:
                if executable_present(root,rel):baseline_signed.append(rel)
            for rel in plan['signature_roots']:
                if (root/rel).is_file() and not (root/rel).is_symlink():baseline_signed.append(rel)
            strict(root,sorted(set(baseline_signed)))
            plan['baseline_signature_roots']=sorted(set(baseline_signed))
            inherited=[o for o in overlays if o.get('inherited')]
            retained=lp.plan(inherited,root,'installer',lp.Attributes(root))
            require(not (retained['write'] or retained['attrs'] or retained['mkdirs']),'inherited overlay no longer matches the stable fallback')
            p=lp.plan(overlays,root,'installer',lp.Attributes(root))
            require(not p['needs_recovery'],'unexpected deferred scope')
        backing=inventory(catalogue,plan['roots'],plan['files'])
        allowed=set(plan['overlay_paths'])
        # A previous overlay can have created a parent folder. Only an absent
        # backing parent is allowed here, never a changed existing directory.
        allowed.update(p for p,m in base.items() if m['kind']=='dir' and p not in backing
                       and any(f.startswith(p+'/') for f in plan['overlay_paths']))
        same_outside(base,backing,allowed)
        if 'backing_inventory' in plan:require(backing==plan['backing_inventory'],'backing System changed since --check')
        plan['backing_inventory']=backing
        staging=lp.plan(overlays,catalogue,'installer',lp.Attributes(catalogue))
        require(not staging['needs_recovery'],'unexpected deferred backing scope')
    plan['baseline_inventory']=base
    boot=preboot_hashes(preboot,plan['target']['group_uuid'],temp/'preboot')
    if 'preboot_sha256' in plan:require(boot==plan['preboot_sha256'],'recorded Preboot files changed; review before a new transaction')
    plan['preboot_sha256']=boot
    plan['checked_at']=datetime.now().astimezone().isoformat()
    save(state/'plan.json',plan)
    print('PASS: stable UUID '+plan['fallback']['SnapshotUUID']+' XID '+str(plan['fallback']['SnapshotXID'])+'; '+str(len(base))+' baseline entries; '+str(len(p['write']))+' to write, '+str(len(p['attrs']))+' attributes, '+str(len(p['same']))+' already current',flush=True)
    for row in p['write']:print('  write '+row['path'],flush=True)
    if plan.get('inherited_overlays'):
        print('  inherited files checked against stable fallback; new overlay takes precedence at overlapping paths',flush=True)
        print('  backing staging: '+str(len(staging['write']))+' writes, '+str(len(staging['attrs']))+' attribute updates',flush=True)
        for row in staging['write']:print('    stage '+row['path'],flush=True)
    return lp,overlays,p

def validate_candidate(base,after,paths):
    allowed=set(paths)
    for path in paths:allowed.update(str(p) for p in Path(path).parents if str(p)!='.' and str(p) not in base)
    same_outside(base,after,allowed)

def deploy(plan,state,temp):
    require(not (state/'deployed.json').exists(),'this state already deployed a snapshot; use new state for a new trial')
    lp,overlays,p=full_check(plan,state,temp)
    require(p['write'] or p['attrs'],'overlay is already current on the fallback; no snapshot needed')
    system,preboot=target(plan);base=plan['baseline_inventory'];backing=plan['backing_inventory'];receipt=None
    active=disk('info','-plist','/')['APFSSnapshotUUID']
    with mounted(system,temp/'backing',writable=True) as root:
        require(inventory(root,plan['roots'],plan['files'])==backing,'backing System differs from the checked input inventory')
        bless(root,plan['fallback']['SnapshotUUID']) # Must succeed before payload writes.
        before={r['SnapshotUUID'] for r in snapshots(root)}
        patch=None;candidate=None
        logpath=state/'events.ndjson'
        with logpath.open('a',buffering=1) as log:
            def emit(e):log.write(json.dumps(e)+'\n')
            try:
                try:
                    patch=lp.apply(overlays,root,state/'journal',mode='installer',on_event=emit)
                    if patch:require(all(not f['not_set'] for f in patch['files']),'HAO could not set all recorded attributes')
                    run('/bin/sync');bless(root)
                    fresh=[r for r in snapshots(root) if r['SnapshotUUID'] not in before]
                    require(len(fresh)==1,'new snapshot identity ambiguous');candidate=fresh[0]
                    save(state/'prepared-snapshot.json',candidate)
                finally:
                    try:bless(root,plan['fallback']['SnapshotUUID'])
                    finally:
                        if patch:lp.revert(root,state/'journal',patch_id=patch['id'],on_event=emit)
                require(inventory(root,plan['roots'],plan['files'])==backing,'backing restoration differs')
                with mounted(system,temp/'candidate',snapshot=candidate) as view:
                    final=inventory(view,plan['roots'],plan['files']);validate_candidate(base,final,plan['overlay_paths'])
                    check=lp.plan(overlays,view,'installer',lp.Attributes(view))
                    require(not check['write'] and not check['attrs'] and not check['mkdirs'],'candidate does not match the overlay files/attributes')
                    verified_signatures=signature_paths(view,sorted(set(plan['signature_roots']+plan['baseline_signature_roots'])))
                    strict(view,verified_signatures)
                require(preboot_hashes(preboot,plan['target']['group_uuid'],temp/'preboot-after')==plan['preboot_sha256'],'Preboot files changed')
                require(disk('info','-plist','/')['APFSSnapshotUUID']==active,'running root changed')
                find_snapshot(snapshots(root),plan['fallback']);bless(root,candidate['SnapshotUUID'])
                receipt={'candidate':candidate,'fallback':plan['fallback'],'candidate_inventory':final,'signature_roots':verified_signatures,'backing_restored':True,'preboot_unchanged':True,'active_before':active,'journal':str(state/'journal'),'created_at':datetime.now().astimezone().isoformat()}
                save(state/'deployed.json',receipt)
            except BaseException:
                bless(root,plan['fallback']['SnapshotUUID']);raise
    require(selected(snapshots('/'))['SnapshotUUID']==receipt['candidate']['SnapshotUUID'],'final selection not persisted')
    print('PASS: deployed XID '+str(receipt['candidate']['SnapshotXID'])+' UUID '+receipt['candidate']['SnapshotUUID']+'; fixed fallback XID '+str(plan['fallback']['SnapshotXID'])+'; backing restored. No reboot initiated.',flush=True)

def rollback(plan,state,temp):
    require('baseline_inventory' in plan,'run a successful --check before relying on this rollback state')
    system,preboot=target(plan)
    before=preboot_hashes(preboot,plan['target']['group_uuid'],temp/'preboot')
    with mounted(system,temp/'backing',writable=True) as root:
        find_snapshot(snapshots(root),plan['fallback'])
        with mounted(system,temp/'fallback',snapshot=plan['fallback']) as stable:
            require(inventory(stable,plan['roots'],plan['files'])==plan['baseline_inventory'],'fallback content or attributes differ')
            strict(stable,plan['baseline_signature_roots'])
        bless(root,plan['fallback']['SnapshotUUID'])
    require(preboot_hashes(preboot,plan['target']['group_uuid'],temp/'preboot-after')==before,'Preboot files changed')
    save(state/'rollback.json',{'selected':plan['fallback'],'checked_at':datetime.now().astimezone().isoformat(),'new_snapshot_created':False})
    print('PASS: selected existing stable XID '+str(plan['fallback']['SnapshotXID'])+' UUID '+plan['fallback']['SnapshotUUID']+'; no snapshot created or overlay restored. No reboot initiated.',flush=True)

def verify(plan,state,which):
    target(plan);root=disk('info','-plist','/')
    if which=='fallback':identity=plan['fallback'];expected=plan['baseline_inventory'];signatures=plan['baseline_signature_roots']
    else:
        receipt=json.loads((state/'deployed.json').read_text());identity=receipt['candidate'];expected=receipt['candidate_inventory'];signatures=receipt['signature_roots']
    require(root.get('APFSSnapshotUUID')==identity['SnapshotUUID'],'the expected '+which+' snapshot is not running')
    require(inventory(Path('/'),plan['roots'],plan['files'])==expected,'installed '+which+' inventory differs')
    strict(Path('/'),signatures);find_snapshot(snapshots('/'),plan['fallback'])
    print('PASS: running '+which+' XID '+str(identity['SnapshotXID'])+', recorded inventory/signatures and stable fallback identity verified',flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True)
    for name in ('check','deploy','rollback','verify'):g.add_argument('--'+name,action='store_true')
    p.add_argument('--state',type=Path,required=True);p.add_argument('--hao',type=Path)
    p.add_argument('--overlay',type=Path,action='append');p.add_argument('--preserve-dir',action='append',default=[])
    p.add_argument('--inherit-state',type=Path,help='carry the checked overlays from a previous deployed state whose candidate is now the stable fallback')
    p.add_argument('--fallback-uuid');p.add_argument('--fallback-xid',type=int);p.add_argument('--expected-build',default='26B131')
    p.add_argument('--which',choices=('candidate','fallback'),default='candidate');a=p.parse_args()
    state=a.state.resolve()
    if a.verify:
        require((state/'plan.json').is_file(),'state is missing');verify(json.loads((state/'plan.json').read_text()),state,a.which);return
    write_prerequisites()
    state.mkdir(parents=True,exist_ok=True)
    with (state/'operation.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        path=state/'plan.json'
        if path.exists():
            plan=json.loads(path.read_text());require(plan['format']==FORMAT,'state format differs')
            require(not (a.overlay or a.hao or a.fallback_uuid or a.fallback_xid is not None or a.preserve_dir or a.inherit_state),'existing state is immutable; omit setup arguments or use a new state directory')
        else:
            require(a.check,'first run --check with overlay and fallback arguments');plan=new_plan(a)
        with tempfile.TemporaryDirectory(prefix='hao-native-snapshot-',dir='/private/tmp') as temp:
            if a.check:full_check(plan,state,Path(temp))
            elif a.deploy:deploy(plan,state,Path(temp))
            else:rollback(plan,state,Path(temp))

if __name__=='__main__':
    try:main()
    except Exception as error:print('STOP: '+str(error),file=sys.stderr);raise SystemExit(1)
