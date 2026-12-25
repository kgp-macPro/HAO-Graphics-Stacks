# December 24: RX 6800 XT / Z790 SDR flicker-free physical result

**dogansan reports a flicker-free SDR desktop on his physical Z790 +
Gigabyte RX 6800 XT**, running Golden Gate **27.2.1 / 26B131**, snapshot
**XID 62987**, with **Reduce Transparency off**. This is the first
independent physical SDR success reported after the Radeon VII/X299 result.

**Verification follow-up received:** all **12/12 tester-supplied installed
SHA-256 values**, including the retained MPSGraph helper, match the published
`rx6800xt-mpsgraph` full-sync output. The supplied overlay manifest hash also
matches. Dogansan supplied passing native snapshot/fallback verification,
the complete-inventory/mode/symlink/strict-signature check and the active
WindowServer synchronization line.

**Evidence level: contributor-tested hardware result with maintainer-checked
reported hash values and supplied verification output.** The maintainer did
not access the tester's machine or rerun its signature checks directly.
[Supplied verification transcript](../evidence/navi21-z790-christmas-metal-sync-verification-26b131.txt)
and the [machine-readable record](../evidence/navi21-z790-christmas-metal-sync-reported-26b131.json)
keep this distinction explicit.

## SDR and HDR are separate results

| Check | Latest tester report |
| --- | --- |
| Board / CPU | ASUS ROG Maximus Z790 Dark Hero, Intel Core i5-14600K |
| GPU | Gigabyte Radeon RX 6800 XT, `1002:73bf`, revision `c1` |
| Display | Samsung Odyssey G85SB, 3440 x 1440 via DisplayPort |
| System | Golden Gate 27.2.1, build `26B131` |
| Route | `rx6800xt-mpsgraph`, Route B from the existing 12-file MPSGraph + ring-sync base |
| Active snapshot | XID **62987**, actual UUID `401F5252-A7DC-480F-A506-65EBC8913569` |
| Fixed fallback | XID **53441**, actual UUID `5C7FCCB1-106F-4B37-89E9-65342D18CA5E` |
| Native inventory/signature/fallback check | PASS, supplied output for running candidate XID 62987 |
| Installed Metal output | **12/12 supplied hashes match**; tester's checker reports modes, symlinks and strict signature PASS |
| WindowServer activation | `GFX10_MtlDevice; queue=1 ring=1 dmfix=1 wait=completed cap_us=25000` |
| MPSGraph helper | Hash matches the retained input helper and published output |
| SDR visual result | Reported 100% flicker-free in the tested Dock, Finder, Control Center and Spotlight; unwanted black/gray Liquid Glass artifacts also reported gone |
| Reduce Transparency | Off, according to the tester; no independent settings readback supplied |
| Geekbench 7 Metal | **133,000**, reported for this snapshot in the initial report; benchmark file and workload details not yet supplied |
| HDR visual result | **Open:** dynamic black boxes move with the mouse cursor |
| Increase Contrast, HDR mode details and repeatability | Not yet supplied for this test |

The snapshot-name text in the report is truncated. The UUIDs above are the
supplied **actual snapshot UUIDs**, not reconstructed `com.apple.bless` name
suffixes. No complete snapshot name is inferred from that truncated text.

The tester describes Metal/MPSGraph performance as retained. The reported
Geekbench score is recorded as such; it does not substitute for a new
standalone MPSGraph readback or an OpenCL result. The earlier **132,877**
Metal/HDR report belongs to the older ring-only snapshot and remains in its
[dated record](../evidence/navi21-z790-ringsync-physical-26b131.json).

The **SDR result is contributor-tested**, with a complete matching supplied
hash set and activation output. It is not a claim of artifact-free HDR,
universal Navi 21 compatibility or long-uptime stability.
The generic `navi21-shared` output, RX 6900 XT, other Navi 21 IDs and Intel
outputs retain their own test boundaries.

## Installed output and activation

The published build route for dogansan's exact MPSGraph configuration is
**`rx6800xt-mpsgraph`**, a three-file full-sync Metal overlay. The supplied
complete 12-file path set and every SHA-256 value match the published output
in [the offline reference](../evidence/christmas-metal-sync-offline-26b131.json).
The following overlay manifest SHA-256 is now both reported by the tester
and matched to that reference:

```text
d8e2364bdcc38ee52b67722cf768a5242be6cc1f22d3e547faee6c0ca532f6a5
```

The tester supplied:

```text
PASS: running candidate XID 62987, recorded inventory/signatures and stable fallback identity verified
PASS: rx6800xt-mpsgraph output 12/12 files; modes, symlinks and strict signature

WindowServer[179:45d] (libHAORingSync.dylib) hao-v20-metal: installed on GFX10_MtlDevice; queue=1 ring=1 dmfix=1 wait=completed cap_us=25000; scoped RenderBox retained
```

The separate `codesign --verify --deep --strict` output reports the installed
bundle valid on disk and satisfying its Designated Requirement. These outputs
establish the tester-reported active HAO engine as well as a matching installed
hash set; they are more than an offline build or a visual-only observation.

| File inside `AMDRadeonX6000MTLDriver.bundle` | Supplied SHA-256, matched to reference |
| --- | --- |
| `Contents/Frameworks/libHAORingSync.dylib` | `fe1a21b51f18f6e4440aa1ca62f3597eb46fea4967e45522f0b6659c57786573` |
| `Contents/MacOS/AMDRadeonX6000MTLDriver` | `f579dad559bed35da067d9890e79a65a3d9a9712da641e593947d94e45350641` |
| `Contents/_CodeSignature/CodeResources` | `2983f5a22a8ce269e14c2e1ec08ae4ca6ad8ba1afbf10dc82d9aad42a549abdb` |
| Retained `Contents/Frameworks/libHAOMPSGraphHeap.dylib` | `3f9aaa7f7d23b7b5dd4b3805872a3db0bd2c5bdd0538a85864ab54e4aa187d5c` |

## Remaining checks and boundaries

- **HDR is unresolved.** SDR success does not close the cursor-following
  black-box finding in HDR.
- The MPSGraph helper's identity is confirmed by its supplied hash. Fresh
  standalone Metal/MPSGraph/OpenCL readback output for XID 62987 was not
  included in this follow-up.
- The native verification and activation output reference the retained
  baseline, but fresh per-file scoped RenderBox and 24-file OpenCL hashes
  were not included. Do not label those as newly independently compared.
- The original `source-record.json`, saved Geekbench `.gb7` file, individual
  workload outcomes, controlled SDR/HDR recordings, repeated boots and longer
  uptime observations remain separate evidence to collect.
- The maintainer compared the supplied values and output; no direct access
  to the tester's System files or signature verifier is claimed.

This documentation update changes no candidate, hash lock, EFI, BootKC or
snapshot procedure. The existing [Z790 full-sync instructions](../ports/z790-navi21/BUILD.md#step-7-full-rx-6800-xt-metal-synchronization)
and [all-target build/update guide](CHRISTMAS-METAL-SYNC.md) remain the
reproduction routes. Keep a fixed verified fallback and use the native
`--deploy` / `--rollback` mechanism documented there.

## Attribution and report record

Thanks to [dogansan](https://github.com/dogansan) for physical testing,
the matching verification output and the separate HDR finding. The HAO
synchronization adaptation builds on
[proshkin2019's v20 work](https://github.com/nullmoth/liberator/issues/88#issuecomment-8030911703)
in the [NullMoth/Liberator](https://github.com/nullmoth/liberator) context.
[Machine-readable hardware report](../evidence/navi21-z790-christmas-metal-sync-reported-26b131.json)
· [full credits](../CREDITS.md).
