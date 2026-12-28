#!/usr/bin/env python3
"""Prepare guarded RDNA3 UI components only; actual kernel boot-proof gate retained."""
import argparse, hashlib, importlib.util, json, os, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_candidate import sha, inventory, uuid, check
sys.path.insert(0,str(Path(__file__).resolve().parent/'rdna3_ui'))
from derive_sync import derive, one

FRAMEWORK=Path('System/Library/PrivateFrameworks/RenderBox.framework')
PROFILE='profiles/ScopedRenderBoxFix-FileProvider-20261220.m'
DEP='@loader_path/../Frameworks/libHAORingSync.dylib'

def run(*cmd,env=None,cwd=None):
    r=subprocess.run([str(x) for x in cmd],env=env,cwd=cwd,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    if r.returncode:raise ValueError(r.stdout[-5000:])
    return r.stdout

def replace(path,before,after):path.write_text(one(path.read_text(),before,after))

def sign(path,env):
    run('/usr/bin/codesign','--force','--sign','-','--timestamp=none','--signature-size','8',path,env=env)

def overlay(out,source,prefix,names,pack,data=False):
    files={}
    for name in names:
        p=source/name;relative=prefix/name;target=out/'files'/relative
        target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
        target.chmod(p.stat().st_mode&0o777)
        files[str(relative)]={'sha256':sha(target),'mode':f'{target.stat().st_mode&0o777:04o}',
                              'owner':'root:wheel','flags':[] if data else ['restricted']}
    meta={'format':1,'pack':pack,'phase':'installer' if data else 'live-capable','files':files}
    (out/'manifest.json').write_text(json.dumps(meta,indent=2,sort_keys=True)+'\n')
    return sha(out/'manifest.json')

def main(a):
    if os.geteuid()==0:raise ValueError('Build as your ordinary user, not root')
    out=a.output.resolve()
    if out.exists():raise ValueError('preserve existing outputs; choose a fresh directory')
    for p in (a.gfx,a.x299,a.hao,a.kit,a.cache,a.resources,a.clang,a.sdk):
        p=p.resolve()
        if out==p or out in p.parents or p in out.parents:raise ValueError('output overlaps input '+str(p))
    sys.path.insert(0,str(a.gfx.resolve()/'tools'))
    import stage_navi21_renderbox as rb
    import metal_sync_engine as engine
    from intel_build_environment import build_environment
    env,toolchain=build_environment(a.clang,a.sdk)
    source_code,pins=derive(a.gfx,a.kit)
    source_code=source_code.replace('RDNA4DeviceGuard','RDNA3DeviceGuard').replace('HAORDNA4','HAORDNA3').replace('hao_rdna4','hao_rdna3').replace('HAO_RDNA4_','HAO_RDNA3_')
    editor=a.hao/'tools/edit-engine/src/macho.py'
    if sha(editor)!='b4258f17116eb81826ed4ae59c0d010fda669f229607f543b926b1337ec78146':
        raise ValueError('reviewed general Mach-O editor differs')
    spec=importlib.util.spec_from_file_location('hao_rdna4_macho',editor)
    macho=importlib.util.module_from_spec(spec);spec.loader.exec_module(macho)
    out.mkdir(parents=True)
    rb.FAMILY_VARIANTS['rdna3-family']={'name':'RDNA3 preparation','slug':'rdna3','ids':('744c','747e','7480','7499')}
    rb.stage(argparse.Namespace(x299=a.x299,output=out/'scoped-source',variant='rdna3-family',profile='status',build=False))
    source=out/'scoped-source/source'
    for p in (source/'AgentRenderBoxFix.m',source/PROFILE,source/'RenderBoxSpecialization.inc',source/'prepare.py'):
        p.write_text(p.read_text().replace('AMDPCIDeviceGuard','RDNA3DeviceGuard').replace('HAOAMDDeviceAllowed','HAORDNA3DeviceAllowed'))
    for name in ('RDNA3DeviceGuard.h','RDNA3DeviceGuard.m'):
        shutil.copyfile(Path(__file__).parent/'rdna3_ui'/name,source/name)
    # Do not keep a second, less restrictive guard beside the actual source.
    (source/'AMDPCIDeviceGuard.h').unlink();(source/'AMDPCIDeviceGuard.m').unlink()
    profile=source/PROFILE
    replace(profile,'#import "RenderBoxSpecialization.inc"',
            '#import "RenderBoxSpecialization.inc"\nstatic BOOL haoRDNA4ScopedHost;')
    replace(profile,'__attribute__((visibility("default"))) BOOL HAOInstallStatusRenderBox(void) {',
            '__attribute__((visibility("default"))) BOOL HAOInstallStatusRenderBox(void) {\n'
            '    if (!haoRDNA4ScopedHost || !HAORDNA3BuildAllowed()) return NO;')
    replace(profile,'    if (name && !strcmp(name, "WindowServer")) return;',
            '    if (name && !strcmp(name, "WindowServer")) return;\n    if (!HAORDNA3BuildAllowed()) return;')
    replace(profile,'        if (!strcmp(resolved, targetPaths[i])) {',
            '        if (!strcmp(resolved, targetPaths[i])) {\n            haoRDNA4ScopedHost=YES;')
    replace(profile,'    if (!eligible) return;',
            '    if (!eligible) return;\n    haoRDNA4ScopedHost=YES;')
    prepare=source/'prepare.py'
    replace(prepare,'        overlay.rename(args.output)','        framework.rename(args.output)')
    replace(prepare,"        print(f'Generated four-file HAO overlay at {args.output}')",
            "        print(f'Built local RDNA4 scoped framework at {args.output}')")
    replace(prepare,"run('/usr/bin/codesign', '--force', '--sign', '-', adapter)",
            "run('/usr/bin/codesign', '--force', '--sign', '-', '--signature-size', '8', adapter)")
    replace(prepare,"run('/usr/bin/codesign', '--force', '--sign', '-', framework)",
            "run('/usr/bin/codesign', '--force', '--sign', '-', '--signature-size', '8', framework)")
    local_rb=out/'scoped/RenderBox.framework';local_rb.parent.mkdir()
    log=run(sys.executable,'-I','-B',prepare,a.hao,a.cache,a.resources,local_rb,env=env)
    (out/'scoped-build.log').write_text(log)
    sync=out/'sync-source';sync.mkdir()
    (sync/'rdna4-full-sync.m').write_text(source_code)
    for name in ('RDNA3DeviceGuard.h','RDNA3DeviceGuard.m'):shutil.copyfile(source/name,sync/name)
    shutil.copyfile(a.kit/'Sources/rs_copy_metallib.h',sync/'rs_copy_metallib.h')
    for name in ('LICENSE','NOTICE.md'):shutil.copyfile(a.kit/'Upstream'/name,sync/('UPSTREAM-'+name))
    # Apply the final proof protocol to both guards and the actual synchronization source.
    run('/usr/bin/git','apply','--unsafe-paths',Path(__file__).parent/'patches/0002-native-proof-ui.patch',env=env,cwd=out)
    # Rebuild the scoped adapter after applying its final guard.
    run(sys.executable,'-I','-B',Path(__file__).parent/'recipes/build_ui.py',env=env)
    helper=out/'libHAORingSync.dylib'
    for path in (helper,local_rb):run('/usr/bin/codesign','--verify','--deep','--strict',path)
    record={'status':'UI_COMPONENTS_BUILT_ACTUAL_KERNEL_PROOF_GATED',
        'renderbox_helper_sha256':sha(local_rb/'Versions/A/rbfix.dylib'),
        'sync_helper_sha256':sha(helper),'full_sync_sha256':sha(helper),
        'readiness_contract':'mode 2 publishes protocol 1 / capabilities 15 only after actual GPU boot proofs; mode 1 never publishes it',
        'carrier_prepared':False,'installer_prepared':False,'system_overlay_prepared':False,
        'target_build':'26B131','native_kernel':'27.2.0','toolchain':toolchain,
        'source_sha256':{str(p.relative_to(out)):sha(p) for root in (source,sync) for p in sorted(root.rglob('*')) if p.is_file()},
        'upstream_sync_inputs':pins,'hardware_tests':'OPEN','publication':'LOCAL_BUILD_OUTPUT',
        'installed_system_efi_data_snapshot_boot_changes':False}
    (out/'component-record.json').write_text(json.dumps(record,indent=2)+'\n')
    print('PASS: guarded UI components compiled; no carrier installation; actual kernel boot proofs required')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('gfx','x299','hao','kit','cache','resources','clang','sdk','output'):p.add_argument('--'+name,type=Path,required=True)
    try:main(p.parse_args())
    except (OSError,ValueError,RuntimeError,subprocess.CalledProcessError) as e:p.exit(1,'STOP: '+str(e)+'\n')
