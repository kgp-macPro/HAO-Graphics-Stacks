# Experimental HAO Xe-LP GG2 family tools

These are source tools for the [family build guide](../../docs/XE-LP-FAMILY-BUILD.md).
They do not change the existing `tools/iris_xe` / 9a49 reference.

Targets: physical/effective 8086:9a40, 9a59, 4680 or a780; Golden Gate
27.2.1 / 26B131, native Darwin 27.2.0. No target has a physical GG2 result.

- `build.py --family NAME` independently builds the shared explicit XeD
  kernel port, exact target personalities, all 81 Data userspace files,
  scoped RenderBox and separately guarded Full-Sync.
- `check.py` verifies all recorded payloads, strict signatures, target
  personalities and both generated UI guards. `compare.py` checks two builds.
- `prepare_assembly.py` derives a private trial from an owner EFI reference
  and prepares target-specific locked roles and an offline Data recipe.
  `register_assembly.py` refuses existing destinations.
- `install_data.py` is an offline assembly component, not a live installer.
- `prepare_link_probe.py` creates a private root-only collection proof;
  it requires the expanded pinned 25G342 KDK and HAO Intel KDK preparer,
  applies manifest runtime modes and checks the dependency executables.
  Its printed command never mounts or deploys a volume.
- `check_installed_gpu.py`, `check_collections.py` and `metal_readback.m`
  separate installed/loaded identities from actual target GPU execution.
- `test_renderbox_guards.py` executes each generated independent PCI guard
  with modeled registry ancestry and real CoreFoundation data lifetimes.

The shared kernel gate admits only unspoofed physical/effective 9a49,
9a40, 9a59, 4680 or a780 with explicit HAO opt-in. The packaged accelerator
and framebuffer personalities and both UI guards are restricted to the
single selected target. A separate GG owner/selected-route token gates the
required Compat start after the real host selection; an ABI1 plugin token
alone is insufficient. Missing/late/rejected owners and tgl-off refuse the
provider, while noaccel keeps the framebuffer guard. Existing older-OS contracts remain available;
new OS builds, other PCI IDs and mixed-GPU operation are unqualified.

Do not use the snapshot helper for kexts, collections, Data or EFI. Separate
System RenderBox trials use the existing native `--deploy` / `--rollback`
helper only after the target boots accelerated and passes readback.
A System rollback does not roll back Data or EFI.

See [sources and licenses](NOTICE.md). No generated Apple or Kit payloads,
EFI, code-signing credential or machine state is distributed here.
