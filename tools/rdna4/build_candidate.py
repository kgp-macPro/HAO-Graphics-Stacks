#!/usr/bin/env python3
"""Build/stage a local 26B131 RDNA4 family trial. No installation actions."""
import argparse, hashlib, json, os, plistlib, shutil, stat, subprocess, sys, zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_candidate import sha, inventory, check

COMMIT='9b20d0f5b663a4a4289957cc9f3b9eda45f700d9'
RELEASE_SHA='73c67b24c089d66a6fbcac9ab89b7b3080dd72cfdcefdd432ca132e540a01d97'
# Match the reviewed Metal build's diagnostic __DATE__/__TIME__ string.
# Applied only to userspace compilation; kernel bytes/proof remain unchanged.
METAL_BUILD_EPOCH='1798458591'
DEPS={'lib/Lilu':'0515f40b7f2a096adc85e832a4c6104fbd07f936',
      'lib/MacKernelSDK':'05094e5e88cec7caedbfb35e8449ed0db94bf95b',
      'lib/Mesa':'f5cb8ee032adabef599ae892ec4e42d796b84da9',
      'lib/linux':'6addb4f385570ebc11c4eb499a4f1c149f313e84',
      'lib/linux-firmware':'9ff0f3abf72d11793662a04fcfd59c9341804b1e'}

def output(cmd,cwd=None,env=None):
    return subprocess.check_output(cmd,cwd=cwd,env=env,text=True,stderr=subprocess.STDOUT).strip()

def extract(archive,dest):
    dest.mkdir()
    with zipfile.ZipFile(archive) as z:
        for item in z.infolist():
            path=dest/item.filename
            if not path.resolve().is_relative_to(dest.resolve()): raise ValueError('unsafe ZIP path')
            mode=item.external_attr>>16
            if item.is_dir(): path.mkdir(parents=True,exist_ok=True); continue
            path.parent.mkdir(parents=True,exist_ok=True)
            if stat.S_ISLNK(mode):
                target=z.read(item).decode()
                if not (path.parent/target).resolve().is_relative_to(dest.resolve()): raise ValueError('unsafe ZIP symlink')
                path.symlink_to(target)
            else:
                path.write_bytes(z.read(item));path.chmod(stat.S_IMODE(mode) or 0o644)
    return dest/'AMDRadeonRDNA4-0.6.0-RELEASE/AMDRadeonRDNA4MTLDriver.bundle/Contents'

def main(a):
    source=a.source.resolve(); out=a.output.resolve(); developer=a.developer.resolve(); sdk=a.sdk.resolve()
    if os.geteuid()==0: raise ValueError('Build as your ordinary user, not root')
    if out.exists(): raise ValueError('preserve existing output; choose a fresh output directory')
    if out==source or out.is_relative_to(source): raise ValueError('output must be outside source')
    if output(['git','rev-parse','HEAD'],source)!=COMMIT: raise ValueError('upstream commit differs')
    patch=Path(__file__).resolve().parent/'patches/0001-hao-26b131-family.patch'
    if subprocess.check_output(['git','diff','--binary','--ignore-submodules=all','HEAD'],cwd=source)!=patch.read_bytes():
        raise ValueError('tracked HAO source diff differs from the reviewed patch')
    for path,want in DEPS.items():
        if output(['git','rev-parse','HEAD'],source/path)!=want: raise ValueError('submodule differs: '+path)
    if sha(a.release)!=RELEASE_SHA: raise ValueError('official release ZIP digest differs')
    if not (sdk/'SDKSettings.plist').is_file(): raise ValueError('SDK missing')
    out.mkdir(parents=True)
    contents=extract(a.release.resolve(),out/'upstream-release')
    product=source/'Build/AMDRadeonRDNA4-0.6.0-RELEASE'
    product.joinpath('bin').mkdir(parents=True,exist_ok=True)
    helper=source/'Build/m3/x86_64/air2amdgpu';helper.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(contents/'Helpers/air2amdgpu',helper)
    for name in ('libvulkan_radeon.dylib','libVkLayer_MESA_anti_lag.dylib'):
        shutil.copy2(contents/'Frameworks'/name,product/'bin'/name)
    env=os.environ.copy()
    env.update(DEVELOPER_DIR=str(developer),SDKROOT=str(sdk),
               HAO_PINNED_RELEASE_CONTENTS=str(contents),
               CODESIGN_ALLOCATE=str(developer/'Toolchains/XcodeDefault.xctoolchain/usr/bin/codesign_allocate'))
    for label,target in (('kernel','kext'),('metal','metal-driver')):
        build_env=env.copy()
        if label=='metal':build_env['SOURCE_DATE_EPOCH']=METAL_BUILD_EPOCH
        with (out/(label+'-build.log')).open('w') as log:
            r=subprocess.run(['make','-j'+str(a.jobs),target,'CONFIG=RELEASE','PVGPU=1'],cwd=source,env=build_env,stdout=log,stderr=subprocess.STDOUT)
        if r.returncode: raise ValueError(label+' build failed; see preserved log in '+str(out))
    fw=(source/'Build/obj/kext-RELEASE/fwconfig.h').read_text()
    for family in ('NAVI44','NAVI48'):
        if f'#define AMDRadeonRDNA4_FW_{family} 1' not in fw: raise ValueError('firmware missing: '+family)
    kernel_imports=output(['/usr/bin/nm','-m','-u',str(product/'AMDRadeonRDNA4.kext/Contents/MacOS/AMDRadeonRDNA4')])
    (out/'kernel-imports.txt').write_text(kernel_imports+'\n')
    if 'weak external' in kernel_imports or 'chkstk_darwin' in kernel_imports:
        raise ValueError('kernel acquired weak/userspace stack-checking imports')
    sys.path.insert(0,str(source/'tools/gen'))
    from accelgen import Binary, demangle
    native_subclass=Binary(str(product/'AMDRadeonRDNA4.kext/Contents/MacOS/AMDRadeonRDNA4'))
    pci_slots=demangle(native_subclass.vtable('__ZTV10RDNA4PvNub'))
    if len(pci_slots)!=314 or 'powerStateWillChangeToGated' not in pci_slots[313]:
        raise ValueError('RDNA4PvNub native-provider tail ABI differs')
    (out/'pci-subclass-vtable.json').write_text(json.dumps(pci_slots,indent=2)+'\n')
    payload=out/'payload'
    kext=payload/'efi/OC/Kexts/AMDRadeonRDNA4.kext'
    bundle=payload/'data/Library/GPUBundles/AMDRadeonRDNA4MTLDriver.bundle'
    shutil.copytree(product/'AMDRadeonRDNA4.kext',kext,symlinks=True)
    shutil.copytree(product/'AMDRadeonRDNA4MTLDriver.bundle',bundle,symlinks=True)
    # Normalize only this new payload, then re-sign all nested code with an explicit allocation.
    for p in (payload,*payload.rglob('*')):
        if p.is_symlink(): continue
        if p.is_dir(): p.chmod(0o755)
        else: p.chmod(0o755 if p.read_bytes()[:4]==b'\xcf\xfa\xed\xfe' else 0o644)
    for p in sorted(payload.rglob('*')):
        if p.is_symlink() or not p.is_file() or p.read_bytes()[:4]!=b'\xcf\xfa\xed\xfe': continue
        subprocess.run(['/usr/bin/codesign','--remove-signature',str(p)],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        subprocess.run(['/usr/bin/codesign','--force','--sign','-','--timestamp=none','--signature-size','8',str(p)],env=env,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    for p in (bundle/'Contents/Frameworks/AMDRadeonRDNA4.framework',bundle/'Contents/PlugIns/RDNA4VideoDecoders.bundle',kext,bundle):
        subprocess.run(['/usr/bin/codesign','--force','--sign','-','--timestamp=none','--signature-size','8',str(p)],env=env,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    daemons=payload/'data/Library/LaunchDaemons';daemons.mkdir()
    installed='/Library/GPUBundles/AMDRadeonRDNA4MTLDriver.bundle/Contents/Helpers/'
    for name,program,args in (('air2amdgpu','air2amdgpu',['--serve']),('iop','rdna4-iop',[])):
        row={'Label':'org.rdna4.'+name,'ProgramArguments':[installed+program]+args,
             'RunAtLoad':True,'StandardErrorPath':'/var/log/rdna4-'+name+'.log'}
        if name=='air2amdgpu': row.update(KeepAlive=True,ProcessType='Interactive',ThrottleInterval=10)
        else: row['StandardOutPath']='/var/log/rdna4-iop.log'
        (daemons/('org.rdna4.'+name+'.plist')).write_bytes(plistlib.dumps(row,sort_keys=True))
    subprocess.run([str(developer/'Toolchains/XcodeDefault.xctoolchain/usr/bin/clang++'),'-std=c++14',
                    '-I'+str(source/'src/kext/common'),'-I'+str(source/'src/gpubundle/helpers/rdna4-iop'),
                    str(Path(__file__).parent/'check_guards.cpp'),'-o',str(out/'check-guards')],env=env,check=True)
    guard_result=output([str(out/'check-guards')]); print(guard_result)
    # -n is read-only even on an opted-in RDNA4 target. This host has no trial opt-in/service.
    helper_result=output([str(bundle/'Contents/Helpers/rdna4-iop'),'-n'])
    (out/'guard-tests.txt').write_text(guard_result+'\n'+helper_result+'\n')
    record={'upstream_commit':COMMIT,'upstream_tag':'v0.6.0','source_patch_sha256':sha(patch),
            'release_zip_sha256':RELEASE_SHA,'submodules':DEPS,
            'developer':str(developer),'sdk':str(sdk),'metal_source_date_epoch':METAL_BUILD_EPOCH,
            'clang':output([str(developer/'Toolchains/XcodeDefault.xctoolchain/usr/bin/clang'),'--version']),
            'rebuilt':['kernel kext with Navi44 and Navi48 firmware','runtime framework','Metal bundle','VideoToolbox plug-in','rdna4-iop guard','rdna4-run','rdna4-logd','rdna4.metallib (26 functions)'],
            'pinned_release_inputs':{str(p.relative_to(contents)):sha(p) for p in
                (contents/'Helpers/air2amdgpu',contents/'Frameworks/libvulkan_radeon.dylib',contents/'Frameworks/libVkLayer_MESA_anti_lag.dylib',contents/'Resources/fsr3.metallib')},
            'omitted':['fan daemon/script','Gadget','upstream installer','video alias for AMDRadeonVADriver2'],
            'target':{'build':'26B131','kernel':'27.2.0','vendor':'1002','devices':['7550','7551','7590'],'excluded_revision':'c8'},
            'hardware_test':'OPEN','kernel_collection_link':'OPEN','publication':'LOCAL_BUILD_OUTPUT'}
    (out/'source-record.json').write_text(json.dumps(record,indent=2)+'\n')
    (out/'manifest.json').write_text(json.dumps({'entries':inventory(payload)},indent=2)+'\n')
    (out/'offline-check.json').write_text(json.dumps(check(out),indent=2)+'\n')
    print('PASS: shared RDNA4 candidate built; no System, EFI, Data, snapshots or boot choice changed')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('source','release','developer','sdk','output'): p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--jobs',type=int,default=8)
    try: main(p.parse_args())
    except (OSError,ValueError,subprocess.CalledProcessError) as e: p.exit(1,'STOP: '+str(e)+'\n')
