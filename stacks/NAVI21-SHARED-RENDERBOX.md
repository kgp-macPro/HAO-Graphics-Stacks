# Shared Navi 21 RenderBox source candidate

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

**Status: retained shared/status source profile physically reported on RX 6900 XT;
current four-file rebuild and other IDs not physically qualified.** This is an additional
`26B131` RenderBox path for RX 6800, RX 6800 XT, RX 6900 XT and RX 6950 XT.
The current `status` source stages the [corrected scoped host policy and
three-file post-install route](../docs/SCOPED-RENDERBOX-TRIAL.md). The
separate exact-name `rx6800xt` profile has a [physical Z790 boot report](../evidence/navi21-z790-scoped-renderbox-physical-20261221.json),
and galisrule now [reports the retained shared/status source profile on his
RX 6900 XT](../docs/RX6900XT-FULL-SYNC-RESULT.md). He supplied its installed
hashes; a newer four-file rebuild differed in three generated files and was not
applied. No exact new-binary install result or physical `73af`/`73a5` result
is claimed.
It does not replace the [physically reported RX 6800 XT route](../ports/z790-navi21/RENDERBOX-TRIAL.md)
or provide an EFI or installable Apple binary. The separate
[Navi 21 driver route](NAVI21.md) already includes the `73bf` donor binding
used for that physical RX 6800 XT result. Keep the
original `rx6800xt` staging variant for reproducing dogansan's result.

The shared helper reads the Metal device's `registryID`, follows its IORegistry
ancestors to an `IOPCIDevice`, and activates only for AMD vendor `1002` with
effective PCI device ID `73bf`, `73af` or `73a5`. If the lookup fails, it
stays inactive. This one guard is shared by the IconServices, status-host and
shader-specialization sources. The identity check is not a GPU capability
test. Device-property spoofing may change the *effective* ID, so testers must
also report the card's original PCI ID and any spoof separately.

The [shared Navi 21 OpenCL and MPSGraph work](../docs/NAVI21-COMPUTE-TRIAL.md)
is a **separate post-boot source candidate** derived from
dogansan's RX 6800 XT PR.
It uses the same three-ID PCI allowlist for a newly built MPSGraph helper,
and checks all 24 OpenCL output hashes against his reference manifest.
Neither component is included in the first image or in this
RenderBox overlay. The complete shared MPSGraph bundle is now
[physically reported on dogansan's RX 6800 XT](../evidence/navi21-shared-mpsgraph-physical-20261220.json):
all 11 output hashes match the independent local build, Metal readback passed,
and Geekbench 7 Metal completed all 11 workloads. This does not qualify
RX 6800 or RX 6950 XT. The later [RX 6900 XT full-sync report](../docs/RX6900XT-FULL-SYNC-RESULT.md)
is separate: SDR flicker-free with passing Metal/OpenCL, HDR untested and
reported sluggishness open.
Dogansan's original helper has the narrower RX 6800 XT Metal-name guard.

The [inspected `25G342` donor](../evidence/navi21-pci-personalities-25g342.json)
includes `73bf` in the accelerator, framebuffer and hardware-service kext
personalities, `73af` in the framebuffer only, and no `73a5` entry in those
three kexts. The [optional offline PCI-binding trial](../docs/AMD-KERNEL-PCI-BINDING.md)
now supplies the missing personality edits for `73af` and `73a5` after HAO
copies the KDK and before it builds the BootKC. The RenderBox helper itself
does not add those matches. An edited personality is only a candidate, and
the full kernel/EFI route still needs a rebuilt, checked BootKC;
its success cannot be inferred from the `73bf` result. Establish a visible,
accelerated Golden Gate desktop
before considering a RenderBox test. The Z790 EFI is specific to dogansan's
board; adapt the [Z790 build record](../ports/z790-navi21/BUILD.md) to your
own machine rather than copying that EFI.

## Stage a local candidate

Use a pinned HAO Patcher checkout at
`b3367205d7244fb4289a186cb487fea3f3a40235`, the current public X299
RenderBox source, and matching local `26B131` RenderBox resources and OS
cryptex dyld cache. The staging command first checks the X299 source hashes.
It creates source only; `--build` additionally creates a four-file overlay
from the owner's Apple inputs, which must stay local.

```sh
gfx="$HOME/z790-hao-work/HAO-Graphics-Stacks"  # adjust to your checkout
x299="$HOME/z790-hao-work/HAO-X299"           # adjust to your checkout
hao="$HOME/z790-hao-work/hao-patcher"         # adjust to your checkout
candidate="$HOME/navi21-shared-iconservices-1" # must not exist yet
cache=/System/Volumes/Preboot/Cryptexes/OS/System/Library/dyld
resources=/System/Library/PrivateFrameworks/RenderBox.framework/Versions/A/Resources

python3 -B "$gfx/tools/stage_navi21_renderbox.py" \
  --x299 "$x299" --output "$candidate" \
  --variant shared-navi21 --profile iconservices
```

Review `source-record.json` and the generated `Navi21DeviceGuard.m` before
building or applying anything. When the exact `26B131` cache, resources and
HAO tools are available on the booted Golden Gate test system, build in a
**new** work directory:

```sh
candidate="$HOME/navi21-shared-iconservices-build-1" # must not exist yet
python3.14 -I -B "$gfx/tools/stage_navi21_renderbox.py" \
  --x299 "$x299" --output "$candidate" \
  --variant shared-navi21 --profile iconservices --build \
  --hao "$hao" --cache "$cache" --resources "$resources"
```

This does not change a system volume.
Follow the [separate dry-run, snapshot and per-user cache-recovery sequence](../ports/z790-navi21/RENDERBOX-TRIAL.md)
for `iconservices`; only after its physical result is understood should the
same source be staged with `--profile status` into another new work directory.
Preserve the previous bootable snapshot at both stages. Do not copy the
reported RX 6800 XT output hashes onto a different card.

Before a physical trial, run the [read-only framebuffer probe](../tools/navi21_renderbox_probe.m)
and record `framebufferRead`, explicit-copy and native readback, plus the
Metal device name. Record the board, original and effective PCI IDs and
revision, GPU path, HAO build, display connector, snapshot IDs, resulting
file hashes, live helper mapping, icon/status/widget results and any failure.
Compilation of this candidate does not qualify its drawing behavior.

## Other RX 6000 cards

RX 6600/6650, RX 6700/6750 and other RX 6000 models are not covered by this
Navi 21 PCI guard. The separate [Navi 23 `73ff` offline candidate](NAVI23.md)
checks one X6000 donor path and stages a guarded RenderBox source; it has no
physical HAO result. Other IDs still need driver-family, kernel-binding and
RenderBox capability work. The [Apple donor inventory](APPLE-DONOR.md) is a
starting point, not an HAO graphics stack for those cards.
