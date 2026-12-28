# Navi 10 RX 5700 / RX 5700 XT: complete offline candidate

**Target:** Golden Gate **27.2.1 / `26B131`**, effective AMD PCI ID
**`1002:731f`**, with the original **Tahoe `25G342`** donor/cache and matching
KDK. The candidate combines the X6000 GPU role, corrected **Scoped RenderBox**
and final **Full-Sync**. **Offline checked; every hardware test is OPEN.**
No RX 5700/5700 XT accelerated boot, visible flicker correction, SDR/HDR,
sleep/wake, video, OpenCL or MPSGraph result is claimed.

[Stack/status entry](../stacks/NAVI10.md) · [Hash-only verification record](../evidence/navi10-731f-26b131.json)
· [Source controller](../tools/navi10/build.py) · [Existing installation routes](FRESH-BUILD-AND-SNAPSHOT-ROUTES.md)

## Components and implementation

The original donor already has `0x731f1002` in
`AMDNavi10GraphicsAccelerator`, `AMDGPUWrangler`,
`AMDRadeonNavi10Controller` and the X6000 HW Service personality. The local
role supplies the three matching KDK programs, preserves their machine code
and plist bindings, and uses the established five-bundle X6000 userspace
extraction/signing route. **No new kernel source port or PCI match edit is
needed for this ID.** Other device IDs are not included by this candidate.

Scoped RenderBox retains the corrected status/FileProvider profile, UI host
scope, widget/live-icon behavior and native `26B131` resources. Its Metal
registryID/IOPCIDevice guard permits only `1002:731f`. It is separate from
the WindowServer-scoped Full-Sync helper.

Full-Sync uses the existing **GFX10** HAO adaptation of proshkin2019's v20
source: shared queues, SDR/HDR ring synchronization, commit-time Managed
range notification and the bounded completed wait of **25 ms**. Existing
class, selector and layout checks remain. One
`@loader_path/../Frameworks/libHAORingSync.dylib` load command connects it to
the X6000 Metal carrier; the original carrier `__text` stays unchanged.
No separate MPSGraph heap or OpenCL correction is added by this base route.

Existing AMD/Intel package outputs and reference rows are unchanged. Only a
new `navi10-731f` target and its own locks are added. The original thirteen
December 24 outputs retain their dated evidence and identities.

## 1. Prepare the pinned local inputs

Use Python **3.12**, Xcode **26.5** clang/SDK and the HAO Patcher checkout at
**`b3367205d7244fb4289a186cb487fea3f3a40235`**. Keep the Graphics Stack and
HAO-X299 source checkouts separate from all Apple-derived output.

| Input | Required content |
| --- | --- |
| `--hao` | HAO Patcher checkout at the exact commit above; includes its cache extractor and load-command editor. |
| `--x299` | HAO-X299 source checkout; the RenderBox stager checks the pinned source/profile hashes. |
| `--stock-role` | Original `25G342` HAO extensions role. Hash excluding build.json: `7fa5a0773fc460dafa50a4720cd2670c19a9691e883b3d84427f186db99df786`. Preserve staging permissions; do not use an already modified GPU role here. |
| `--donor-extensions` | Original Tahoe `25G342` `System/Library/Extensions` directory. |
| `--donor-cache` | Matching Tahoe `25G342` extracted OS dyld-cache directory, including x86_64h. |
| `--kdk` | Original `KDK_26.7.3_25G342.kdk`. |
| `--native-cache` | Golden Gate **`26B131`** native x86_64 dyld-cache directory, not the Tahoe cache. |
| `--native-resources` | Native `26B131` `RenderBox.framework/Versions/A/Resources`, containing Info.plist, version.plist, archive.metallib and default.metallib. Their hashes are checked. |
| `--base-kit` | Locally extracted `Golden-Gate-27.3-Community-Kit-26C62`, used only to reproduce the recorded intermediate ring carrier. |
| `--kit` | Locally extracted `Golden-Gate-RX6000-Graphics-Installer` v20. Source, copy shader, licence and notice hashes are checked. |

The [donor preparation guide](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/BUILD.md)
and [stock-role reproducibility notes](INTEL-BUILD-REPRODUCIBILITY.md)
describe the Apple inputs and staging modes. The
[ring-source provenance guide](AMD-RINGSYNC-TRIAL.md) and
[v20 input instructions](CHRISTMAS-METAL-SYNC.md#inputs-and-tools)
identify the local source kits. **Extract them as data; do not run their
install.sh.** Apple binaries, the upstream source kit and embedded shader
remain local and retain their original terms.

## 2. Build the complete candidate twice

Run from the Graphics Stack repository root. Replace the input paths below
with the directories prepared above. Choose a **new output directory outside
the repository**. No sudo is required. The controller refuses an existing
output and never installs a driver, runs an installer, deploys a snapshot or
changes boot selection.

```sh
/path/to/python3.12 -B tools/navi10/build.py \
  --hao /path/to/hao-patcher-at-b3367205 \
  --x299 /path/to/HAO-X299 \
  --stock-role /path/to/25G342-assembly-inputs/extensions \
  --donor-extensions /path/to/25G342/System/Library/Extensions \
  --donor-cache /path/to/25G342/os-cache \
  --native-cache /path/to/26B131/dyld \
  --native-resources /path/to/26B131/RenderBox.framework/Versions/A/Resources \
  --kdk /path/to/KDK_26.7.3_25G342.kdk \
  --base-kit /path/to/Golden-Gate-27.3-Community-Kit-26C62 \
  --kit /path/to/Golden-Gate-RX6000-Graphics-Installer \
  --clang /path/to/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin/clang \
  --sdk /path/to/Xcode.app/Contents/Developer/Platforms/MacOSX.platform/Developer/SDKs/MacOSX26.5.sdk \
  --developer /path/to/Xcode.app/Contents/Developer \
  --out /path/to/new-private-navi10-731f
```

The controller performs **two independent donor extractions and builds**,
constructs the GPU role and scoped RenderBox in each, reproduces the pinned
intermediate carrier, upgrades both to final Full-Sync, and assembles the
final extensions roles. It then reconstructs the complete native RenderBox
layout without re-signing, runs the CPU/inactive-load tests and verifies the
complete outputs. The intermediate ring helper is **not** the final candidate
and is never activated.

## 3. Inspect and repeat the checks

```sh
/path/to/python3.12 -B tools/navi10/verify_candidate.py \
  --work /path/to/new-private-navi10-731f
```

| Output below the chosen work directory | Purpose |
| --- | --- |
| `candidate/extensions-role/` | Complete final HAO role, with Full-Sync already in the Metal bundle; manifest and `build.json` lock included. |
| `candidate/complete-renderbox-framework/RenderBox.framework/` | Complete native framework/resources and corrected scoped helper, with verified original overlay signatures. |
| `candidate/scoped-renderbox-overlay/` | Four-file RenderBox overlay: carrier, helper, default.metallib and resource seal. |
| `candidate/metal-full-sync-overlay/` | Three-file Metal overlay: carrier, Full-Sync helper and resource seal. It updates the exact recorded intermediate carrier, not an arbitrary installed bundle. |
| `run-a/role/`, `run-b/role/` | Base roles before synchronization, retained for provenance and the established board-integration sequence. |
| `run-a/full-sync/source/` | Reviewable derived source and retained upstream licence/notice. The second build has its own output. |
| `offline-verification.json`, `logs/`, `config.json` | Final result, original build logs and exact local input paths. |

Checks include matching bytes, modes and symlinks across both builds, every
one of the **7,710 final manifest entries**, HAO row locks, exact overlay
scope, strict signatures of five userspace and three kernel roots, complete
RenderBox signatures, original kernel/Metal machine code, unchanged PCI
metadata and one Full-Sync load dependency. **47 actual-source PCI guard
cases** pass. Both pairs of signed helpers load off-scope without activation,
Metal device factories or a physical IOKit client opening.

The inherited role distinguishes staged files at `0600` and extracted
userspace directories at `0700` from manifest installation modes
`0644`/`0755`. These modes are recorded and checked, not applied to an installed
System. The final Metal container carries its own checked modes. Use this
candidate's verifier for these final roles.

| New reference | SHA-256 |
| --- | --- |
| Base role, excluding build.json | `3eb82fd875eb15498ec24fdcc96c6d017c3e80fc5062bd55903ce718850a473e` |
| Final role, excluding build.json | `3fa206b69e8e66a8a6bd19e30fd2b13387e027132382b91c154e9e8e9fdf0aae` |
| Full-Sync helper | `fe1a21b51f18f6e4440aa1ca62f3597eb46fea4967e45522f0b6659c57786573` |
| Full-Sync three-file overlay manifest | `cff39edadad0f975ab0ac556eeb6515078eb8c72ce001a1cb366a945b8ece767` |

These are new Navi 10 references; existing families' references are unchanged.

## Physical integration and remaining qualification

This builds **components**, not a universal boot image or EFI. No
board-specific BootKC/SystemKC or native kernel-link proof is supplied by
this offline result. Keep the working board EFI and existing installation
sequence: build/bind the board's base HAO image, obtain a working accelerated
desktop, then apply the corrected scoped RenderBox and final Full-Sync through
the established [post-setup snapshot route](FRESH-BUILD-AND-SNAPSHOT-ROUTES.md).
Do not install an earlier ring overlay over the final candidate. Do not apply
both the complete final Metal bundle and its update overlay as separate fixes.

Before a later hardware trial, verify the actual installed GPU ID/revision,
component hashes, accelerator attachment and collection/EFI binding. The
[first-setup preflight](FRESH-BUILD-AND-SNAPSHOT-ROUTES.md#first-physical-setup-boot)
retains the language policy and additional-drive isolation; keep the target's
required FAT EFI connected. None of these offline checks proves a physical
RX 5700/5700 XT result. [Hardware reports are welcome](../CONTRIBUTING.md).

## Credits and licences

Apple supplies the original donor/native programs and resources;
[lythka/HAO](https://github.com/lythka/hao) supplies the extraction, editing
and assembly foundations; [NullMoth/Liberator](https://github.com/nullmoth/liberator)
supplies the original RenderBox correction work; and
[proshkin2019](https://github.com/proshkin2019) supplies the v20 synchronization
source. KGP/Codex implemented this guarded HAO integration, role packaging
and offline checks. The upstream PolyForm Noncommercial licence remains in
force for the derived synchronization helper. No Apple or kit payload is
distributed here. [Full credits](../CREDITS.md).
