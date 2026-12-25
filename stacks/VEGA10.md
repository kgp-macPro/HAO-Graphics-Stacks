# Radeon RX Vega 56/64 (`1002:687f`) on HAO Golden Gate `26B131`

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

**New offline ring-sync trial:** the `1002:687f` role and a three-file
Metal-bundle carrier were independently rebuilt with matching hashes and
strict signatures. The [build and snapshot guide](../docs/RINGSYNC-FAMILY-BUILD.md)
and [evidence](../evidence/family-ringsync-offline-26b131.json) cover the
exact input check. No physical Vega 10 ring-sync result is claimed.

**Status: offline userspace and HAO extensions-role candidate.**
There is no complete board-specific HAO image or physical Golden Gate
result here. Radeon VII is Vega 20 and has a separate
physical [X299 result](RADEON-VII.md); that result does not qualify Vega 10.
Check the card's original and effective PCI IDs and revision before using
this page. Other Vega 10 IDs are outside this first candidate.

## Read-only donor check

The inspected `25G342` KDK matches `1002:687f` in
`AMDRadeonX5000.kext` (`AMDVega10GraphicsAccelerator`),
`AMD10000Controller.kext` and `AMDRadeonX5000HWServices.kext`. Their x86_64
executables, support kexts and the controller's AGDC dependency passed the
[kernel inventory](../evidence/amd-vega10-kdk-25g342.json). Repeat it with
your own matching Tahoe KDK:

```sh
python3 tools/amd_family_preflight.py \
  --kdk /path/to/KDK_26.7.3_25G342.kdk \
  --family vega10 --device-id 687f > vega10-kdk-report.json
```

The [PCI-binding audit](../docs/AMD-KERNEL-PCI-BINDING.md) confirms the
accelerator, controller and hardware-service personalities for `687f` without
an additional plist edit. A linked BootKC and physical output still need
separate tests.

The Tahoe cache map also names `AMDRadeonX5000MTLDriver`,
`AMDRadeonX5000Shared`, X5000 OpenGL and video components. A local `25G342`
five-bundle userspace overlay and HAO extensions role now pass exact-hash,
subtype, signature and AMD dependency checks. An ID match and offline package
still do not prove a bootable driver or accelerated display.

## Build the local HAO candidate

Follow the [shared offline build and role-binding procedure](../docs/AMD-LEGACY-HAO-ROLE.md)
with `vega10-687f`. The [offline evidence](../evidence/vega10-userspace-hao-role-offline-25g342.json)
records the built overlay and HAO role hashes. The role changes eight added
cache executables and seven existing signed files relative to the stock
Tahoe role. It can be selected in a separate board-specific HAO recipe;
its X5000/AMD10000 kernel binding, EFI and physical output remain to be
tested. No Apple binary is distributed here.

## Guarded RenderBox source

The current `status` source uses the [corrected scoped host policy](../docs/SCOPED-RENDERBOX-TRIAL.md)
with the Vega 10 PCI guard. The post-install route has not been physically
tested on Vega 10.

The `vega10-687f` variant stages the X299 destination-copy source with a
fail-closed Metal-device-to-PCI guard for the *effective* ID `1002:687f`:

```sh
python3 tools/stage_amd_family_renderbox.py \
  --x299 /path/to/HAO-X299 \
  --variant vega10-687f --profile iconservices \
  --output /path/to/new/vega10-iconservices-source
```

The [source record](../evidence/vega10-687f-renderbox-source.json) fixes the
X299 inputs and staged hashes. The generated source passed a local x86_64
syntax check. It has **no physical RenderBox result**. Do not copy the
Radeon VII RenderBox binary or profile onto a Vega 10 installation. First
reach a visible accelerated HAO desktop with a separate, recoverable EFI
and system snapshot, then run the
[framebuffer readback probe](../tools/navi21_renderbox_probe.m) with the
exact Metal device name. If the measured path needs destination copy, try
an IconServices-only source build on a separate snapshot before broadening
to status-item and Dock hosts.

**Next implementation gate:** build and audit a board-specific HAO image,
verify X5000/AMD10000 collection binding and physical display, then measure
shader/readback and qualify any RenderBox change on that card.
