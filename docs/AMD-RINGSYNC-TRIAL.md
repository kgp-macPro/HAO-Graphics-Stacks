# Scoped Metal ring-sync trial for RX 6800 XT, RX 6900 XT and Radeon VII

**December 24 full synchronization update:** after the GPU/RenderBox base
described here, use the [current full-sync build and native snapshot guide](CHRISTMAS-METAL-SYNC.md)
for the complete WindowServer queue, SDR/HDR ring, commit-time Managed sync
and completed-wait candidate. All 13 outputs were independently rebuilt.
Radeon VII has the verified installed-output result. Dogansan reports
[flicker-free SDR on Z790/RX 6800 XT](DECEMBER-24-RX6800XT-SDR.md), with supplied 12/12 hashes
matching the reference; HDR cursor artifacts remain open. Galisrule reports
[flicker-free SDR on Z370/RX 6900 XT](RX6900XT-FULL-SYNC-RESULT.md), with Metal/OpenCL passed,
HDR untested and desktop sluggishness still open. His native/signature and
12/12 output checks are supplied tester output; the manifest/helper hashes
match, while a complete new installed Metal hash list remains pending.
The other ten outputs await their own full-sync hardware tests.
The older ring-only builds below are retained as offline input/history; do not install an intermediate when following the current full-sync route.

**Status:** the Radeon VII candidate has a physical X299 result with a strong,
incomplete flicker improvement. Dogansan reports a clean physical boot of the
RX 6800 XT ring-sync snapshot, active HDR and Geekbench 7 Metal `132,877`;
display flicker still occurs. Whether flicker improved is not yet known. See
the separate [Radeon VII postboot record](../evidence/radeonvii-ringsync-physical-20261223.json)
and [RX 6800 XT report](../evidence/navi21-z790-ringsync-physical-26b131.json).
The [RX 6900 XT variant](../evidence/navi21-rx6900xt-ringsync-offline-26b131.json)
was built and checked offline. Galisrule subsequently [reported its physical
boot and compute result](../evidence/navi21-rx6900xt-ringsync-physical-26b131.json):
Metal and OpenCL tests passed, while flicker was not better by his impression
and may be slightly worse. Hook registration and a controlled visual A/B
remain open. His installed RenderBox profile and file hashes have not been
reported, so the trial does not establish that the corrected scoped RenderBox
preceded ring-sync on his machine. Both
Navi 21 targets use Golden Gate `26B131`, reported `1002:73bf`, with
the exact [physically tested 11-file shared Navi 21 MPSGraph bundle](NAVI21-COMPUTE-TRIAL.md).
The Radeon VII target is the owner's Golden Gate `26B131` X299,
`1002:66af`, with the exact installed X5000 MPSGraph bundle recorded in
[HAO-X299 evidence](https://github.com/kgp-macPro/HAO-X299/blob/main/evidence/radeon-mpsgraph-26B131.json).
Other Navi 21 IDs, Navi 23, Vega 10, Polaris and Intel GPUs are outside these
three builds. Their existing GPU and RenderBox source candidates are separate;
this physical result must not be assigned to them.

The trigger for this experiment is the dual `CoreDisplay Scanout` and
`CoreDisplay Assembly` frame tracking in the [Liberator Community Kit
published in issue 88](https://github.com/nullmoth/liberator/issues/88#issuecomment-7957288840).
That report concerns a physical RX 6600 XT running Liberator on `26C62`.
Its sanitized source compiled, but the rebuilt libraries and sanitized EFI
were **not** boot-tested by its author; no HAO or RX 6800 XT result was
reported. These HAO adapters change only the WindowServer Metal path. The
RX 6800 XT and RX 6900 XT variants use the same GFX10 render and command queue hooks. The Radeon
VII adapter uses GFX9 render and commit hooks **without** enabling the X299
one-queue hook, which was disabled in the existing X299 integration.
None of these adapters changes RenderBox, its scoped helper, shader resources,
EFI or BootKC.
The read-only X299 baseline still has the scoped helper hash
`5cc11bf5…` from the [December 20 stability fix](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/DECEMBER-20-SCOPED-RENDERBOX.md);
the full three-file baseline hashes are in the evidence below.

The upstream Kit is licensed under **PolyForm Noncommercial 1.0.0**. Its
source, embedded metallib and derived local helper must retain that
license. This MIT repository contains the two staging scripts and hash-only
evidence, not Kit source, derived source, the helper, or Apple binaries.
Obtain the Kit from the [direct GitHub attachment](https://github.com/user-attachments/files/36721146/Golden-Gate-27.3-Community-Kit-26C62.zip)
in the linked comment and inspect its license before use. The attachment
rechecked on December 23 was **97,370 bytes**, with ZIP SHA-256
`9435046bc7a58896e4d36b0714c7e827361301282b56ff7cba39aec9b3f96e0f`.
A different archive hash or size does **not** by itself prove that the source
changed, but it does not prove a harmless repack either. Re-download the
direct attachment or compare the extracted contents before building. Our
reference `SHA256SUMS` file has SHA-256
`1f32494abbe1a0b3820d0b84c65e643db4daeb32b3c33979e6aff6194a7c43f2`;
`Reference.json` has SHA-256
`085f427750dea53a42a3caf852cffb04a47d496a1429b2a184bfa420b5b7e3cd`.
Checking a ZIP against **its own** `SHA256SUMS` establishes internal
consistency, not equality to our reference. The stager independently pins
the five source, header and license file hashes in
[`SOURCE_HASHES`](../tools/stage_rx6800xt_ringsync_trial.py) and rejects
different inputs. The later exact output and manifest checks remain required.

## What the helper changes

The helper is loaded as a weak dependency of the **userspace** Radeon Metal
bundle and activates only in `WindowServer`. The X299 variant hooks
`GFX9_MtlCmdBuffer` when a render encoder opens and when a command buffer
commits. The RX 6800 XT and RX 6900 XT variants hook `GFX10_MtlCmdBuffer`
and its queue creation path. None edits the kernel driver, EFI, BootKC or the
scoped RenderBox framework.

At render-pass creation, the source inspects the first 2D color texture's
IOSurface name. It keeps two independent previous-frame slots, one for
`CoreDisplay Scanout` and one for `CoreDisplay Assembly`; the latter can be
used for HDR composition. A clear or discard pass updates the frame tracked
for that ring. On a partial redraw (`MTLLoadActionLoad`), it may render-copy
the previous committed surface into the new surface before the original
encoder starts. It requires matching dimensions and pixel format, readable
source usage and compatible protection options. An overlay-like transparent
clear is skipped. At commit it records the latest surface for the next
partial frame. This explains the *intended* synchronization; an installed
hook log proves registration, while a visual A/B test and GPU readback are
needed to establish the actual effect on a given card.

The stagers copy the exact signed input bundle, add only the weak load
command, compile the locally licensed helper, then sign the helper, driver
and complete bundle in that order. The three-file HAO overlay consists of
the helper, modified driver and new `CodeResources`. Every other bundle
file, including the MPSGraph helper in each required input bundle, must keep
its input hash. The full output is verified before a snapshot trial.

## Build on an Intel Mac

Use the Golden Gate `26B131` Mac with Xcode 26.5's x86_64 clang and SDK,
HAO Patcher containing the checked load-command editor, and an extracted
Kit. The local X299 build used Xcode's 26.5 SDK; its separate Command Line
Tools 27.2 SDK could not link because its `.tbd` files contained an
architecture that the installed clang did not recognize. Set `kit`, `hao`,
`clang` and `sdk` to the corresponding **local** paths. Apple files and
derived Kit files must go into a new local build directory, not Git.

For the RX 6800 XT or RX 6900 XT, the **currently installed** MTL bundle must
match all 11 hashes of the shared MPSGraph physical reference. The stager
checks every file and the strict bundle signature; it will refuse an older
`navi21-2` driver, a different signature, or any extra or missing file.

```sh
gfx="$HOME/HAO-Graphics-Stacks"
hao="$HOME/hao-patcher"
kit="$HOME/Golden-Gate-27.3-Community-Kit-26C62"
clang="/Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin/clang"
sdk="/Applications/Xcode.app/Contents/Developer/Platforms/MacOSX.platform/Developer/SDKs/MacOSX.sdk"
py="/usr/local/lib/hao/python/bin/python3.12"
bundle=/System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle
out="$HOME/rx6800xt-ringsync-trial-1" # must not exist

sw_vers -buildVersion
test "$(plutil -extract Version raw -o - "$sdk/SDKSettings.plist")" = 26.5
"$py" -I -B "$gfx/tools/stage_rx6800xt_ringsync_trial.py" \
  --kit "$kit" --bundle "$bundle" --hao "$hao" \
  --clang "$clang" --sdk "$sdk" --out "$out"
"$py" -I -B "$gfx/tools/check_ringsync_bundle.py" \
  --record "$out/source-record.json" --bundle "$bundle" --which input
cat "$out/overlay/manifest.json"
```

For galisrule's RX 6900 XT, **use this block, not the RX 6800 XT block**.
The OpenCL overlay lives outside this bundle and remains installed. The
builder does not infer a GPU model from the PCI ID: both cards report
`1002:73bf`, and the active hook selects `WindowServer`'s GFX10 classes.
This source route later produced a physically booted RX 6900 XT trial, **not
a confirmed flicker fix**. The output directory must be new:

```sh
gfx="$HOME/HAO-Graphics-Stacks"
hao="$HOME/hao-patcher"
kit="$HOME/Golden-Gate-27.3-Community-Kit-26C62"
clang="/Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin/clang"
sdk="/Applications/Xcode.app/Contents/Developer/Platforms/MacOSX.platform/Developer/SDKs/MacOSX.sdk"
py="/usr/local/lib/hao/python/bin/python3.12"
bundle=/System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle
out="$HOME/rx6900xt-ringsync-trial-1" # must not exist
test "$(sw_vers -buildVersion)" = 26B131
test "$(plutil -extract Version raw -o - "$sdk/SDKSettings.plist")" = 26.5
"$py" -I -B "$gfx/tools/stage_rx6800xt_ringsync_trial.py" \
  --model rx6900xt --kit "$kit" --bundle "$bundle" --hao "$hao" \
  --clang "$clang" --sdk "$sdk" --out "$out"
"$py" -I -B "$gfx/tools/check_ringsync_bundle.py" \
  --record "$out/source-record.json" --bundle "$bundle" --which input
"$py" -I -B "$gfx/tools/check_ringsync_bundle.py" \
  --record "$out/source-record.json" \
  --bundle "$out/complete-bundle/System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle" \
  --which output
shasum -a 256 "$out/overlay/manifest.json"
```

The input checker must print `11/11`, and the output checker must print
`12/12` with a strict bundle signature. The newly built manifest must have
exactly three paths: `AMDRadeonX6000MTLDriver`, `libHAORingSync.dylib` and
`_CodeSignature/CodeResources`. Its pack must be
`rx6900xt-ringsync-26b131-trial`; on the X299 offline reference its SHA-256
is `69cdc3e48b8f34e8b249e5611e49d9bb71072d2abca65e49598653717486f4a2`.
If the local SDK or signing output differs, inspect the source record and
file hashes before any snapshot test.

The Radeon VII path requires the **exact** X299 bundle recorded above and
the current public HAO-X299 checkout next to this Graphics Stacks checkout.
The source build pins the full 11-file bundle by combining the stock Vega
role hashes with the three physically observed MPSGraph hashes.

```sh
x299="$HOME/HAO-X299" # current public checkout
bundle=/System/Library/Extensions/AMDRadeonX5000MTLDriver.bundle
out="$HOME/radeonvii-ringsync-trial-1" # must not exist
"$py" -I -B "$gfx/tools/stage_radeonvii_ringsync_trial.py" \
  --kit "$kit" --bundle "$bundle" --hao "$hao" --x299 "$x299" \
  --clang "$clang" --sdk "$sdk" --out "$out"
"$py" -I -B "$gfx/tools/check_ringsync_bundle.py" \
  --record "$out/source-record.json" --bundle "$bundle" --which input
cat "$out/overlay/manifest.json"
```

All three outputs contain a complete locally signed bundle for verification and
an **installer-phase, three-file** HAO overlay: the MTL driver, its new
`libHAORingSync.dylib`, and bundle `CodeResources`. The pre-existing
`libHAOMPSGraphHeap.dylib` stays byte-identical and remains a weak
dependency. **The MPSGraph overlay must not be re-applied separately** when
the exact 11-file input check passes; doing so afterward would overwrite
the ring-sync driver and its signature.

## Offline result and hash locks

Each target was built twice in separate directories on an Intel X299.
Complete output-file hash maps and manifests matched within each pair.
The HAO tool wrote exactly three files into a disposable local System tree
in `--installer --root` mode; strict bundle-signature verification passed
afterward. A **read-only** `--installer --live --dry-run` on the owner's
physical X299 also reported exactly the three intended Radeon VII paths;
it warned that a real apply would require root. The owner subsequently
applied that exact overlay and booted its new snapshot.
The complete [hash-only evidence](../evidence/amd-ringsync-offline-20261223.json)
records both inputs and results. The output hashes below are a useful check
of the toolchain and exact inputs; a different compiler or signature may
give different output bytes and must be investigated before a physical test.

| Target | Overlay manifest SHA-256 | New helper SHA-256 | New driver SHA-256 |
| --- | --- | --- | --- |
| RX 6800 XT | `72e9e9bbedbdbecc16080951244e861ccc359ab18078573bedd5e33bf0af3019` | `418ed36a3bc4d6e41064d048d0d6256dc103842efbaa334eac341c78f8e702cf` | `16b559cbd9e35ef1df44895828987ace842c691d7e9f9fc19ff0a39ea0529fdd` |
| RX 6900 XT (subsequently booted) | `69cdc3e48b8f34e8b249e5611e49d9bb71072d2abca65e49598653717486f4a2` | `418ed36a3bc4d6e41064d048d0d6256dc103842efbaa334eac341c78f8e702cf` | `16b559cbd9e35ef1df44895828987ace842c691d7e9f9fc19ff0a39ea0529fdd` |
| Radeon VII | `51048d1e5965174f33fd51905ebe5b29b183844f1c59cab427dda73cc240f54f` | `cf8a7749d65289b0ad186bcb1d39000d80c7904f8d759e67d3af2b1d1e4c3b0e` | `34374c2b031e48c3a27c6084678df10dfabb48d3b90c7fe4d82fccd087e9ab29` |

## Snapshot trial on a dedicated test installation

The current procedure uses the repository's [native snapshot helper](SNAPSHOT-ROLLBACK.md)
with `--check`, `--deploy` and `--rollback`. It uses HAO's filesystem journal
on the mounted System volume and selects a fixed stable UUID with native
`bless`; it does not use HAO's live snapshot backend. The overlay still
declares the installer phase for filesystem staging of the userspace bundle.
The earlier HAO-live procedure remains part of the historical test record.
The owner's production
X299 booted the Radeon VII variant as recorded below; dogansan now reports
booting the RX 6800 XT variant on Z790. His forum report does not include the
HAO apply log or installed 12/12 hash check. The RX 6900 XT variant also has
the [reported physical snapshot](../evidence/navi21-rx6900xt-ringsync-physical-26b131.json):
three writes, a booted XID and installed 12/12 strict signature check.
This procedure does not link a BootKC. Neither the builders nor the helper
edit SIP, AMFI or OpenCore security settings. The helper refuses kernel
`.kext` writes and checks the existing HAO filesystem prerequisites.

Keep the current bootable snapshot as fallback. Verify the base input with
the read-only checker above and record the current snapshot and any installed
scoped RenderBox file hashes. Then run the native check on the **target** Mac:

For galisrule's RX 6900 XT, the pre-trial baseline is the combined
MPSGraph-plus-OpenCL snapshot XID `203970`; the prior Metal-only XID
`201357` and earlier XID `124043` were reported as retained. Before this
third snapshot, use the tester's now documented Geekbench 7.1.0 Metal
rerun on XID `203970` as the baseline: all 11 workloads completed with
score `136,904`, versus `138,665` on the earlier Metal-only snapshot.
Record same-trigger flicker behavior with Reduce Transparency off before
ring-sync. The exact 11-file MPSGraph input checker must pass;
the 24-file OpenCL installation is separate and must remain untouched. His
previous HAO apply warned that it could not create an additional named
pre-write snapshot, so verify the listed bootable fallbacks and backup rather
than assuming that extra snapshot exists.

```sh
diskutil apfs listSnapshots /
snapshot="$gfx/tools/snapshots/snapshot.py"
state="${out}-snapshot"
fallback_uuid="REPLACE_WITH_YOUR_VERIFIED_COMPUTE_AND_SCOPED_RENDERBOX_SNAPSHOT_UUID"
fallback_xid=REPLACE_WITH_YOUR_STABLE_XID
sudo "$py" -I -B "$snapshot" --check --hao "$hao" \
  --overlay "$out/overlay" --state "$state" \
  --fallback-uuid "$fallback_uuid" --fallback-xid "$fallback_xid"
```

If the baseline was a previous native deployment, add its
`--inherit-state /path/to/previous-state` to that first check so the combined
MPSGraph/OpenCL baseline is retained. The candidate must already contain the
matching scoped RenderBox; do not assume its presence from a Metal benchmark.
The new overlay must report exactly three writes under the intended `X5000` or `X6000`
MTL bundle and no OpenCL, RenderBox or kernel path. For the RX 6900 XT,
the three paths are `libHAORingSync.dylib`, `AMDRadeonX6000MTLDriver` and
`CodeResources`, with no change to `libHAOMPSGraphHeap.dylib`. If it reports
a different plan, stop. On a dedicated test installation with a known rollback route, create
the new System snapshot and **reboot before testing**:

```sh
sudo "$py" -I -B "$snapshot" --deploy --state "$state"
```

Record `deployed.json`, the new snapshot UUID, name and XID. After boot, check
the active snapshot and exact installed output. The currently running
WindowServer must have restarted in the new boot to load the driver; an
in-place test before reboot has no value. On RX 6900 XT, also recheck the
OpenCL 24/24 installed hashes against its existing manifest before running
either benchmark.

```sh
diskutil apfs listSnapshots /
"$py" -I -B "$snapshot" --verify --state "$state"
"$py" -I -B "$gfx/tools/check_ringsync_bundle.py" \
  --record "$out/source-record.json" --bundle "$bundle" --which output
```

To roll back, run `sudo "$py" -I -B "$snapshot" --rollback --state "$state"`.
It selects the recorded stable UUID, preserving the compute/scoped RenderBox
baseline and creating no replacement snapshot. Follow the
[native rollback guide](SNAPSHOT-ROLLBACK.md) for a compatible maintenance
boot if the candidate cannot start. Preserve the state and known-good snapshot.

## Physical qualification to request from each tester

1. Report the exact GPU, effective PCI ID, OS build, active snapshot XID,
   installed 12/12 file check, RenderBox file hashes and `codesign` result.
   Confirm runtime hook registration separately from installation with
   `log show --last 2h --style compact --predicate 'process == "WindowServer" AND eventMessage CONTAINS[c] "hao-ringsync"'`.
   Report either the `hooks installed` line or the `trial inactive` line;
   installed helper bytes alone do not prove that the hooks ran.
2. With **Reduce Transparency off**, capture the prior flicker and repeat
   the same actions after reboot. On RX 6800 XT, exercise Dock hover,
   Control Center, Terminal hover and Finder; on Radeon VII, repeatedly
   open Spotlight and AppleMonitorCenter. Provide a macOS screenshot and a
   phone photo or video when the artifact appears or is absent.
3. Check DisplayPort output, Finder/Dock, widgets, dynamic icons, first
   login clock, iWork and iCloud Settings against the prior RenderBox
   snapshot. A ring-sync result does not itself qualify RenderBox.
4. Repeat Metal render/compute readback, MPSGraph workloads, Geekbench 7
   Metal and the existing OpenCL probes; report the 11 workload outcomes
   on RX 6800 XT. Record crashes, GPU resets, WindowServer errors and
   responsiveness across several reboots and an extended uptime run.

## RX 6900 XT physical result reported by galisrule

Galisrule reports that the exact-input RX 6900 XT overlay booted in XID
`208362` after HAO patch `hao-20261223-181829`. The installed bundle passed
12/12 and strict signature checks. Metal, MPSGraph and OpenCL readback passed;
Geekbench 7.1.0 Metal completed all 11 workloads at `135,923` and OpenCL at
`120,762`. The preceding combined compute snapshot XID `203970` scored
`136,904` Metal and `121,447` OpenCL. One run at each stage does not establish
a performance trend. The OpenCL HAO dry run reported all 24 paths already
current after the ring-sync boot; a separate direct 24/24 hash comparison was
not reported. See the [complete contributor report and limits](../evidence/navi21-rx6900xt-ringsync-physical-26b131.json).

With Reduce Transparency off, the tester reports **no flicker improvement**
and possibly slightly worse flicker. His handheld clips were not a controlled
same-trigger, same-camera comparison. HDR status and the `hao-ringsync`
WindowServer hook installation log remain open. This is a **physical boot and
compute pass**, not a visual correction. XID `203970` remains his fallback.

## RX 6800 XT physical boot reported by dogansan

Dogansan [reports](../evidence/navi21-z790-ringsync-physical-26b131.json)
that the RX 6800 XT ring-sync trial booted cleanly on HAO Golden Gate
`26B131` in snapshot `com.apple.bless.C77BCD84-6A51-458C-9DBC-AE3F9FF912CD`.
He reports active HDR, a synchronized four-buffer `CoreDisplay Assembly` HDR
ring and a Geekbench 7 Metal score of **132,877**. Display flicker **still
occurs**. These are contributor-reported results for his specific Z790 card
and installation, not an independently inspected diagnostic trace or proof
that the driver achieves a particular percentage of native throughput.

The public report does not yet include a same-trigger before/after flicker
comparison, active XID, 12/12 installed output hashes, strict signature
verification, post-trial readback or longer-uptime result. Treat this as a
**successful physical boot and reported Metal benchmark**, with visual benefit
and complete installed-file verification still open. The separate shared
Navi 21 family overlay and other cards remain unbooted.

## Radeon VII physical result, December 23

The owner applied the exact three-file Radeon VII overlay with HAO patch
`hao-20261223-024120` and booted snapshot
`com.apple.bless.96E50264-9C64-44B3-8AF6-44DDA362E298` (XID `925717`).
The former stable scoped-RenderBox snapshot XID `856185` remains available.
The installed X5000 bundle matches the generated output **12/12**, and its
strict code signature verifies. The three RenderBox file hashes remain
unchanged. A WindowServer log reports installation of the GFX9 render and
commit hooks.

With transparency enabled, the owner reports that apps and Dock remain
stable and System Settings > Appearance no longer triggers flicker. Spotlight
still triggers visible flicker in Spotlight and, less often, AppleMonitorCenter
and Magic EFI Plus. Other menu bar windows may change transparency three or
four times after opening, then settle. All tested apps work. This is a
**substantial physical improvement**, not a complete flicker correction or a
long-uptime qualification of the new Metal snapshot.

### Reduce Transparency accessibility workaround on X299

On this booted **Radeon VII/X299** ring-sync snapshot XID `925717`, the owner
found a reproducible flicker-free setting for the tested UI: open **System
Settings → Accessibility → Display → Reduce Transparency** and turn it
**on**. In the German interface, use **Systemeinstellungen →
Bedienungshilfen → Anzeige → Transparenz reduzieren**. In three same-boot
on/off comparisons, visible flicker including Spotlight and Apps disappeared
when on and returned when off. The effect was immediate; it required no
reboot, HAO patch or System snapshot change. On this installation the Dock,
menu bar and affected window backgrounds became dark and opaque. Turn the
switch off to restore live transparency.

**Increase Contrast**, directly above that switch, attenuated the visible
Apps background changes but did not remove them. These are physical display
observations and a reversible user-setting workaround, not a Metal or
RenderBox fix. No same-setting test result is claimed here for the RX 6800
XT, RX 6900 XT, generic AMD/Intel candidates or all Golden Gate builds.

Only a physical result for the **exact installed output** can move another
candidate from offline to tested. Do not attribute this Radeon VII result to
RX 6800 XT, other AMD GPUs, Intel GPUs or every Glass surface.
