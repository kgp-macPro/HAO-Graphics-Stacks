# GPU installation order and the pre-transfer image check

The graphics role passing its offline build is not sufficient. The **selected
boot snapshot in the completed image** must contain the same intended GPU
files after the KDK merge, all later overlays and collection generation.
A physical transfer/readback proves the copy, not the correctness of its source.

## ZBook UHD 630 / Kaby: fixed in the normal build

The old pinned HAO sequence installed the signed role, then merged the KDK.
For this role the merge replaced three executables but retained the candidate
CodeResources. The resulting mixed bundles failed strict verification.
The initial ZBook instructions checked this inventory only after first boot.
That was too late; the corrected procedure checks it before transfer.

For **future builds**, the current X299 source patch and the ZBook source helper
embed this sequence in `golden-pristine.sh`:

1. Merge the Intel-only KDK normally.
2. Reinstall only the complete GPU bundles explicitly declared by the verified
   Kaby role, using HAO's normal installed-metadata rules. Other KDK bundles stay.
3. Normalize the Intel compiler plugin from x86_64h to x86_64, add its explicit
   GPUCompiler **32023** `libLLVM.dylib` dependency and update its existing ad-hoc signature through HAO's pinned
   `tahoe-donors/adhoc_signature.py`. Recovery needs no Xcode or
   `codesign_allocate` for this step.
4. Check the complete 132-entry GPU scope, all 13 Mach-O signatures in that
   scope and all eight complete code objects. Only then continue to the kernel
   file, collection linking, binding and the final snapshot.
5. Mount the completed file image read-only and check its **selected snapshot**
   again. No physical write or boot follows a failed check.

The LLVM install name is:

```text
/System/Library/PrivateFrameworks/GPUCompiler.framework/Versions/32023/Libraries/libLLVM.dylib
```

To make load-command space, the plugin correction removes one informational
`__TEXT,__const` section header. Its constant bytes remain at their original
offsets. A symbol requiring that header causes refusal. Only unreferenced signature-allocation padding is cleared before HAO's
normalizer updates the page hashes; the existing identity must be ad-hoc.
Original instruction
and data sections and exported symbol/address rows are retained. The final
checker derives the corrected unsigned bytes from the original role itself;
a new hash record alone cannot excuse different compiler code.

The installed compiler variant is recorded separately at
`usr/share/hao-gpu/kaby-26B131.json`. Existing donor roles, lock rows, reference
manifests, Runtime and EFI remain unchanged. The source hook is self-contained
inside the staged pristine script; it does not depend on host paths in Recovery.
It skips AMD and other roles without modifying their files.

The [ZBook build guide](ZBOOK-UHD630-BUILD.md#4-stage-and-assemble-using-the-original-intel-recovery-workflow)
contains the source correction and mandatory pre-transfer audit commands.
The post-boot GPU checker also understands this explicit compiler variant.
Scoped RenderBox and final Full-Sync retain their existing **post-boot** order.

## Comparison with X299 and Z790

| Route | GPU/Compiler handling | Required completed-image check |
| --- | --- | --- |
| ZBook / Kaby UHD 630 | Complete declared GPU bundles restored **after KDK**, Intel compiler/LLVM finalized **before KCs**. | `tools/zbook/check_image_gpu.py`: selected snapshot, complete GPU scope, corrected compiler provenance, strict signatures, KC hashes and image SHA-256. Separate existing EFI/KC binding review still applies. |
| X299 / Radeon VII | Existing Vega overlay, AMD providers and board-specific kernel repairs remain the X299 recipe. The Kaby hook performs no AMD change. | [X299 assembly and verification](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/BUILD.md#assemble-and-verify) and `sources/verify-x299-test-image.py`: GPU/Runtime/KC files from the explicitly selected boot snapshot, plus separate group, Preboot-role and image-ESP checks. Keep its own verified compiler route. |
| Z790 / Navi 21 | Existing complete Navi 21 role and **26B131** `libGPUCompilerImplLazy.dylib` pairing; separate post-KDK AMD PCI binding where selected. | [Z790 image audit](../ports/z790-navi21/BUILD.md#steps-34-integrate-graphics-and-rebuild-the-file-image): `inspect_navi21_image.py` checks complete installed bundles, strict signatures and the exact AMD compiler hash in the explicitly selected snapshot before its guarded writer accepts the audit. |

Do not apply the Intel compiler correction to AMD, copy one board's EFI/BootKC
into another build, or treat a matching disk-file hash as hardware qualification.
The [AMD kernel/PCI integration order](AMD-KERNEL-PCI-BINDING.md) remains separate.

## Validation and existing images

The [sanitized local validation](../evidence/zbook-kdk-compiler-prevention-20261229.json)
records restoration through the actual HAO installer, strict signatures,
compiler loading on 26B131, source-hook execution, parser cases and negative
checks. Privileged ownership/flag operations were mocked in the private
filesystem replay. No new full native image assembly or ZBook hardware boot
is claimed by these tests.

Mike's existing image was already transferred, and its first boot failed
before Welcome. Its narrow repair is a continuation for that existing image,
not the new installation procedure. **Do not ask him to rebuild or transfer
again for this documentation/source correction.** His working EFI is retained.
The [current ZBook status](ZBOOK-UHD630-BUILD.md) now records a user-reported
repaired desktop boot with graphics artifacts still under investigation.
Fresh builds must use the
corrected normal sequence and pass the image audit before their first transfer.
