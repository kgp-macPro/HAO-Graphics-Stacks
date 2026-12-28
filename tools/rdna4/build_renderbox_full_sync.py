#!/usr/bin/env python3
"""Build local RDNA4-scoped RenderBox and WindowServer Full-Sync. Never install."""
import argparse, hashlib, importlib.util, json, os, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_candidate import sha, inventory, uuid, check
sys.path.insert(0,str(Path(__file__).resolve().parent/'rdna4_ui'))
from derive_sync import derive, one

FRAMEWORK=Path('System/Library/PrivateFrameworks/RenderBox.framework')
PROFILE='profiles/ScopedRenderBoxFix-FileProvider-20261220.m'
DEP='@loader_path/../Frameworks/libHAORingSync.dylib'

def run(*cmd,env=None):
    r=subprocess.run([str(x) for x in cmd],env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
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
    for p in (a.core,a.gfx,a.x299,a.hao,a.kit,a.cache,a.resources,a.clang,a.sdk):
        p=p.resolve()
        if out==p or out in p.parents or p in out.parents:raise ValueError('output overlaps input '+str(p))
    check(a.core.resolve())
    proof=json.loads((a.core/'kernel-link-proof.json').read_text())
    kernel=a.core/'payload/efi/OC/Kexts/AMDRadeonRDNA4.kext/Contents/MacOS/AMDRadeonRDNA4'
    if proof['status']!='PASS' or proof['expected']['com.hackintosh.AMDRadeonRDNA4']!=uuid(kernel.read_bytes()):
        raise ValueError('base candidate lacks exact native-kernel member proof')
    sys.path.insert(0,str(a.gfx.resolve()/'tools'))
    import stage_navi21_renderbox as rb
    import metal_sync_engine as engine
    from intel_build_environment import build_environment
    env,toolchain=build_environment(a.clang,a.sdk)
    source_code,pins=derive(a.gfx,a.kit)
    editor=a.hao/'tools/edit-engine/src/macho.py'
    if sha(editor)!='b4258f17116eb81826ed4ae59c0d010fda669f229607f543b926b1337ec78146':
        raise ValueError('reviewed general Mach-O editor differs')
    spec=importlib.util.spec_from_file_location('hao_rdna4_macho',editor)
    macho=importlib.util.module_from_spec(spec);spec.loader.exec_module(macho)
    out.mkdir(parents=True)
    rb.FAMILY_VARIANTS['rdna4-family']={'name':'RDNA4','slug':'rdna4','ids':('7550','7551','7590')}
    rb.stage(argparse.Namespace(x299=a.x299,output=out/'scoped-source',variant='rdna4-family',profile='status',build=False))
    source=out/'scoped-source/source'
    for p in (source/'AgentRenderBoxFix.m',source/PROFILE,source/'RenderBoxSpecialization.inc',source/'prepare.py'):
        p.write_text(p.read_text().replace('AMDPCIDeviceGuard','RDNA4DeviceGuard').replace('HAOAMDDeviceAllowed','HAORDNA4DeviceAllowed'))
    for name in ('RDNA4DeviceGuard.h','RDNA4DeviceGuard.m'):
        shutil.copyfile(Path(__file__).parent/'rdna4_ui'/name,source/name)
    # Do not keep a second, less restrictive guard beside the actual source.
    (source/'AMDPCIDeviceGuard.h').unlink();(source/'AMDPCIDeviceGuard.m').unlink()
    profile=source/PROFILE
    replace(profile,'#import "RenderBoxSpecialization.inc"',
            '#import "RenderBoxSpecialization.inc"\nstatic BOOL haoRDNA4ScopedHost;')
    replace(profile,'__attribute__((visibility("default"))) BOOL HAOInstallStatusRenderBox(void) {',
            '__attribute__((visibility("default"))) BOOL HAOInstallStatusRenderBox(void) {\n'
            '    if (!haoRDNA4ScopedHost || !HAORDNA4BuildAllowed()) return NO;')
    replace(profile,'    if (name && !strcmp(name, "WindowServer")) return;',
            '    if (name && !strcmp(name, "WindowServer")) return;\n    if (!HAORDNA4BuildAllowed()) return;')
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
    for name in ('RDNA4DeviceGuard.h','RDNA4DeviceGuard.m'):shutil.copyfile(source/name,sync/name)
    shutil.copyfile(a.kit/'Sources/rs_copy_metallib.h',sync/'rs_copy_metallib.h')
    for name in ('LICENSE','NOTICE.md'):shutil.copyfile(a.kit/'Upstream'/name,sync/('UPSTREAM-'+name))
    helper=out/'libHAORingSync.dylib'
    log=run(a.clang,'-arch','x86_64','-isysroot',a.sdk,'-mmacosx-version-min=26.0',
            '-O2','-fno-objc-arc','-fblocks','-dynamiclib','-Werror=implicit-function-declaration',
            '-Wno-deprecated-declarations','-Wl,-install_name,'+DEP,
            '-ffile-prefix-map='+str(sync)+'=src','-I',sync,
            '-framework','Foundation','-framework','Metal','-framework','IOSurface',
            '-framework','CoreFoundation','-framework','IOKit',sync/'rdna4-full-sync.m',
            sync/'RDNA4DeviceGuard.m','-o',helper,env=env)
    (out/'sync-build.log').write_text(log);helper.chmod(0o755);sign(helper,env)
    candidate=out/'candidate';candidate.mkdir()
    shutil.copytree(a.core/'payload',candidate/'payload',symlinks=True)
    rb_installed=candidate/'payload/system'/FRAMEWORK
    rb_installed.parent.mkdir(parents=True)
    shutil.copytree(local_rb,rb_installed,symlinks=True)
    bundle=candidate/'payload/data/Library/GPUBundles/AMDRadeonRDNA4MTLDriver.bundle'
    main=bundle/'Contents/MacOS/AMDRadeonRDNA4MTLDriver'
    original_text=engine.text_hash(main)
    shutil.copyfile(helper,bundle/'Contents/Frameworks/libHAORingSync.dylib')
    (bundle/'Contents/Frameworks/libHAORingSync.dylib').chmod(0o755)
    original=main.read_bytes()
    if macho.Image(original).filetype!=8:raise ValueError('expected native MH_BUNDLE carrier')
    temporary='/'+DEP[1:]
    linked,(start,end),edit=macho.add_dylib(original,temporary,weak=True,timestamp=2)
    linked=bytearray(linked);field=start+24
    if linked[field:field+len(temporary)+1]!=temporary.encode()+b'\0':raise ValueError('relative load-command field differs')
    linked[field:field+len(temporary)]=DEP.encode()
    if macho.Image(linked).dylib_names()!=macho.Image(original).dylib_names()+[(macho.LC_LOAD_WEAK_DYLIB,DEP)]:
        raise ValueError('existing dependencies changed')
    main.write_bytes(linked);main.chmod(0o755)
    sign(main,env);sign(bundle,env)
    if engine.text_hash(main)!=original_text:raise ValueError('RDNA4 carrier executable code changed')
    if DEP not in run('/usr/bin/otool','-L',main):raise ValueError('Full-Sync dependency absent')
    if sha(kernel)!=sha(candidate/'payload/efi/OC/Kexts/AMDRadeonRDNA4.kext/Contents/MacOS/AMDRadeonRDNA4'):
        raise ValueError('already linked kernel driver changed')
    version=rb_installed/'Versions/A'
    # Every original shader/plist stays byte-identical to the pinned 26B131 input.
    resource_hashes={}
    for p in (version/'Resources').rglob('*'):
        if p.is_file():
            relative=p.relative_to(version/'Resources');resource_hashes[str(relative)]=sha(p)
            if sha(p)!=sha(a.resources/relative):raise ValueError('native RenderBox resource changed')
    overlays={
        'scoped-first':overlay(out/'system-first-overlay',version,FRAMEWORK/'Versions/A',
            ('RenderBox','rbfix.dylib','Resources/default.metallib','_CodeSignature/CodeResources'),'rdna4-scoped-renderbox-26b131'),
        'scoped-update':overlay(out/'system-update-overlay',version,FRAMEWORK/'Versions/A',
            ('RenderBox','rbfix.dylib','_CodeSignature/CodeResources'),'rdna4-scoped-renderbox-update-26b131'),
        'data-sync':overlay(out/'data-sync-update',bundle/'Contents',Path('Library/GPUBundles')/bundle.name/'Contents',
            ('Frameworks/libHAORingSync.dylib','MacOS/AMDRadeonRDNA4MTLDriver','_CodeSignature/CodeResources'),
            'rdna4-metal-full-sync-data-26b131',data=True)}
    for p in (helper,bundle,rb_installed):run('/usr/bin/codesign','--verify','--deep','--strict',p)
    (candidate/'manifest.json').write_text(json.dumps({'entries':inventory(candidate/'payload')},indent=2)+'\n')
    shutil.copyfile(a.core/'kernel-link-proof.json',candidate/'kernel-link-proof.json')
    record={'target':'shared RDNA4 Navi44/Navi48 1002:7550/7551/7590, revision C8 excluded',
            'target_build':'26B131','native_kernel':'27.2.0','status':'BUILT; behavioural offline tests pending; hardware OPEN',
            'base_candidate_manifest_sha256':sha(a.core/'manifest.json'),
            'kernel_unchanged_sha256':sha(kernel),'kernel_member_uuid':uuid(kernel.read_bytes()),
            'native_kernel_link_proof':proof,'carrier_text_unchanged':True,
            'carrier_text_sha256':original_text,'sync_helper_sha256':sha(helper),
            'scoped_helper_sha256':sha(version/'rbfix.dylib'),'native_resources':resource_hashes,
            'scope':{'renderbox':'existing corrected UI/status/widget/FileProvider profile + exact build and RDNA4 class/PCI/revision guard',
                     'full_sync':'WindowServer only; native RDNA4 classes; one queue; Scanout/Assembly public render-copy; Managed flush; completed polling budget 25ms, scheduler overrun possible',
                     'legacy_layouts':False,'protection_flag_changes':False,'constructor_metal_calls':False},
            'overlay_manifest_sha256':overlays,'toolchain':toolchain,'upstream_sync_inputs':pins,
            'carrier_load_command_edit':edit,'macho_editor_sha256':sha(editor),
            'input_commits':{name:run('git','-C',path,'rev-parse','HEAD').strip() for name,path in [('graphics',a.gfx),('x299',a.x299),('hao',a.hao)]},
            'x299_renderbox_source_pins':rb.X299_FILES,'x299_scoped_profile_sha256':rb.PROFILE_SHA256,
            'source_sha256':{str(p.relative_to(out)):sha(p) for root in (source,sync) for p in sorted(root.rglob('*')) if p.is_file()},
            'source_license':'v20 source/shader/helper local, upstream PolyForm Noncommercial license retained; HAO additions MIT',
            'installed_system_efi_data_snapshot_boot_changes':False,'publication':'LOCAL_BUILD_OUTPUT','hardware_tests':'OPEN'}
    (out/'component-record.json').write_text(json.dumps(record,indent=2)+'\n')
    (candidate/'source-record.json').write_text(json.dumps(record,indent=2)+'\n')
    (candidate/'offline-check.json').write_text(json.dumps(check(candidate),indent=2)+'\n')
    print('PASS: RDNA4 scoped RenderBox + direct Metal Full-Sync built; unchanged linked kernel; offline behaviour tests next')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('core','gfx','x299','hao','kit','cache','resources','clang','sdk','output'):p.add_argument('--'+name,type=Path,required=True)
    try:main(p.parse_args())
    except (OSError,ValueError,RuntimeError,subprocess.CalledProcessError) as e:p.exit(1,'STOP: '+str(e)+'\n')
