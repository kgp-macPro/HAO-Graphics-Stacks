#!/usr/bin/env python3
"""Build scoped and Full-Sync Xe RenderBox components and separate overlays.

Offline only. Deployment requires the exact Xe GPU role, native 26B131 kernel,
accelerated desktop and readback qualification. The overlays contain System
RenderBox files only; Data, kexts and EFI are never snapshot payloads.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


sys.path.insert(0,str(Path(__file__).resolve().parent))
from targets import target

def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def run(*command, env=None):
    result = subprocess.run([str(x) for x in command], env=env, text=True,
                            capture_output=True, umask=0o022)
    if result.returncode:
        raise RuntimeError(f'{command[0]} failed: {result.stderr[-2400:]}')
    return result.stdout


def replace(path, before, after):
    data = path.read_text()
    if data.count(before) != 1:
        raise ValueError(f'expected one source anchor in {path.name}: {before[:80]}')
    path.write_text(data.replace(before, after))


def build(args):
    selected=target(args.family)
    target_name='xelp-'+selected['device']+'-research'
    if os.geteuid() == 0:
        raise ValueError('Run without sudo: local research build only')
    out = args.output.resolve()
    if out.exists():
        raise ValueError('Choose a new output directory')
    # Prevent any supplied destination from containing or replacing its inputs.
    protected = [args.gfx, args.x299, args.hao, args.kit, args.resources,
                 args.cache, args.clang, args.sdk]
    for path in protected:
        path = path.resolve()
        if out == path or out in path.parents or path in out.parents:
            raise ValueError(f'output overlaps an input: {path}')
    sys.path.insert(0, str(args.gfx.resolve() / 'tools'))
    import stage_intel_renderbox_helper as rb
    import stage_family_ringsync_trial as family
    import metal_sync_engine as engine
    from intel_build_environment import build_environment
    env, toolchain = build_environment(args.clang, args.sdk)
    upstream = engine.check_kit(args.kit)
    editor = args.hao / 'patches/metalold-selectors/src/add_weak_dylib.py'
    if sha(editor) != family.common.EDITOR_SHA:
        raise ValueError('pinned load-command editor differs')
    out.mkdir(parents=True)
    rb.TARGETS[target_name] = selected['device']
    staged = out / 'scoped-source'
    rb.build(args.x299.resolve(), staged, target_name,
             args.sdk.resolve(), args.clang.resolve())
    source = staged / 'source'
    prepare = source / 'prepare.py'
    # Retain the complete locally extracted framework, not the preparer's live
    # overlay. No installation manifest is emitted by this research builder.
    replace(prepare, '        overlay.rename(args.output)',
            '        framework.rename(args.output)')
    replace(prepare, "        print(f'Generated four-file HAO overlay at {args.output}')",
            "        print(f'Built local research framework at {args.output}; NOT deployable')")
    framework = out / 'RenderBox.framework'
    run(sys.executable, '-I', '-B', prepare, args.hao.resolve(),
        args.cache.resolve(), args.resources.resolve(), framework, env=env)
    version = framework / 'Versions/A'
    before_resources = {str(p.relative_to(version)): sha(p)
                        for p in (version / 'Resources').rglob('*') if p.is_file()}
    base_framework = out / 'scoped-RenderBox.framework'
    shutil.copytree(framework, base_framework, symlinks=True)
    binary = version / 'RenderBox'
    binary_text = engine.text_hash(binary)
    sync_source = out / 'sync-source'
    sync_source.mkdir()
    derived = engine.derive_engine(args.kit / 'Sources/amd_onequeue.m', 'Intel')
    # Gate the WindowServer sync adaptation independently of RenderBox's guard.
    # A missing/default non-Xe device leaves the trial inactive.
    anchor = 'static int hao_v20_install_checked(void) {\n'
    if derived.count(anchor) != 1:
        raise ValueError('Full-Sync source anchor differs')
    derived = '#import "IntelPCIDeviceGuard.h"\n' + derived.replace(anchor, anchor +
        '    if (!HAOIntelDeviceAllowed(MTLCreateSystemDefaultDevice())) return 0;\n')
    sync_m = sync_source / 'xe-full-sync.m'
    sync_m.write_text(derived)
    for name in ('IntelPCIDeviceGuard.h', 'IntelPCIDeviceGuard.m'):
        shutil.copyfile(source / name, sync_source / name)
    shutil.copyfile(args.kit / 'Sources/rs_copy_metallib.h', sync_source / 'rs_copy_metallib.h')
    for name in ('LICENSE', 'NOTICE.md'):
        shutil.copyfile(args.kit / 'Upstream' / name, sync_source / ('UPSTREAM-' + name))
    helper = version / 'libHAORingSync.dylib'
    dependency = '@loader_path/libHAORingSync.dylib'
    run(args.clang.resolve(), '-arch', 'x86_64', '-isysroot', args.sdk.resolve(),
        '-mmacosx-version-min=26.0', '-O2', '-fno-objc-arc', '-fblocks', '-dynamiclib',
        '-Werror=implicit-function-declaration', '-Wno-deprecated-declarations',
        '-ffile-prefix-map=' + str(sync_source) + '=src',
        '-Wl,-install_name,' + dependency, '-I', sync_source,
        '-framework', 'Foundation', '-framework', 'Metal', '-framework', 'IOSurface',
        '-framework', 'CoreFoundation', '-framework', 'IOKit', sync_m,
        sync_source / 'IntelPCIDeviceGuard.m', '-o', helper, env=env)
    linked = out / 'rbfix-linked.tmp'
    adapter = version / 'rbfix.dylib'
    run(sys.executable, '-I', '-B', editor, adapter, linked, dependency, env=env)
    linked.replace(adapter)
    for path in (helper, adapter):
        path.chmod(0o755)
    for path in (helper, adapter, framework):
        run('/usr/bin/codesign', '--force', '--sign', '-', '--timestamp=none',
            '--signature-size', '0', path, env=env)
    run('/usr/bin/codesign', '--verify', '--deep', '--strict', framework, env=env)
    run('/usr/bin/lipo', helper, '-verify_arch', 'x86_64')
    if engine.text_hash(binary) != binary_text:
        raise ValueError('native RenderBox code changed during Full-Sync integration')
    after_resources = {str(p.relative_to(version)): sha(p)
                       for p in (version / 'Resources').rglob('*') if p.is_file()}
    if before_resources != after_resources:
        raise ValueError('original RenderBox resources changed')
    if dependency not in run('/usr/bin/otool', '-L', adapter):
        raise ValueError('Full-Sync dependency missing')
    record = {
        'format': 1, 'target': target_name, 'pci_id': selected['pci_id'],
        'target_build': '26B131', 'status': 'offline experimental Xe components; physical qualification pending',
        'live_gpu_install_supported': False, 'physical_status': 'not tested on '+selected['label'],
        'kernel_port_status': 'provided separately by the HAO Xe GG2 builder; verify candidate record',
        'scope': 'scoped UI RenderBox + separately PCI-gated WindowServer Intel Full-Sync',
        'resources': after_resources,
        'native_resource_compatibility_on_xe': 'not established; do not substitute another Intel family shader',
        'renderbox_text_unchanged_during_sync': True,
        'gfx10_offsets': False, 'upstream_sync_inputs': upstream, 'toolchain': toolchain,
        'output_files': {str(p.relative_to(framework)): {'sha256': sha(p),
                         'mode': oct(p.stat().st_mode & 0o777)}
                         for p in sorted(framework.rglob('*')) if p.is_file() and not p.is_symlink()},
        'output_symlinks': {str(p.relative_to(framework)): os.readlink(p)
                            for p in sorted(framework.rglob('*')) if p.is_symlink()},
        'input_versions': {'x299': run('/usr/bin/git', '-C', args.x299, 'rev-parse', 'HEAD').strip(),
                           'graphics': run('/usr/bin/git', '-C', args.gfx, 'rev-parse', 'HEAD').strip(),
                           'hao': run('/usr/bin/git', '-C', args.hao, 'rev-parse', 'HEAD').strip()},
        'source_sha256': {str(p.relative_to(out)): sha(p)
                         for p in sorted(out.rglob('*')) if p.is_file() and p.suffix in ('.m', '.h', '.py', '.inc')},
        'system_efi_snapshot_changes': False,
    }
    import stage_renderbox_ringsync_trial as overlays
    overlay_hashes = {}
    for kind, source_framework, names in (
        ('scoped', base_framework, ('RenderBox', 'rbfix.dylib', 'Resources/default.metallib', '_CodeSignature/CodeResources')),
        ('full-sync-first', framework, ('RenderBox', 'rbfix.dylib', 'libHAORingSync.dylib', 'Resources/default.metallib', '_CodeSignature/CodeResources')),
        ('full-sync-update', framework, ('RenderBox', 'rbfix.dylib', 'libHAORingSync.dylib', '_CodeSignature/CodeResources'))):
        overlay_hashes[kind] = overlays.overlay(out, selected['family']+'-experimental', kind, source_framework, names)
    record['overlay_manifest_sha256'] = overlay_hashes
    (out / 'component-record.json').write_text(json.dumps(record, indent=2, sort_keys=True) + '\n')
    print('PASS: offline '+selected['pci_id']+' RenderBox + Full-Sync components, strict signatures')
    print('Physical Xe qualification pending. Do not deploy before the installed GPU and Metal checks.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--family',required=True)
    for name in ('gfx', 'x299', 'hao', 'kit', 'resources', 'cache', 'clang', 'sdk', 'output'):
        cli.add_argument('--' + name, type=Path, required=True)
    try:
        build(cli.parse_args())
    except (OSError, ValueError, RuntimeError) as error:
        cli.exit(1, f'STOP: {error}\n')
