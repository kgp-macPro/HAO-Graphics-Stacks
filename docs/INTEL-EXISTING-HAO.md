# HD 630 / HD 5500: continue from an existing HAO installation

**Do not reinstall macOS merely to test these candidates.** Begin with the
existing HAO system and identify the installed graphics baseline. These
instructions concern Golden Gate **27.2.1 / 26B131**. A different build needs
its own review; do not apply the 26B131 overlays to it by analogy.
The read-only collection in section 1 can still record another installed
build; it neither rejects that system nor applies a 26B131 payload to it.

| Existing target | Family and source guide | Important distinction |
| --- | --- | --- |
| Kaby Lake HD 630 | `kaby`, [Kaby/Coffee/Comet](intel/KABY-COFFEE-COMET.md) | Confirm the actual PCI ID, KBL accelerator and KBL framebuffer. The ZBook's Coffee/Comet framebuffer choice is not a prescription for this machine. |
| Broadwell HD 5500 | `broadwell`, [Broadwell](intel/BROADWELL.md) | A visible software-rendered desktop is not an accelerated Broadwell baseline. Requires the matching BDW accelerator, framebuffer and userspace. |

This is a continuation of the existing installation route, not a universal
in-place kernel-driver installer. The native snapshot tool used below is
for the final **userspace RenderBox/Full-Sync overlay**; it deliberately
cannot install GPU kexts or rebuild a kernel collection. Existing HAO and
recovery prerequisites remain unchanged. Preserve the working EFI, Runtime,
device properties and a recoverable test copy of the installation.

## Other Intel families and separate Xe ports

The same distinction between a working GPU base and a userspace update
applies to the other Intel guides. Use their own source/driver selection:

| Target | Continue with | Keep this boundary |
| --- | --- | --- |
| Ivy Bridge HD 4000 | [Ivy Bridge guide](intel/IVY-BRIDGE.md), then the final `ivybridge` userspace output | Preserve the ordered OCLP/Metal 3802 layers, driver adapters and repaired shader libraries. A stock RenderBox shader is not a replacement for the repaired library. |
| Haswell HD/Iris | [Haswell guide](intel/HASWELL.md), then `haswell` | Use its HD5000/Azul driver and own iCBE re-export with the selected 3802 layers. Do not copy the Ivy-specific Live Text policy or Kaby compiler surgery. |
| Native Skylake HD/Iris | [Skylake guide](intel/SKYLAKE.md), then `skylake` | An existing Skylake-to-Kaby spoof is a different installed profile. Review physical/effective IDs and loaded drivers; do not silently change the working mapping or select by CPU name alone. |
| Ice Lake Iris Plus G4/G7 | [Ice Lake guide](intel/ICE-LAKE.md), then `ice` | Requires the ICL accelerator/ICLLP framebuffer and its own donor compiler chain. Excluded G1/GT1 IDs remain excluded. |
| Tiger Lake Iris Xe `8086:9a49` | [Dedicated GG1 guide](IRIS-XE-9A49-BUILD.md) and its installed-GPU checker | Its kernel role, Data GPUBundles and scoped output are a separate route; never substitute `kaby`. |
| Tiger Lake `9a40`/`9a59`, UHD 770 `4680`/`a780` | [Dedicated GG2 guide](XE-LP-FAMILY-BUILD.md) and its installed-GPU checker | Keep the exact family, physical/effective PCI identity, native collection and Data-role checks. An unrelated working HAO desktop is not admission for these drivers. |
| Core Ultra `8086:7d67` | [Dedicated Core Ultra guide](CORE-ULTRA-200S-7D67-BUILD.md) | Retains the exact 26B131 contract and its separate firmware/panel collection proofs. The published stopping point requires owner-specific image/EFI integration before a hardware boot; it is not a generic in-place installer. |

The collector in section 1 currently supports only `kaby` and `broadwell`.
It must not be used under another family label as if it verified these
other drivers. Their guides retain their own inventories and probes.
No source pin, PCI guard, version admission or reference package changes
follow from this documentation review. All hardware-test limits remain.

## 1. Collect the existing baseline once, without changing it

Run from the existing Golden Gate desktop as the normal logged-in user,
**without sudo**. Set `GFX` to the current source checkout and select the
family of this machine:

```sh
GFX="/absolute/path/to/HAO-Graphics-Stacks"
family=kaby                         # broadwell on the HD 5500 machine
/bin/bash "$GFX/tools/collect_existing_intel.sh" --family "$family"
```

The command prints the path of a new private Desktop ZIP. It records the
OS/CPU, PCI properties, display/Metal report, loaded-kext listing, current
volume/snapshots, installed GPU bundle file hashes/modes/links, complete
bundle and individual Mach-O signature results, compiler dependencies,
Mach-O UUID/load commands and available GPUCompiler **31001/32023/A**
provider identities. It also records
the HAO Runtime identities and an existing Kaby finalization record, if any.
It copies no Apple executables, does not read EFI and changes no installed
files or boot settings. Missing files or denied commands remain in the
report; they do not trigger a repair or a request for elevated access.

Send the ZIP privately when working with the maintainers. It can contain
hardware identifiers and volume details. Collection completion is **not**
an acceleration, compiler or installation PASS. The supplied family is a
label; the actual CPU/PCI identity still has to agree with the selected guide.

## 2. Choose the smallest applicable continuation

| What the existing installation establishes | Next step |
| --- | --- |
| Matching accelerated Intel GPU, working shader compilation/readbacks, reviewed driver/compiler provenance and a usable fallback | Retain the GPU installation. Build or reuse only the matching final userspace output in section 3. No image rebuild or EFI change follows from this route. |
| RenderBox/Full-Sync already equals the verified final output | Verify its inventory and activation; retain it. Do not layer another copy on top. |
| Desktop appears but Metal acceleration or shader compilation is absent/failing | Retain the installation and diagnose the base GPU/compiler path first. A userspace overlay cannot supply a missing accelerator or repair an unlinked framebuffer. |
| Missing/mixed GPU executables, failed strict signatures, unknown compiler/provider pairing or a different installed variant | Review the actual differences and the existing assembly/KC records. Do not copy individual kext executables or re-sign everything to force a match. A differing hash is not itself proof of a fault. |

`system_profiler` advertising Metal support is useful identity information,
not a substitute for an actual shader compile/render/compute readback. Record
the result of any existing readback harness before and after the change; the
file inventory does not execute one. Use the Intel device, especially on a
machine with another GPU. A benchmark alone is not a complete rendering test.

### Avoid the two ZBook assembly failures

1. **KDK order and complete bundles.** If the base GPU really needs replacement,
   integrate it through the machine's existing offline assembly/KC procedure.
   The complete intended bundles must survive the final KDK merge. Audit the
   selected boot snapshot, then the actual linked collections and existing
   EFI/KC binding **before booting that change**. The unchanged historical
   role-before-KDK order can leave new executables with old CodeResources.
   [Kaby prevention and comparison with X299/Z790](GPU-ASSEMBLY-ORDER.md).
2. **Compiler and provider are a pair.** For the exact published Kaby role,
   [the post-KDK/pre-KC correction](GPU-ASSEMBLY-ORDER.md) finalizes the plugin
   architecture and explicit GPUCompiler **32023** LLVM dependency. Its
   [ZBook file checker](ZBOOK-UHD630-BUILD.md#5-verify-the-fresh-accelerated-installation)
   applies only to that original role and its documented finalization variant.
   Mike's separately recorded four-file repair is another reviewed variant;
   it is not a reason to require everyone to rebuild. Broadwell uses its own
   OCLP/Metal **31001** selection. **Do not run the Kaby compiler surgery,
   ZBook assembly preparation, or Mike's repair on Broadwell.**

The repository does not yet supply a board-independent in-place GPU/KC
replacement procedure for an arbitrary existing HD 5500/HD 630 installation.
If the base does need kernel changes, prepare those from its actual assembly,
target and collection records on a test copy. This does not automatically
mean a clean reinstall. Merely having installed HAO does not establish that
our exact GPU payload is already present or hardware-qualified.

## 3. Build or reuse the final Scoped RenderBox plus Full-Sync output

Keep correctly built local GPU/role/RenderBox outputs. There is no reason to
repeat their construction just because the OS already exists. If they are
missing, build the selected family using the [shared Intel inputs and build
guide](INTEL-FAMILY-BUILD.md) and its family page. This builds local artifacts;
it does not require assembling or writing a new macOS image.

Use the [final family builder and its exact input command](CHRISTMAS-METAL-SYNC.md#fresh-family-build-gpu-role-to-final-synchronization-output)
with `family=kaby` or `family=broadwell`. Its heading “Fresh family build”
means a new local graphics output, not a new OS installation. Keep the
documented Xcode 26.5 compiler/SDK/signing environment, pinned donors and
reference hashes. For a Kaby build/resume/signing mismatch, use the
[reproducibility procedure](INTEL-BUILD-REPRODUCIBILITY.md); do not change
references to accept a different signing environment.

The current Intel output combines corrected Scoped RenderBox and final
Full-Sync. **Install that final combination once. Do not install the older
four-file scoped base or the historical ring-only intermediate first.**
The GPU Metal driver is unchanged by this userspace output.

Select the installed-container case using the
[full input/output checks](CHRISTMAS-METAL-SYNC.md#verify-the-final-container-and-existing-installation):

- No separately installed scoped framework: the final
  `first-install-overlay` writes **five paths**. “First install” refers to
  this framework, not the OS. The accelerated GPU baseline and intended
  family/PCI guard must already be established.
- Matching scoped framework without the old ring carrier: verify its base
  with `check_renderbox_ringsync.py`, the final wrapper's
  `base-build-record.json`, `--framework` and `--which input`; select the
  final **four-file** `post-install-overlay`.
- Matching old ring carrier: check it with
  `check_metal_sync_upgrade.py --which input` against the final source
  record, then select that final four-file update.
- Already matching final output: verify it with `--which output`; no apply
  is needed. An unrelated or mismatched RenderBox is not approved by the
  mere presence of `rbfix.dylib`.

Check the complete staged output with `check_metal_sync_upgrade.py
--which output` before deployment. Review an existing separate WindowServer
queue hook before activating another engine; do not stack both.

## 4. Apply to a test snapshot, verify and retain rollback

Follow the [native snapshot installation and rollback commands](CHRISTMAS-METAL-SYNC.md#native-snapshot-installation-and-fixed-rollback).
Use this installation's **actual stable snapshot UUID and XID**, a new
transaction state and the selected final overlay. Do not copy the X299 or
ZBook snapshot identities. If the stable snapshot came from an earlier
native deployment, retain its state and supply `--inherit-state` at the
initial check, as documented there.

The plan must account for exactly five first-install or four update paths
inside `RenderBox.framework`, with no GPU-kext, KC, EFI or Runtime writes.
Keep the existing OpenCL/OpenGL and separate desktop adaptations preserved.
Require the input, fallback, scope and signature checks before `--deploy`;
retain its receipt and verify after the normal reboot. The tool does not
restart the computer. A native snapshot is not a substitute for a backup.

If the installation used `hao patch --live`, retain its historical overlay,
journal and backup and review the [existing-live-installation notes](SNAPSHOT-ROLLBACK.md#existing-hao-live-patch-installations)
before preparing a native transaction. Do not redeploy a working result just
to obtain a receipt. The snapshot helper reuses `/` read-only only when the
requested snapshot UUID/name and target group/container identify the booted
snapshot; it does not try to mount that snapshot a second time.

After boot, verify the recorded candidate, the complete framework output and
its strict signature, plus the Intel activation line. With Reduce
Transparency and Increase Contrast off, record **before/after** flicker and
black artifacts as well as successful rendering. Check Finder/Dock, Control
Center and status icons, widgets, sleep/wake and the relevant panel/connectors.
Retain the same baseline readback results and any existing full compiler
crash report. Activation alone does not establish a visual improvement.

The [complete X299 fix/source index](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/FIX-SOURCE-INDEX.md)
links Finder/Dock, Control Center and Wi-Fi/Bluetooth icon work. Review each
item's source and deployment boundary separately for this Intel installation;
it is not a universal post-install script. Do not replace matched HAO
interface units with a smaller or unrelated set, replace only one Runtime
library, or copy a Radeon VII-specific helper onto an Intel GPU.

Mike's UHD 630 sampling problem remains under investigation. His guarded
`8086:9bc4` diagnostic is not a general HD 630/HD 5500 test package, and a
passing software-reference or offline build is not a flicker-free hardware
result. These family candidates retain their documented hardware-test limits.
