# Core Ultra 8086:7d67 / 26B131 source candidate

Pinned WTLIntelGfx/XeGfx kernel and Intel userspace build, with separately
namespaced HAOWTLMetal, corrected Scoped RenderBox and Full-Sync.

**Experimental, offline checked; all hardware tests OPEN. This candidate is
intentionally bound to Golden Gate 27.2.1 / 26B131, native Darwin 27.2.0.**
The binding is enforced in code, not just recorded in metadata. No support for
27.3, 27.3.1 or later builds is claimed. Existing packages are unchanged.

Use the [complete build and proof guide](../../docs/CORE-ULTRA-200S-7D67-BUILD.md),
[component/status table](../../stacks/CORE-ULTRA-200S.md),
[offline evidence](../../evidence/core-ultra-7d67-26b131.json) and
[component notices](NOTICE.md). No compiled driver, Apple file, firmware blob
or upstream embedded shader is distributed here. Build from your own inputs.

`build.py --help` lists the stages. Commands write only into the explicit new
work directory and temporary build-tool aliases. They do not install or load
a driver, alter an EFI, choose a snapshot or reboot. The generated private
collection checker alone needs root ownership of its private input copies.
