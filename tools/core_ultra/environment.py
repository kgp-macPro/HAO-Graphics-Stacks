"""Explicit, work-directory-only environment shared by the Core Ultra recipes."""
import json, os
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
config_path=Path(os.environ['HAO_CORE_ULTRA_CONFIG']).resolve()
cfg=json.loads(config_path.read_text())
w=Path(cfg['work']).resolve();dev=Path(cfg['developer']);sdk=Path(cfg['sdk'])
cc=dev/'Toolchains/XcodeDefault.xctoolchain/usr/bin/clang'
env=dict(os.environ)
env.update(DEVELOPER_DIR=str(dev),SDKROOT=str(sdk),CODESIGN_ALLOCATE=str(cc.parent/'codesign_allocate'),
 CARGO_HOME=str(w/'cargo-home'),RUSTC=str(w/'out/rust/bin/rustc'),CARGO_PROFILE_RELEASE_STRIP='none')
env['PATH']=':'.join(str(p) for p in (w/'out/mesa-host/bin',w/'out/glslang-prefix/bin',w/'out/python/bin',
 w/'out/toolprefix/bin',w/'out/rust/bin',cc.parent,Path('/usr/bin'),Path('/bin'),Path('/usr/sbin'),Path('/sbin')))
env['PKG_CONFIG_LIBDIR']=str(w/'out/prefix/lib/pkgconfig')+':'+str(w/'out/sdk-pc')
