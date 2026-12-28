#!/usr/bin/env python3
"""Build the common RDNA3 boot-trial components in local work directories only."""
import argparse, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
KIT = Path(__file__).resolve().parent
sys.path.insert(0, str(KIT))
from check_candidate import inventory, check
from prepare_source import verify
from package_notices import stage as stage_notices

RELEASE_SHA = '73c67b24c089d66a6fbcac9ab89b7b3080dd72cfdcefdd432ca132e540a01d97'
DEPS = {'Lilu': '0515f40b7f2a096adc85e832a4c6104fbd07f936',
        'MacKernelSDK': '05094e5e88cec7caedbfb35e8449ed0db94bf95b',
        'Mesa': 'f5cb8ee032adabef599ae892ec4e42d796b84da9',
        'linux': '6addb4f385570ebc11c4eb499a4f1c149f313e84',
        'linux-firmware': '9ff0f3abf72d11793662a04fcfd59c9341804b1e'}

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def main(a):
    if os.geteuid() == 0: raise ValueError('build as your ordinary user')
    a.output = a.output.resolve()
    if a.output.exists(): raise ValueError('preserve existing output; choose a fresh directory')
    for key in ('source','release','llvm_source','llvm_build','developer','sdk','gfx','x299','hao','kit','cache','resources'):
        path = getattr(a, key).resolve(); setattr(a, key, path)
        if not path.exists(): raise ValueError('missing input: ' + str(path))
        if path == a.output or path in a.output.parents or a.output in path.parents:
            raise ValueError('output overlaps an input: ' + str(path))
    verify(a.source)
    if (a.source / 'Build').exists(): raise ValueError('use a fresh prepared source without a Build directory')
    for name, pin in DEPS.items():
        actual = subprocess.check_output(['git','-C',str(a.source/'lib'/name),'rev-parse','HEAD'],text=True).strip()
        if actual != pin: raise ValueError('dependency commit differs: ' + name)
    if sha(a.release) != RELEASE_SHA: raise ValueError('official release input SHA-256 differs')
    version = subprocess.check_output([str(a.llvm_build/'bin/llvm-config'),'--version'],text=True).strip()
    if version != '23.1.1': raise ValueError('LLVM 23.1.1 required')
    a.output.mkdir(parents=True)
    work = a.output / 'work'; work.mkdir(); (work/'checks').mkdir()
    release = work/'release'; release.mkdir()
    subprocess.run(['/usr/bin/ditto','-x','-k',str(a.release),str(release)],check=True)
    bundles = list(release.rglob('AMDRadeonRDNA4MTLDriver.bundle'))
    if len(bundles) != 1: raise ValueError('expected one official release Metal bundle')
    cfg = {key: str(getattr(a,key)) for key in ('source','developer','sdk','llvm_source','llvm_build')}
    cfg.update(work=str(work),release_resources=str(bundles[0]/'Contents/Resources'))
    config = work/'build-config.json'; config.write_text(json.dumps(cfg,indent=2)+'\n')
    env = dict(os.environ, HAO_RDNA3_BUILD_CONFIG=str(config), DEVELOPER_DIR=str(a.developer), SDKROOT=str(a.sdk))
    def run(name, *args):
        log = work/'checks'/(Path(name).stem+'.log')
        with log.open('w') as stream:
            result = subprocess.run([sys.executable,'-I','-B',str(KIT/name),*map(str,args)],env=env,stdout=stream,stderr=subprocess.STDOUT)
        if result.returncode: raise ValueError(name+' failed; see '+str(log)+'\n'+log.read_text()[-3500:])
        print('PASS: '+name, flush=True)
    ui_args=[]
    for key in ('gfx','x299','hao','kit','cache','resources'):
        ui_args += ['--'+key, getattr(a,key)]
    ui_args += ['--clang',a.developer/'Toolchains/XcodeDefault.xctoolchain/usr/bin/clang','--sdk',a.sdk,'--output',work/'ui']
    run('build_ui.py', *ui_args)
    run('recipes/build_compilers.py')
    run('recipes/build_addrlib.py')
    run('recipes/build_kernel.py')
    run('recipes/build_metal.py')
    run('recipes/test_proof.py')
    run('recipes/test_loader.py')
    run('test_ui.py','--components',work/'ui','--clang',a.developer/'Toolchains/XcodeDefault.xctoolchain/usr/bin/clang',
        '--sdk',a.sdk,'--output',work/'checks/ui-model')
    product = a.source/'Build/AMDRadeonRDNA4-0.5.0-RELEASE-RDNA3'
    payload = a.output/'payload'
    for original, relative in [(product/'AMDRadeonRDNA4.kext','efi/OC/Kexts/AMDRadeonRDNA4.kext'),
        (product/'AMDRadeonRDNA4MTLDriver.bundle','data/Library/GPUBundles/AMDRadeonRDNA4MTLDriver.bundle'),
        (work/'ui/scoped/RenderBox.framework','system/System/Library/PrivateFrameworks/RenderBox.framework')]:
        destination = payload/relative; destination.parent.mkdir(parents=True,exist_ok=True)
        subprocess.run(['/usr/bin/ditto',str(original),str(destination)],check=True)
    manifest = {'status':'OFFLINE_BUILD_NATIVE_LINK_AND_HARDWARE_TESTS_REQUIRED','target':'GG 27.2.1 / 26B131',
        'hardware_tested':False,'release_ready':False,'entries':inventory(payload)}
    (a.output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    (a.output/'payload-check.json').write_text(json.dumps(check(a.output),indent=2)+'\n')
    stage_notices(a.source,a.llvm_source,a.output)
    (a.output/'source-record.json').write_text(json.dumps({'base':verify(a.source)['base'],'dependencies':DEPS,
        'source_identities_sha256':sha(KIT/'source-identities.json'),'release_sha256':RELEASE_SHA,
        'llvm':'23.1.1','activation':'mode 2; actual compute/VM/render/client-fence/live-GOP proofs',
        'native_link':'run prepare_kc_proof.py and the generated private checker for these actual binaries',
        'installed':False,'hardware_tests':'OPEN'},indent=2)+'\n')
    print('PASS: common RDNA3 components built and signed. Stop before deployment; native link and hardware tests are separate.')

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('source','release','llvm-source','llvm-build','developer','sdk','gfx','x299','hao','kit','cache','resources','output'):
        p.add_argument('--'+key,type=Path,required=True)
    try: main(p.parse_args())
    except (OSError,ValueError,subprocess.CalledProcessError) as e: p.exit(1,'STOP: '+str(e)+'\n')
