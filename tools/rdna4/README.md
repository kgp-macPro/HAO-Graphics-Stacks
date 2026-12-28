# Common RDNA4 HAO candidate tools

Start with the [complete family build and qualification guide](../../docs/RDNA4-FAMILY-BUILD.md).
Golden Gate 27.2.1 / `26B131`, native Darwin `27.2.0`; physical tests **OPEN**.

- `patches/0001-hao-26b131-family.patch` adapts pinned RX4Darwin v0.6.0.
- `build_candidate.py` builds the common Navi 44/Navi 48 core with both
  firmware sets, stages the Metal/Data/EFI payload and verifies its signatures.
- `prepare_kc_proof.py` and `check_private_kc.py` prepare and link an isolated
  offline collection and require the exact embedded RDNA4/Lilu UUIDs.
- `build_renderbox_full_sync.py` builds native Scoped RenderBox and the
  direct RDNA4 Metal Full-Sync carrier from locally supplied pinned inputs.
- `check_candidate.py` and `verify_full_stack.py` check every payload byte,
  mode, symlink, signature, carrier dependency and independent rebuild.
- `test_renderbox_full_sync.py`, `test_sync_shaders.py` and `rdna4_ui/tests`
  exercise guards/scope/synchronization with CPU models and the compiler CLI.
  No driver or GPU is loaded by these checks. The inactive-load smoke test
  loads only the two actual helpers in a rejected test process.
- `references` contains hash-only reference manifests and qualification
  reports, not the referenced Apple or upstream binary payloads.

These are build/check tools, not an installer. A System `--deploy` /
`--rollback` does not undo Data or EFI. The hardware handoff must preserve
those separately. Existing Radeon VII and other GPU references are unchanged.

[Sources, licenses and distribution boundary](NOTICE.md).
