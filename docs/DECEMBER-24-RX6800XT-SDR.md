# December 24: RX 6800 XT / Z790 SDR flicker-free physical report

**dogansan reports a flicker-free SDR desktop on his physical Z790 +
Gigabyte RX 6800 XT**, running Golden Gate **27.2.1 / 26B131**, snapshot
**XID 62987**, with **Reduce Transparency off**. This is the first
independent physical SDR success reported after the Radeon VII/X299 result.

**Evidence level: contributor-reported hardware test; verification artifacts
pending.** The maintainer received the preliminary report from dogansan.
His installed hashes, source record, strict-signature output, activation log
and benchmark file have not yet been supplied for this snapshot. No 12/12
installed-output match is claimed here yet.

## SDR and HDR are separate results

| Check | Latest tester report |
| --- | --- |
| Hardware | Z790 + Gigabyte RX 6800 XT |
| System | Golden Gate 27.2.1, build `26B131` |
| Active snapshot | XID `62987`; snapshot UUID not yet supplied |
| SDR visual result | Reported 100% flicker-free in the tested Dock, Finder, Control Center and Spotlight; unwanted black/gray Liquid Glass artifacts also reported gone |
| Reduce Transparency | Off, according to the tester; no independent settings readback supplied |
| Geekbench 7 Metal | **133,000**, reported; benchmark file and workload details pending |
| HDR visual result | **Open:** dynamic black boxes move with the mouse cursor |
| Increase Contrast, display mode details and repeatability | Not yet supplied for this test |

The tester describes Metal/MPSGraph performance as retained. The reported
Geekbench score is recorded as such; it does not substitute for a new
standalone MPSGraph readback or an OpenCL result. The earlier **132,877**
Metal/HDR report belongs to the older ring-only snapshot and remains in its
[dated record](../evidence/navi21-z790-ringsync-physical-26b131.json).

The **SDR result is physically tested according to dogansan's report**.
It is not a claim of artifact-free HDR, universal Navi 21 compatibility,
long-uptime stability or an independently verified installed payload.
The generic `navi21-shared` output, RX 6900 XT, other Navi 21 IDs and Intel
outputs retain their own test boundaries.

## Candidate association and verification still to come

The published build route for dogansan's exact MPSGraph configuration is
**`rx6800xt-mpsgraph`**, a three-file full-sync Metal overlay. The source
record and installed checks must establish that XID `62987` contains this
exact published output. Its offline reference manifest SHA-256 remains:

```text
d8e2364bdcc38ee52b67722cf768a5242be6cc1f22d3e547faee6c0ca532f6a5
```

Record the following when the tester supplies them:

- source commit, `source-record.json`, complete 12/12 installed inventory
  and strict code-signature result;
- snapshot UUID and WindowServer `hao-v20-metal` activation log;
- retained scoped RenderBox/MPSGraph identities and the separate OpenCL
  manifest, with fresh readback results where available;
- saved Geekbench result and individual workload outcomes;
- separate SDR/HDR display settings, repeatable cursor/UI triggers,
  recordings, restart and uptime observations.

This documentation update changes no candidate, hash lock, EFI, BootKC or
snapshot procedure. The existing [Z790 full-sync instructions](../ports/z790-navi21/BUILD.md#step-7-full-rx-6800-xt-metal-synchronization)
and [all-target build/update guide](CHRISTMAS-METAL-SYNC.md) remain the
reproduction routes. Keep a fixed verified fallback and use the native
`--deploy` / `--rollback` mechanism documented there.

## Attribution and report record

Thanks to [dogansan](https://github.com/dogansan) for physical testing and
reporting both the SDR success and the remaining HDR artifacts. The HAO
synchronization adaptation builds on
[proshkin2019's v20 work](https://github.com/nullmoth/liberator/issues/88#issuecomment-8030911703)
in the [NullMoth/Liberator](https://github.com/nullmoth/liberator) context.
[Machine-readable preliminary report](../evidence/navi21-z790-christmas-metal-sync-reported-26b131.json)
· [full credits](../CREDITS.md).
