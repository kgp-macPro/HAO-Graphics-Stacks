# Common RDNA3 HAO source candidate

Start with the [complete build and qualification guide](../../docs/RDNA3-FAMILY-BUILD.md).
Golden Gate 27.2.1 / `26B131`, native Darwin `27.2.0`; **all hardware tests OPEN**.

- `prepare_source.py` applies the exact reviewed common GEN=3 source delta to
  pinned RX4Darwin v0.5.0. All 93 changed/new source identities are checked.
- `bootstrap_llvm.py` builds the isolated LLVM 23.1.1 AMDGPU toolchain from its
  digest-pinned source archive. It does not change global tool selection.
- `build_candidate.py` builds the three native shader translators, AddrLib,
  kernel, Metal bundle, scoped RenderBox and Full-Sync. Actual production
  proof/profile, loader and UI-model checks run on the CPU.
- `check_candidate.py` verifies inventory, modes, symlinks and strict signatures.
- `prepare_kc_proof.py` and `check_private_kc.py` create an isolated native
  collection and require the exact candidate and Lilu member UUIDs.
- `references` contains hash-only evidence of the reviewed local build, not
  Apple frameworks, compiler binaries, firmware or installable driver payloads.

This is one experimental Navi31/32/33 source route, not separate Vermilion or
RedNavi distributions. Explicit mode 2 can expose the native Metal/UI backend
only after actual GPU boot proofs. A CPU-model PASS cannot supply those proofs.
Mode 1 retains the survey; the default is inert.

These are build/check tools, not an installer. Stop before physical deployment.
System snapshot `--deploy` / `--rollback` does not restore Data or EFI; both need
their own reviewed test handoff and fallback. Existing GPU references are unchanged.

[Sources, retained notices and distribution boundaries](NOTICE.md).
