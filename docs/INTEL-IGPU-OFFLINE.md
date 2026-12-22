# Intel iGPU source candidates — local build record

This document records **unpublished offline work** for HAO Golden Gate
`26B131`. It is not an installation guide. Apple and OCLP binaries stay in
the builder's local output, and none of these new outputs has been booted on
its target Intel GPU. The existing [Intel source and contributor
record](../stacks/INTEL-IGPU.md) remains the public status until hardware
results justify a change.

## Candidate matrix

| Target | Checked source and PCI binding | Local output built | Next gate |
| --- | --- | --- | --- |
| HD 4000, `8086:0166` | OCLP Ivy Bridge source plus [lythka's pinned HAO `intel-hd4000` pack](https://github.com/lythka/hao/tree/b3367205d7244fb4289a186cb487fea3f3a40235) | Seven OCLP core components staged; `libmetal-framebuffer.dylib` compiled and signed | Run the **ordered full HAO pack** and framebuffer probe on HD 4000; distinguish the active iGPU on a dual-GPU MacBookPro9,1 |
| HD 5500, `8086:1616` | OCLP Broadwell selection: `12.5-23.4` kernel, `12.5-25` Metal, `12.5` GL/VA/shared/OpenCL/GVA | 13 OCLP components staged, 134 files hashed and a local copy signed; a separate RenderBox variant with the weak-loaded adapter built and signed | Integrate the complete OCLP selection in an HAO image and test Metal, OpenCL, display and RenderBox on physical HD 5500 |
| HD 630, `8086:5912` | Tahoe `25G342` Kaby accelerator and framebuffer | Five signed userspace bundles, a local HAO extensions role and a signed four-file RenderBox overlay | Build a board-specific image and run direct/explicit framebuffer readback on the Intel device |
| UHD 630 Coffee Lake, `8086:3e92` | Tahoe `25G342` Kaby accelerator with Coffee framebuffer | Six signed userspace bundles, a local HAO extensions role and a signed four-file RenderBox overlay | Same image and physical checks on `3e92` |
| UHD 630 Comet Lake, `8086:9bc5` | Tahoe `25G342` Kaby accelerator with Coffee framebuffer | Six signed userspace bundles, a local HAO extensions role and a signed four-file RenderBox overlay | Same image and physical checks on `9bc5` |

The three `25G342` PCI personalities were checked against the local KDK, not
inferred from a retail GPU name. Kaby Metal and OpenGL executables were
reconstructed from the `25G342` dyld cache. The HAO structural checker found
zero non-Ivy-Bridge errors in both extracted images; its Ivy Bridge instruction
notices are expected for these later Intel drivers. The **unsigned** extracted
hashes are `e449e35c56ae69c525fe478df8208127f4e7ee0154e79d0835845a87f0d6fe70`
(Metal) and `615e06a1fa5ad8908048b2824917faf75e5915be5bcbdebc3cb2853b777864f6`
(OpenGL). The local HAO role manifests are `cbde7e1144c1df643862078a49d04c882043703c559a638988e67d37bb313c3c`
for `5912`, `0c8b2fa90a3587e1a08aa5c8fcc3a2e4be1d093e4943c30bfe12d85c66e5477a`
for `3e92`, and `5aea91efafee72583b0455cea0e3f4a96ec2fa1ede483d7103bf6ac30f2071af`
for `9bc5`. These hashes describe this local build, not a physical result.

## RenderBox architecture

The [X299 scoped helper](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/DECEMBER-20-SCOPED-RENDERBOX.md)
contains Radeon VII guards and X299 process decisions. The local HD 630/UHD
630 builds copy the pinned source, replace the device condition with a
fail-closed **Intel PCI vendor/device guard**, remove X299-specific app paths,
and compile three distinct helpers. The native `26B131` RenderBox cache was
found in this host's Preboot cryptex. Its UUID and the four stock framework
resource hashes matched the pinned build recipe, so all three **four-file
overlays** were built. Each overlay passed four out of four file hashes and a
reconstructed complete framework signature verification. Their manifest
SHA-256 hashes are `4e7f8a2e9cecf3391d7d1e326bfe8bc6b95405f54df888e55774b6155580cfd4`
(`5912`), `66184bb99ac0dc0289c4772d4bc05808e13d850582f21920f6636b1f9ff2db9f`
(`3e92`) and `7a7bfde39a0d6312c504f3803126bf99c5f55c645d07e2490f3a61c209594b31`
(`9bc5`). The Intel activation and pixel behavior still require exact-device
readback. A second clean HD 630 build reproduced the same overlay manifest
hash. Do not activate any helper based on an AMD result.

For HD 4000, [lythka's framebuffer-read
adapter](https://github.com/lythka/hao/tree/b3367205d7244fb4289a186cb487fea3f3a40235/patches/golden-gate-metal-framebuffer)
is the correct starting architecture: it lowers fragment framebuffer inputs
inside the legacy Metal driver, creates new shader identities and avoids Metal
device creation in the driver initializer. It must run **after** HAO's
`metalold-selectors` edit. Lythka's MacBookPro9,2 result and
[StefanAlMare's MacBookPro9,1 record](https://github.com/StefanAlMare/GoldenGate-MBP91/tree/551b6c20184b103486b51aa9af90e77a1c874e7e)
are useful physical references; the latter machine has HD 4000 and a discrete
GPU, so its logs must show which device actually rendered. Neither result
automatically qualifies our newly staged output.

The same source adapter compiles locally for a **Broadwell investigation**.
The OCLP `12.5-25` HD 5500 Metal binary has 13,736 bytes left after the new
64-byte weak-load command. The new dependency and ad hoc signature verify.
This proves only that the files can be built. It does not show that Broadwell
accepts the HD 4000 AIR transformation or that RenderBox draws correctly.

The extracted Kaby Metal binary has only **32 bytes** of load-command padding;
the 64-byte weak dependency does not fit. The HD 4000 driver edit therefore
cannot be reused on HD 630/UHD 630. Their RenderBox candidates instead keep
the driver unchanged and use the separately compiled, PCI-gated RenderBox
helper **only if** the exact target GPU's framebuffer probe demonstrates the
need for explicit destination copying. A native framebuffer pass may mean no
helper is needed.

## Reproduce the local stages

Use the scripts under [`tools/`](../tools/) with a clean output directory for
each run. They never write to an installed System volume, EFI or snapshot.
The inputs are a `25G342` KDK and extension shell, the same build's
`dyld_shared_cache_x86_64h`, the pinned HAO source commit above, and the
OCLP `Universal-Binaries.dmg` selected by its patchset. The local DMG used
here has SHA-256
`1c290781bc726759ff37a110ffcb7182a6c6fd3d8ebce112d134d482c8de52a3`.
Mount it read-only and use the mounted root as `OCLP_ROOT`.

1. Run [`intel_igpu_preflight.py`](../tools/intel_igpu_preflight.py) for each
   of `5912`, `3e92`, `9bc5` to audit donor files and exact PCI personalities.
2. Run [`intel_igpu_extract.py`](../tools/intel_igpu_extract.py) once to
   reconstruct the shared Kaby Metal/OpenGL programs and check their Mach-O
   structure. Build the three bundle sets with
   [`intel_igpu_overlay.py`](../tools/intel_igpu_overlay.py), then package each
   against a checked stock `25G342` HAO extensions role using
   [`intel_igpu_hao_role.py`](../tools/intel_igpu_hao_role.py).
3. Run [`build_hd4000_renderbox_adapter.py`](../tools/build_hd4000_renderbox_adapter.py)
   with the pinned HAO checkout. Run
   [`intel_hd4000_candidate.py`](../tools/intel_hd4000_candidate.py) with the
   mounted OCLP root to stage its core donor and adapter. The full HAO
   `intel-hd4000` recipe remains required.
4. Run [`intel_hd5500_overlay.py`](../tools/intel_hd5500_overlay.py) with the
   mounted OCLP root. Its 13 selected components include the OCLP RenderBox
   shader resource, OpenCL, GVA and camera companion. Run
   [`stage_hd5500_renderbox.py`](../tools/stage_hd5500_renderbox.py) only as a
   separate, untested driver-side variant. Sign either local copy with
   [`sign_intel_hd5500_overlay.py`](../tools/sign_intel_hd5500_overlay.py).
   The signer verified 23 Mach-O files and seven complete code objects in the
   base selection; the RenderBox variant contains 24 Mach-O files. OCLP's
   graphics-shared and framework **merge roots** lack standalone top-level
   executables or metadata, so their contained binaries are signed but the
   partial roots are completed only when merged into the target image.
5. Run [`stage_intel_renderbox_probes.py`](../tools/stage_intel_renderbox_probes.py)
   to compile the read-only capability probe. On each target, supply its
   **exact Metal device name** and record the actual PCI ID, registry ID,
   `framebufferRead`, explicit-copy and native pixel mismatches. The helper
   source builds are in
   [`stage_intel_renderbox_helper.py`](../tools/stage_intel_renderbox_helper.py).
   Its staged `prepare.py` builds the four-file overlay from a native
   `26B131` cache and matching stock RenderBox resources. Here the cache was
   `/System/Volumes/Preboot/Cryptexes/OS/System/Library/dyld` and the
   resources came from the running, unchanged RenderBox resource directory.
   The installed RenderBox binary itself was **not** used as input.

The HD 4000 **full upstream probe bundle** could not be rebuilt on this host:
Apple's separate Metal Toolchain is absent. The runtime adapter itself was
built and signed with Xcode clang and the local macOS 26.5 SDK. The Metal
Toolchain and a physical HD 4000 GPU are required to rerun lythka's offscreen
probe matrix.

## Qualification before any public release

Each target needs a clean board-specific HAO image with its own EFI, final
BootKC dependency and PCI attachment checks, installed-file hashes, a visible
desktop, Metal render **and compute readback**, OpenGL/OpenCL, video decode,
connectors, sleep/wake, and RenderBox pixel checks. HD 5500 needs a verified
HAO integration of the complete OCLP selection. HD 4000 needs the ordered HAO
pack and direct confirmation of the iGPU on dual-GPU hardware. Only then can
these offline source outputs become installable stack candidates. No Apple
binary or generated overlay belongs in the public Git repository.
