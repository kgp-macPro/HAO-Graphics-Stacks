# Z790: start from zero

This is the preparation guide for a **new Intel Z790 / Navi 21 HAO build**.
It explains where the downloads come from, what must already work, and how
to reach the [current build sequence](BUILD.md) with the right inputs.

The recorded hardware result is Doğan's **ASUS ROG Maximus Z790 Dark Hero,
i5-14600K and RX 6800 XT**. Another Z790 board, an RX 6800 without XT, or a
different destination SSD requires its own [hardware adaptation](ADAPTATION.md).
The existing target and disk writer are tied to the recorded machine and
image. Downloading them does not create a ready-to-boot EFI for another PC.

Already booting HAO? Use the [fresh-build/existing-installation route map](../../docs/FRESH-BUILD-AND-SNAPSHOT-ROUTES.md)
before deciding to rebuild. Existing Intel HD/UHD installations have a
separate [continue-from-your-current-installation guide](../../docs/INTEL-EXISTING-HAO.md).

## 1. Understand the route before making a USB stick

For this Z790 route, HAO is built from pinned source and local Apple inputs.
The sequence is:

1. Establish a working Intel Tahoe build host and retain your own working EFI.
2. Obtain and verify the downloads below in a new work folder.
3. Review the board, GPU, source target and private EFI for this machine.
4. Produce the input roles, build the GPU candidate, then assemble and check
   a file image with its own BootKC and matching EFI.
5. Prepare a separate EFI USB and transfer the checked image to a dedicated
   test SSD using a transfer plan reviewed for that exact destination.
6. Reach the desktop, then apply and verify the ordered post-install fixes.

The USB's EFI boots the separately prepared target system; copying an EFI
folder to a USB stick does not install macOS 27. The first preparation steps
below only download source or read local information. They do not write an EFI
partition, create an OS image or select a physical disk.

## 2. Prerequisites

| Requirement | What to have ready |
| --- | --- |
| Intel build host | A working Intel Tahoe system. The published Z790 producer/bootstrap/final-builder helpers explicitly require host build **25G429**. A different host build needs a reviewed adaptation; downloading the donor installer does not change the host. |
| Own hardware baseline | Your own working OpenCore EFI for the target board, retained privately. Record the board model/revision, BIOS version, CPU, GPU and PCI ID, Ethernet, USB map and storage layout. Use a clean baseline that boots Tahoe on this board. |
| Compiler and Python | Git, **Python 3.14**, and working Xcode compiler tools with an explicitly selected compatible macOS SDK. Record the compiler/SDK before building; do not assume the newest SDK reproduces the pinned output. |
| Build space | APFS workspace for downloads, extracted inputs and file images. The existing builders check **240 GiB free on the image-build volume**, **15 GiB on the input volume**; bootstrap also checks **20 GiB on the HAO store volume**. These checks are not a total storage estimate: archives, extraction and retained attempts need additional space. |
| Test destination | A separate SSD able to hold the **100 GiB file image**, plus a USB stick for the private test EFI. The reference destination is a 240 GB ADATA; another disk needs its own transfer checks. Keep the working OS, source image and backup off that destination. |
| Assistance | Familiarity with Terminal and source builds, or help from a coding assistant/experienced builder. Begin with one machine and one GPU. |

If the target currently runs only Sonoma/Sequoia, first establish the Tahoe
build environment and its own working hardware configuration. Keep the
current boot path as the fallback while doing that. The
[OpenCore Install Guide](https://dortania.github.io/OpenCore-Install-Guide/)
is background material; it is not a prepared HAO recipe for every Z790 board.

Record the current environment in Terminal:

```sh
sw_vers
uname -m
xcode-select -p
xcrun --find clang
xcrun --sdk macosx --show-sdk-path
python3.14 --version
df -h
```

A missing command is a prerequisite to resolve, not a reason to run the
image builder anyway. Keep private SMBIOS identifiers and personalized EFI
files local when sharing the results.

## 3. Download sources, tools and Apple inputs

HAO's [upstream project](https://github.com/lythka/hao) has its own evolving
release profiles. This documented Z790 route uses the historical pins below;
its results do not qualify a newer upstream installer or default branch.

| Download | Source and required version |
| --- | --- |
| HAO Patcher source | [Upstream](https://github.com/lythka/hao); fetch commit `b3367205d7244fb4289a186cb487fea3f3a40235` as shown below. The older `hao-patcher` repository URL redirects to this project. |
| HAO Runtime source | [Upstream Runtime](https://github.com/lythka/hao-runtime), commit `5a7d3fc49758f1555042a5a6f0fb6523a56b124b`. |
| Graphics sources and Z790 documentation | [HAO Graphics Stacks](https://github.com/kgp-macPro/HAO-Graphics-Stacks). |
| Python | [Official macOS downloads](https://www.python.org/downloads/macos/); select a **3.14** release for these scripts. |
| Xcode and compiler tools | [Apple Xcode resources](https://developer.apple.com/xcode/resources/) and [Apple downloads](https://developer.apple.com/download/all/?q=Xcode). Select a version compatible with the Tahoe host and record its SDK. |
| OpenCore | [1.0.5 release](https://github.com/acidanthera/OpenCorePkg/releases/tag/1.0.5), specifically [OpenCore-1.0.5-RELEASE.zip](https://github.com/acidanthera/OpenCorePkg/releases/download/1.0.5/OpenCore-1.0.5-RELEASE.zip), including its matching `ocvalidate`. |
| Golden Gate target | [Apple CDN: UniversalMac_27.2.1_26B131_Restore.ipsw](https://updates.cdn-apple.com/2026FallFCS/c202a724-db7e-4d56-917b-110aa0226507/UniversalMac_27.2.1_26B131_Restore.ipsw). This input is an **IPSW**, not a macOS 27 InstallAssistant package. |
| Tahoe donor installer | [Apple CDN: InstallAssistant.pkg, 25G342](https://swcdn.apple.com/content/downloads/02/21/142-54128-A_OWMUBNYT6S/xlorkwl2msc8dgn34ayr8dk2jm8xka68z3/InstallAssistant.pkg). This is the donor build, separate from the 25G429 build host. |
| Matching donor KDK | [Dortania 25G342 release](https://github.com/dortania/KdkSupportPkg/releases/tag/25G342), [direct KDK DMG](https://github.com/dortania/KdkSupportPkg/releases/download/25G342/Kernel_Debug_Kit_26.7.3_build_25G342.dmg), or [Apple KDK downloads](https://developer.apple.com/download/all/?q=Kernel%20Debug%20Kit). The mirror does not require an Apple Developer login. |
| Builder support | [Dortania PatcherSupportPkg 2.0.5](https://github.com/dortania/PatcherSupportPkg/releases/download/2.0.5/Universal-Binaries.dmg). The documented producers acquire/check other pinned support archives, including `ipsw` 3.1.737; a globally installed newer tool is not a substitute. |

Use the [recorded Apple input hashes](STEP-BY-STEP.md#7-obtain-the-remaining-pinned-apple-inputs-locally)
and the [OpenCore archive/APFS-driver pins](STEP-BY-STEP.md#3-prepare-the-locally-required-inputs)
to verify the complete files with `shasum -a 256`. These linked sections
retain the pin inventory; their historical image/EFI instructions are not
an alternative installation order. Apple inputs are downloaded from Apple
or the stated KDK mirror, not distributed in this graphics repository.

If an exact download is unavailable or its hash differs, retain the result
and resolve that input first. Renaming a newer installer or KDK does not
produce the pinned build. The initial Runtime also has a documented
[source-identified archive/completion route](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/BUILD.md#the-missing-hao-runtime-release-asset);
that archive alone is not the completed Runtime or the later desktop fixes.

## 4. Create a new local source workspace

Run this in Tahoe Terminal after Git is available. It stops if the work
folder already exists, so an earlier attempt is preserved. These commands
only clone/fetch source and select the historical commits.

```sh
(
  set -eu
  Z790_WORK="$HOME/z790-hao-work"
  if [ -e "$Z790_WORK" ]; then
    echo "Work folder already exists; choose a new folder or review the existing attempt." >&2
    exit 1
  fi
  mkdir -p "$Z790_WORK/downloads"
  git clone https://github.com/kgp-macPro/HAO-Graphics-Stacks.git "$Z790_WORK/HAO-Graphics-Stacks"
  git clone https://github.com/lythka/hao-patcher.git "$Z790_WORK/hao-patcher"
  git -C "$Z790_WORK/hao-patcher" fetch origin b3367205d7244fb4289a186cb487fea3f3a40235
  git -C "$Z790_WORK/hao-patcher" checkout --detach b3367205d7244fb4289a186cb487fea3f3a40235
  git clone https://github.com/lythka/hao-runtime.git "$Z790_WORK/hao-runtime"
  git -C "$Z790_WORK/hao-runtime" fetch origin 5a7d3fc49758f1555042a5a6f0fb6523a56b124b
  git -C "$Z790_WORK/hao-runtime" checkout --detach 5a7d3fc49758f1555042a5a6f0fb6523a56b124b
  git -C "$Z790_WORK/hao-patcher" rev-parse HEAD
  git -C "$Z790_WORK/hao-runtime" rev-parse HEAD
  python3.14 -I -B "$Z790_WORK/HAO-Graphics-Stacks/tools/verify_repo.py"
)
```

Check that both printed commits match this page. Opening a commit-specific
README in a browser does not pin a local clone. Keep the two HAO trees at
their separate pins; the Runtime is not selected by pinning the Patcher.
Save the complete Apple archives under the new workspace's `downloads`
folder and record their hashes. No HAO source patch, input producer or
Runtime compilation has been run by the block above.

## 5. Work with a coding assistant

For someone new to this build, hands-on assistance is strongly recommended.
[Codex](https://openai.com/codex/) or [Claude Code](https://code.claude.com/docs/en/overview)
are options; Google's [Gemini CLI](https://geminicli.com/docs/) is another.
Use an assistant that can inspect the local checkout and exact Terminal
output. An experienced builder can also follow the process without AI.
Provider choice does not establish hardware compatibility.

Give the assistant this starting brief, replacing the bracketed information:

```text
Help me prepare a separate HAO Golden Gate 26B131 build for my own PC.
Hardware: [board/revision, BIOS, CPU, exact GPU/PCI ID, storage].
Current macOS/build: [version/build]. Workspace and free APFS space: [paths/space].
My working private EFI is available locally at [path]; keep its identity private.
Read ports/z790-navi21/START-HERE.md, BUILD.md and ADAPTATION.md first.
Inventory prerequisites and source/input pins before producing anything.
Distinguish the 25G429 host from the 25G342 donor installer/KDK.
Review a separate target and EFI for my hardware; preserve installed EFI,
BIOS, reference packages and the working OS during preparation.
Keep board, host, hash and disk guards. Explain any mismatch; do not remove
a guard just to make a command pass. Do not copy Doğan's ADATA disk command.
Start with source/download verification and a hardware adaptation report.
Treat first boot and the later desktop fixes as separate milestones.
```

Share the exact failed command and output when asking for help. Record new
build hashes as new evidence; a passing command or an AI prediction is not
a physical boot or GPU qualification result.

## 6. Continue from preparation to the current build

Before proceeding, have a short report containing the host build and
compiler/SDK, source commits, archive hashes, free workspace, board/GPU
details, private working-EFI location and proposed test SSD. No disk has to
be erased to produce this report.

Use [ADAPTATION.md](ADAPTATION.md) to review the source target, ACPI/USB/PCI
paths, per-entry EFI audit and destination checks for your machine. The
published producer scripts still have Doğan-specific checks; this page
does not generalize them. A different board/host/disk needs that adaptation
before its production/transfer commands become an executable route.

Then follow [BUILD.md](BUILD.md) as the current ordering, using the
[producer record](firstboot/INPUT-PRODUCTION.md) only to locate each input's
producer and evidence. The older base-first `final-3` image and historical
disk-writing sequence remain superseded. Build and audit the new image's
own GPU files, BootKC and bound EFI before preparing its private boot USB
and a transfer for the identified SSD.

This preparation follows the structure of the [X299 build guide](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/BUILD.md),
but its [reproduction boundaries](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/BUILD-PATHS.md)
also apply: the original X299 assembly is documented, an independent clean-host
rebuild is not fully confirmed, and today's later fixes are separate from
that initial image. X299 Radeon VII donors, repair offsets and EFI are not
Z790/Navi 21 inputs. This page supplies a clear start, not a newly verified
end-to-end installation on every Z790.

## 7. Expect a first-boot desktop, then finish the installation

**Reaching the desktop does not mean all post-installation fixes are present.**
Follow the [Z790 post-boot order](POST-BOOT.md), including Finder navigation,
the matched Control Center interface/thunk set, [scoped RenderBox and
Finder/Dock/icon-cache work](RENDERBOX-TRIAL.md), then the
[final Full-Sync stage](BUILD.md#step-7-full-rx-6800-xt-metal-synchronization)
with its input and activation checks. Control Center and WLAN/Bluetooth
icon rendering are distinct from having working wireless hardware.

The [complete X299 fix/source index](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/FIX-SOURCE-INDEX.md)
explains the broader fixes; select their Z790/GPU-specific application from
the linked post-boot guides. Do not deploy Radeon VII-specific graphics
binaries on Navi 21. Doğan's [later flicker-free SDR report](../../docs/DECEMBER-24-RX6800XT-SDR.md)
belongs to the corrected installation; HDR artifacts remain open and another
board/GPU does not inherit that result.
