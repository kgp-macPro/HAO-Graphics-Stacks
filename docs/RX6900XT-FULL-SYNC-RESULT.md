# RX 6900 XT / Z370: full-sync SDR success, Metal and OpenCL verified

**Later, separate Runtime trial:** galisrule now
[reports improved desktop responsiveness with a newer unpatched Runtime](GALISRULE-RUNTIME-PERFORMANCE.md).
That user report concerns XID 449766, retaining this page's XID 280278 as
fallback. The original graphics measurements and evidence below remain
their own baseline; no reference package or Full-Sync parameter is changed.

**[galisrule](https://www.insanelymac.com/forum/profile/848298-galisrule/) reports flicker-free SDR on his RX 6900 XT / Z370,
with Reduce Transparency and Increase Contrast both off.** Geekbench 7.1.0
Metal **138,539** and OpenCL **119,209** each completed **11/11 valid
workloads**. Metal render/compute, private-heap, MPSGraph and OpenCL readbacks
passed. **HDR is untested. Reported desktop sluggishness and startup display
delay remain open; the cause has not been established.**

This is the separate **`rx6900xt-mpsgraph` full-sync branch**, not the earlier
ring-only snapshot or the generic ten-file `navi21-shared` carrier.
[Build, exact inputs and native snapshot workflow](CHRISTMAS-METAL-SYNC.md)
and [machine-readable test record](../evidence/navi21-rx6900xt-full-sync-physical-26b131.json).

## Configuration and verification depth

| Check | Supplied tester result |
| --- | --- |
| Board / CPU | Gigabyte Z370 AORUS Ultra Gaming WiFi / Intel Core i9-9900K |
| GPU | Radeon RX 6900 XT 16 GB, reported effective `1002:73bf`; original versus effective ID not independently established |
| System | Golden Gate 27.2.1 / `26B131`, HAO `iMac20,2` profile |
| Active native snapshot | XID **280278**, actual UUID `A9938CC7-6020-4F86-A440-52D408C851EC` |
| Fixed fallback | XID **208362**, actual UUID `0A79923A-5F19-45EC-97C3-76B34B412B47` |
| Native deployment | Three Metal-bundle writes; backing restored; post-boot inventory/signatures and fallback verification reported PASS |
| Installed Metal output | **12/12**, modes, symlinks and strict signature reported PASS |
| OpenCL preservation | Existing **24/24** installed set reported PASS after the update |
| MPSGraph preservation | Existing helper retained; activation and readback passed |
| RenderBox preservation | Existing corrected scoped `shared-navi21 / status` retained; see the binary distinction below |
| SDR | Flicker-free; Finder/Dock icons draw, Finder opens folders without the earlier hang |
| HDR | **Untested on this card** |
| Responsiveness | **Open:** reported desktop sluggishness and longer startup display blackout |

**Evidence level:** contributor hardware report with supplied verification
output and selected hashes. The supplied overlay-manifest and helper hashes
match our published offline reference. The complete new installed 12-file
Metal hash list and original `.gb7` files have not been supplied. The
maintainer did not access the tester's machine or rerun its signature checks.

The actual fallback UUID above is distinct from its name,
`com.apple.bless.CA55D204-F5FB-414D-9AD5-436FDE2B681E`. The name suffix must
not be used as if it were the actual snapshot UUID.

## Source association and activation

The tester used Graphics Stacks `1e8835001164ce2ecf7d461c71d80b004f4b7e84`,
HAO-X299 `f799e9cfc694cd81868ca4e1d6420b09eb5a6b45` and HAO Patcher
`b3367205d7244fb4289a186cb487fea3f3a40235`. Two independent offline builds
were reported identical, using SDK 26.5 and clang 21.0.0.

| Reported value | SHA-256, matching the published `rx6900xt-mpsgraph` reference |
| --- | --- |
| Update overlay manifest | `43861becae32836452d813daa733144adba76d06889911f3c809f18063c1b2df` |
| `libHAORingSync.dylib` | `fe1a21b51f18f6e4440aa1ca62f3597eb46fea4967e45522f0b6659c57786573` |

Supplied WindowServer activation output:

```text
WindowServer[171:45a] (libHAORingSync.dylib) hao-v20-metal: installed on GFX10_MtlDevice; queue=1 ring=1 dmfix=1 wait=completed cap_us=25000; scoped RenderBox retained
```

This confirms reported activation of the full synchronization combination;
the visual and performance observations remain separate results.

## RenderBox: retained scoped profile, not a new binary install

The tester now identifies his existing framework as corrected
**`shared-navi21 / status`**, installed since December 22: scoped UI hosts,
extension-only bundle checks with an autorelease pool, and the effective
AMD PCI guard `73bf` / `73af` / `73a5`. He supplied the installed framework's
seven file hashes, recorded in the machine-readable evidence.

He also staged a new four-file RenderBox candidate, which passed its own
manifest check. Its executable, `rbfix.dylib` and `CodeResources` differed
from his installed files; the shader matched, and he reports unchanged
source/guard hashes. **He did not apply that newly staged overlay.** This is
physical evidence for the retained shared/status source profile alongside
full-sync, not proof that the current four-file rebuild was installed.

The full-sync update preserves his MPSGraph helper, OpenCL set and existing
scoped RenderBox. No additional RenderBox snapshot was needed for this test.

## Readbacks and benchmarks

| Test | Reported result |
| --- | --- |
| Metal render / compute | PASS: 256 RGBA pixels / 64 words |
| Private heap | PASS: 64/64 words |
| MPSGraph | PASS: 64/64 floats |
| Additional Metal compute | PASS: 256 words, zero mismatches |
| OpenCL | PASS: 256/256 words |
| Geekbench 7.1.0 Metal | **138,539**, complete, 11/11 workloads valid |
| Geekbench 7.1.0 OpenCL | **119,209**, complete, 11/11 workloads valid |

Metal still reports `AMD Radeon HD GFX10 Family Unknown Prototype`; OpenCL
reports `AMD Radeon Unknown Prototype Compute Engine`. These names alone
do not establish or disprove acceleration; the readbacks and completed
workloads are the relevant results here.

| Geekbench workload | Metal | OpenCL |
| --- | ---: | ---: |
| Background Blur | 38,037 | 88,875 |
| Face Tracking | 81,845 | 107,352 |
| Super Resolution | 174,556 | 175,165 |
| Horizon Detection | 135,706 | 95,913 |
| Photo Filter | 183,395 | 128,282 |
| Video Filter | 128,838 | 102,240 |
| RAW | 253,873 | 142,182 |
| Feature Matching | 253,270 | 145,939 |
| Path Tracer | 141,057 | 134,665 |
| Particle Physics | 130,469 | 102,573 |
| Fluid Simulation | 174,999 | 114,656 |

The result fields and workload scores above were transcribed by the tester;
the original benchmark files and their checksum verification remain pending.
Single benchmark runs do not establish a performance trend or rule out
interactive desktop latency.

## Remaining work and test boundaries

- Test HDR separately on this RX 6900 XT; no HDR finding from another GPU is inferred.
- Measure the reported desktop sluggishness and startup display delay with repeatable comparisons; no cause or resolution is claimed.
- Obtain the complete newly installed Metal hash list, source record and original benchmark files.
- Repeat boots and longer-uptime checks on this exact configuration.

The [earlier compute results](NAVI21-COMPUTE-TRIAL.md) and
[ring-only snapshot](../evidence/navi21-rx6900xt-ringsync-physical-26b131.json)
remain historical, separate configurations. This post-install result does
not qualify a fresh Z370 image/EFI, other Navi 21 IDs, the generic shared
carrier or any Intel output. Upstream synchronization authorship remains
with proshkin2019 in the NullMoth/Liberator context; galisrule is credited
for this physical verification and its limitations.
