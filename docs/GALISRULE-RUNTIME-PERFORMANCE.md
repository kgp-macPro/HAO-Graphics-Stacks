# RX 6900 XT / Z370: galisrule's separate Runtime performance report

**User report, not a maintainer reproduction or a new reference package.**
Thank you, [galisrule](https://www.insanelymac.com/forum/profile/848298-galisrule/),
for the before/after measurements and snapshot-tool observations.
He reports noticeably smoother window dragging and quicker Apple-menu
response after replacing the two HAO Runtime libraries on his own Z370 /
Core i9-9900K / RX 6900 XT installation, keeping the graphics stack unchanged.

The initial performance report is dated **December 29, 2026**. Its subsequent
Runtime comparison and the numbers below were relayed to KGP in writing.
The complete original before/after spindumps were requested for review.
The tester later reported that they had been deleted and could not be
recovered. They have not been independently reviewed; the original figures
below remain a written user report. The report is transcribed
in a [separate machine-readable record](../evidence/galisrule-runtime-performance-user-report.json).

**January 2 documentation follow-up:** a later, separately patched d25585f
candidate with our SimpleBCM profile passed the tester's **3/3 wireless AirDrop
transfers in each direction and 4/4 Watch unlocks**, with about twelve hours
without another sharingd crash. [The canonical Continuity report and support
corrections](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/JANUARY-2-GALISRULE-CONTINUITY.md)
are maintained in HAO-X299. These are functional results for that later
candidate, not Continuity tests of the original unpatched performance snapshot.

**The daily X299, its working AirDrop/Apple Watch adaptations, all pinned
inputs and the published graphics/reference packages remain unchanged.**
This is not an instruction to replace either Runtime library on another system.

## Reported configuration and isolated change

| Item | User-supplied value |
| --- | --- |
| Platform | Gigabyte Z370 / Core i9-9900K / 48 GB RAM / Radeon RX 6900 XT |
| OS / SMBIOS | Golden Gate 27.2.1 / `26B131` / `iMac20,2` |
| Display | 5120 × 2880, UI 2560 × 1440 at 60 Hz, SDR; no HDR test |
| Graphics baseline | Existing `rx6900xt-mpsgraph` Full-Sync with scoped RenderBox and compute fixes retained, according to the tester |
| Runtime comparison | Reported `5a7d3fc` → **unpatched** `d25585f`; these are the supplied short commit identifiers, not newly verified build pins |
| Changed files | `/usr/lib/hao/libhao.dylib` and `/usr/lib/hao/libhao_identity.dylib` |
| Retained components | Embedded stubs, HAO launcher, HaoExec, kernel collection, EFI and graphics stack, according to the tester |
| Trial / fallback | Reported candidate XID **449766**, fallback XID **280278**, native verification PASS; actual snapshot UUIDs not supplied for this comparison |
| AOT | Reported 961 cached, zero failed after first login |

The tester says `src/front/stub.c` is identical between the two revisions.
That observation and successful AOT generation alone do not establish full
ABI compatibility or all application/Continuity behavior. No after-update
library hashes/UUIDs or complete build manifest were supplied in this report.

## CPU time during the reported eight-second captures

These are **process CPU seconds within each capture**, not elapsed time to
open one menu, window frame time, FPS or a claim of overall percentage speedup.
The original captures are no longer available for independent review.

| Activity / process | Before | After |
| --- | ---: | ---: |
| Window drag / WindowManager | 7.964 s | 5.779 s |
| Window drag / WindowServer | 1.325 s | 2.269 s |
| Apple-menu activity / MenuBarAgent | 5.253 s | 1.881 s |

The original dragging capture reports 800 samples; the original menu capture
reports 801. The reported WindowManager main-thread counts during dragging
change as follows, out of 800 samples:

| Stack observation | Before | After |
| --- | ---: | ---: |
| `hao_sv_collect_value_patches` | 303 | 86 |
| `hao_dladdr` | 159 | 0 |
| Idle | 0 | 227 |

Inclusive stack counts overlap and must not be added as independent costs.
The figures are consistent with less work in the reported Runtime hot paths,
but do not isolate one upstream commit as the cause or qualify other systems.
The tester describes the result as an early improvement, with no breakage
noticed so far; it is not a long-uptime or complete functional regression.

## Full-Sync waits: observation remains open

The tester reports WindowServer `libHAORingSync` / `finish_wait` samples
increasing from **33 to 163 out of 800** during dragging. A shift in sampled
wait time after reducing another CPU bottleneck does not, by itself, show
either more frames or a new synchronization limit. The original captures
are no longer available to examine their timing and thread context; a new
measurement would be a separate comparison.

No Full-Sync parameter, helper, GPU role or reference hash is changed as a
result of this report. The [earlier flicker-free SDR report](RX6900XT-FULL-SYNC-RESULT.md)
continues to describe its own baseline XID 280278 and test boundaries.
The newer Runtime trial does not inherit fresh GPU benchmarks or an HDR result.

## Build notes and continuity boundary

The user reports Xcode 26.5 clang, compilation with the **27.3 SDK** for
`O_CLOFORK` in `spawn_pref.c`, and linking with the **26.5 SDK**. This records
his build environment; it is not a replacement for the project's pinned
toolchain or a published two-library upgrade recipe.

His comparison starts with the original `5a7d3fc` Runtime. The later tested
X299 Freeform/AirDrop/Apple Watch work instead uses the audited `f3abab48`
source plus the [ordered X299 patches](https://github.com/kgp-macPro/HAO-X299/blob/main/patches/README.md).
No AirDrop, Apple Watch Unlock, AirPlay or Freeform result was supplied for
his unpatched `d25585f` trial. Those functions were **not reported as broken in
that performance report**; their preservation was not established by its
measurements. The later patched Continuity candidate has the separate results
linked above. AirPlay and Freeform remain outside that follow-up's test scope.

The daily X299 Runtime is retained. Any future newer-Runtime integration
would be a separate candidate requiring its own source/build provenance
and functional checks while preserving the existing fixes.

## Snapshot feedback and next review

Galisrule also identified the already booted fallback's second-mount failure
and a maintenance mount directory disappearing after unmount. The public
[snapshot corrections](https://github.com/kgp-macPro/HAO-Graphics-Stacks/commit/6ba056363feaf71b1fe3747537597b1c937d3d3c)
now reuse an exactly identified booted snapshot read-only and recreate the
recorded maintenance mountpoint before restoring its read-only mount.
The [current native snapshot guide](SNAPSHOT-ROLLBACK.md) states the tested
scope; the [follow-up CI correction](https://github.com/kgp-macPro/HAO-Graphics-Stacks/commit/3ae048dbd2e38bcd240128060a82ae42411ba262)
supports Linux offline tests while retaining strict native Darwin flag reads.
These helper changes do not constitute a maintainer deployment of his Runtime.

The tester subsequently moved the unchanged installation from SATA to NVMe
and reported about 18 seconds to WindowServer rather than about 24. This is
an owner observation across a storage change, not an isolated Runtime timing
result; the lost spindumps predate the move. No new performance capture,
rebuild or configuration change is requested from the successful tester now.
