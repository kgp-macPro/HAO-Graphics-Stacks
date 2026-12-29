# Navi 23 `1002:73ff` on HAO Golden Gate `26B131`

**December 29 — first Ryzen desktop-boot success reported in this project:**
[artefvck reports Navi 23 and Picasso desktop boots on Ryzen 5 3400G](../docs/DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md)
after a Zen+-related AvatarKit/VFX workaround. **User report; CPU patch
unreviewed and post-installation OPEN.** It does not qualify the exact
Scoped RenderBox/Full-Sync output or extend this `73ff` package to Picasso
`15d8`. Existing role/reference hashes and installation steps are unchanged.

**Navi 23 follow-up user report:** [bliss95 reports a flicker-free RX 6600 XT
desktop on ASUS B360 / Core i5-8400 / `26B131`](../docs/DECEMBER-27-NAVI23-B360-USER-REPORT.md),
with Scoped RenderBox, his external `amd_onequeue` / guarded MPSGraph variant,
transparent Liquid Glass and stable sleep/wake. He supplied 11 Metal / 7
RenderBox file hashes and activation/dependency output. The full compiler
hash and eight common Metal stock/resource hashes match. This is a
**contributor report**, not an identical installation of the generic Full-Sync
reference. HDR and extended stability remain open. Thank you for the detailed
follow-up. The separate Ryzen/RX 6600 issue now has the desktop-boot report
above; review of its Zen+ workaround and post-installation remains open.

**December 24 full synchronization update:** after the GPU/RenderBox base
described here, use the [current full-sync build and native snapshot guide](../docs/CHRISTMAS-METAL-SYNC.md)
for the complete WindowServer queue, SDR/HDR ring, commit-time Managed sync
and completed-wait candidate. All 13 outputs were independently rebuilt.
Radeon VII has the verified installed-output result. Dogansan reports
[flicker-free SDR on Z790/RX 6800 XT](../docs/DECEMBER-24-RX6800XT-SDR.md), with supplied 12/12 hashes
matching the reference; HDR cursor artifacts remain open. Galisrule reports
[flicker-free SDR on Z370/RX 6900 XT](../docs/RX6900XT-FULL-SYNC-RESULT.md), with Metal/OpenCL passed,
HDR untested and desktop sluggishness still open. His native/signature and
12/12 output checks are supplied tester output; the manifest/helper hashes
match, while a complete new installed Metal hash list remains pending.
The other ten outputs await their own full-sync hardware tests.

**New offline ring-sync trial:** the `1002:73ff` role and a separate
three-file Metal-bundle carrier were twice built with matching hashes and
strict signatures. See the [build and snapshot guide](../docs/RINGSYNC-FAMILY-BUILD.md)
and [evidence](../evidence/family-ringsync-offline-26b131.json). The new
bliss95 report describes an `amd_onequeue` / MPSGraph combination; it does
not establish a hardware match to this exact historical carrier.

**Status: offline donor, five-bundle source and HAO extensions role reproduced;
flicker-free RX 6600 XT/B360 desktop user-reported with Scoped RenderBox and
a documented local sync/MPSGraph layout; the exact generic output is not hardware-matched.** This
first candidate is for an *effective* PCI ID `1002:73ff`, commonly found on
RX 6600/6600 XT cards. It does not cover `73ef`, other Navi 23 IDs or every
retail card sold under those names. Record the card's original ID, revision
and any OpenCore device-property spoof before testing. No Z790 EFI, Apple
binary or installable graphics driver is distributed here.

The locally inspected Tahoe `25G342` KDK has x86_64 executables and a
`73ff` personality in `AMDRadeonX6000.kext`,
`AMDRadeonX6000Framebuffer.kext` and `AMDRadeonX6000HWServices.kext`.
The [read-only report](../evidence/amd-navi23-polaris-kdk-25g342.json)
includes dependency and executable hashes. This proves donor membership,
not an attached display or GPU acceleration.
The separate [PCI-binding audit](../docs/AMD-KERNEL-PCI-BINDING.md) also
checks the exact Navi 23 accelerator, framebuffer and hardware-service
personalities for `73ff`; no new plist match edit is needed for that ID.

## Repeat the donor and userspace checks

Run the preflight against your own matching KDK before building. It reads
the KDK and prints a JSON report; it changes no installed files:

```sh
python3 tools/amd_family_preflight.py \
  --kdk /path/to/KDK_26.7.3_25G342.kdk \
  --family navi23 --device-id 73ff > navi23-kdk-report.json
```

Navi 23 is in Apple's X6000 family. The offline five-bundle builder can
produce a **Navi 23 userspace candidate** from owner-supplied `25G342`
extensions and the matching x86_64h dyld cache. Its `--gpu navi23-73ff`
switch records the correct target in the manifest; the default Navi 21 path
remains unchanged. The same pinned extractor and local signing checks apply.
Use the [Z790 Navi 21 donor instructions](NAVI21.md#offline-five-bundle-userspace-candidate)
to locate each input, but do not copy the Z790 EFI or image to another board.

```sh
python3.12 tools/navi21_overlay.py --gpu navi23-73ff \
  --donor-extensions /path/to/25G342/System/Library/Extensions \
  --cache /path/to/25G342/os-cache \
  --extractor /path/to/pinned/hao-patcher/tools/cache-dylib/cache_dylib.py \
  --python /path/to/python3.12 \
  --out /path/to/new/navi23-userspace-candidate
```

The builder creates local Apple-derived output and a file-hash manifest. A
local run against the pinned `25G342` donor completed; its
[offline manifest](../evidence/navi23-73ff-userspace-offline-25g342.json)
records the extracted images, subtype corrections, signatures and AMD
dependencies without distributing Apple binaries. A
successful offline build does **not** link the Navi 23 kernel collection,
prove that Golden Gate loads the accelerator, or qualify Metal, OpenGL or
VideoToolbox. Any HAO image and EFI must be built and checked for the target
machine. The separate [Z790 build](../ports/z790-navi21/BUILD.md) is a
reference for workflow, not a universal installer.

Before a **first physical setup boot**, follow the
[first-setup preflight](../docs/FRESH-BUILD-AND-SNAPSHOT-ROUTES.md#first-physical-setup-boot):
check `prev-lang:kbd` in the EFI actually used, and temporarily isolate
additional Windows/Linux drives and FAT16/FAT32/exFAT **data** volumes. Keep
the target's FAT EFI connected. The X299 and Z790 first-boot observations
motivate this check; neither proves it will bring a Navi 23 display online.

## `73ff` offline HAO extensions role

The [eight-role procedure](../docs/OFFLINE-EXTENSIONS-ROLES.md) builds a local
`navi23-73ff` role from the pinned HAO `b3367205` stock `25G342` extensions
role, this page's five-bundle X6000 source output, matching x86_64h cache and
`KDK_26.7.3_25G342.kdk`:

```sh
PY=/usr/local/lib/hao/python/bin/python3.12
"$PY" tools/build_offline_extensions_role.py --family navi23-73ff \
  --stock-role /path/to/25G342-assembly-inputs/extensions \
  --input /path/to/new/navi23-userspace-candidate \
  --hao /path/to/hao-patcher-at-b3367205 \
  --kdk /path/to/KDK_26.7.3_25G342.kdk \
  --out /path/to/new-local-roles/run-a/navi23-73ff
"$PY" tools/verify_offline_extensions_roles.py \
  --hao /path/to/hao-patcher-at-b3367205 \
  --run-a /path/to/new-local-roles/run-a \
  --run-b /path/to/new-local-roles/run-b --family navi23-73ff
```

Build `run-b/navi23-73ff` from a second independently generated X6000 input.
The role path is `run-a/navi23-73ff`, its input and component manifest is
`run-a/navi23-73ff/manifest.json`, and the lock is
`run-a/navi23-73ff/build.json`. Expected HAO hash excluding `build.json`:
`a817e859bf3c543848adc1e581e3be2a26bcbedfc4c25f0da3ffc9f26327aeea`.
The two local X299 roles matched per file, mode and symlink in the
[hash-only report](../evidence/offline-extensions-roles-26b131.json). The
role contains five X6000 userspace bundles and three KDK-derived kernel
kexts with their stock `73ff` personalities; it covers **only effective
`1002:73ff`**. The scoped RenderBox candidate is a separate overlay. This
offline build did not itself produce a BootKC, EFI or image; the later
bliss95 hardware report is recorded separately above.

## RenderBox source candidate

The current `status` source uses the [corrected scoped host policy](../docs/SCOPED-RENDERBOX-TRIAL.md)
and a separate `73ff` GPU guard. Its exact three-file post-install output
remains an offline reference. bliss95 reports scoped `rbfix.dylib` activation
and working icons on Navi 23, with seven framework hashes supplied in the
flicker-free follow-up; exact output/source matching is not established.

The separate `navi23-73ff` staging variant reuses the X299 destination-copy
*source* with a fail-closed PCI guard. It follows the Metal device's
`registryID` to an `IOPCIDevice`, then activates only for AMD vendor `1002`
and effective device `73ff`. The existing RX 6800 XT and shared Navi 21
staging results are unchanged. The generated source and hashes are written
to a new work directory; no system volume is changed:

```sh
python3 tools/stage_amd_family_renderbox.py \
  --x299 /path/to/HAO-X299 \
  --variant navi23-73ff --profile iconservices \
  --output /path/to/new/navi23-iconservices-source
```

The [source staging record](../evidence/navi23-73ff-renderbox-source.json)
records the exact X299 inputs and resulting source hashes. The generated
source compiled locally for x86_64; its drawing behavior remains untested.

On an accelerated, recoverable `26B131` installation, first run the
[read-only framebuffer probe](../tools/navi21_renderbox_probe.m) with the
card's **exact Metal device name**. Its file name is historical; the probe
itself accepts any Metal device name. Record `framebufferRead`, explicit-copy
and native readback. Only then consider building the local RenderBox overlay
from matching Golden Gate cache and resources. The
[two-stage IconServices/status method](NAVI21-SHARED-RENDERBOX.md#stage-a-local-candidate)
is a test template, not proof it will draw correctly on Navi 23. Keep
`WindowServer` and System Settings outside the first trial, use a separate
APFS test snapshot, and retain a bootable fallback. Do not copy the RX 6800 XT
RenderBox binary or hashes.

**Current test depth:** the B360 report supplies a visible desktop and reports
GPU attach, Metal shader compilation, RenderBox/icons, OpenGL/OpenCL, video
encode/decode and sleep/wake. Exact installed inventories/source versions,
render/compute and MPSGraph readback records, HDR, connector/hotplug detail
and sustained stability remain unqualified. The separate Ryzen report now
records desktop boots after an unreviewed CPU workaround; its post-installation
and exact reference-package hardware matching remain open. Other boards
retain their own checks. These reports do not change the installation sequence.
