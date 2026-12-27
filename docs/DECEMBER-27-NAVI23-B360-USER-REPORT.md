# RX 6600 XT / ASUS B360: bliss95's Golden Gate user report

**[bliss95](https://www.insanelymac.com/forum/profile/1215226-bliss95/)
reports an accelerated Navi 23 desktop on ASUS TUF B360 Pro Gaming,
Intel Core i5-8400 and Radeon RX 6600 XT 8 GB (`1002:73ff`), running
Golden Gate 27.2.1 / `26B131`.** He reports building the image and applying
the patch stack using HAO-X299 and HAO Graphics Stacks GitHub tools.

**Thank you, bliss95, for sharing the working configuration, validation
summary and desktop screenshot.** This is the first contributor-reported
accelerated Navi 23 desktop recorded by this project. It is a **user report
with a screenshot**, not a maintainer hardware test or an independently
matched installation of every published reference artifact.

[Original InsanelyMac report](https://www.insanelymac.com/forum/topic/363448-macos-27-golden-gate-on-intel-x299-with-lythka%E2%80%99s-hao-radeon-vii/page/8/#findComment-2858385)
· [Machine-readable record](../evidence/navi23-bliss95-b360-user-report-26b131.json)
· [Navi 23 source/build guide](../stacks/NAVI23.md).

## Reported configuration

| Component | User-supplied configuration |
| --- | --- |
| Motherboard | ASUS TUF B360 Pro Gaming |
| CPU / memory | Intel Core i5-8400 (Coffee Lake), 32 GB DDR4 |
| CPU configuration | Kaby Lake CPUID spoof using `Cpuid1Data` / `Cpuid1Mask`, with `DummyPowerManagement=True`, as reported by the tester |
| GPU | AMD Radeon RX 6600 XT 8 GB, Navi 23, reported PCI ID `1002:73ff`; revision and original/effective-ID comparison not supplied |
| OS / SMBIOS | macOS 27.2.1 Golden Gate `26B131`, `iMacPro1,1` |
| Boot | OpenCore 1.0.8; `HaoExec.kext`, `IntelCommpage.kext`, CryptexFixup, `-crypt_force_avx`, `agdpmod=pikera` |
| Assembly | Offline `navi23-73ff` role, according to the report |
| Metal compiler | `26B131`-matched `libGPUCompilerImplLazy.dylib`; supplied SHA-256 prefix `f6f396f1…` only |

The CPUID settings describe this user's baseline. The report does not
establish that those settings are required on every Coffee Lake machine.

## Reported graphics and stability results

| Area | Reported observation | Evidence boundary |
| --- | --- | --- |
| GPU acceleration | `AMDRadeonX6000_AMDNavi23GraphicsAccelerator` active; `DPM=1`, `AccelCaps=15`, `GPUDCCDisplayable=Yes`, Metal 3 | Tester output and screenshot; no maintainer rerun |
| Metal compiler | `mtlprobe` reports `shaderCompile: OK`, no MTLCompilerService XPC crashes | Shader compilation reported; a separate full render/compute readback record was not supplied |
| Scoped RenderBox / icons | `rbfix.dylib` active in Dock (`installed=1`); Desktop, Finder, Dock, menu bar and Control Center icons render | Exact helper source revision and complete installed hashes not supplied |
| Interface units | Full-sized SkyLight (22,599 bytes) and Foundation (118,525 bytes), paired with Tahoe `25G342` `iconservicesagent` | Tester says keeping the full units avoided Dock-bounce / lsd hangs; no independent causal A/B |
| Liquid Glass / synchronization | WindowServer uses `amd_onequeue.dylib`; `ReduceTransparency=0`, synchronization flags active; sleep/wake reported stable | Reported runtime state; HDR and sustained-uptime qualification not supplied |
| MPSGraph | `libHAOMPSGraphHeap.dylib`, with a `73ff` PCI guard, reports shared-heap to private-VRAM adaptation active | Helper activation reported; separate MPSGraph matmul/readback or benchmark evidence not supplied |
| Video | `AMDRadeonVADriver2.bundle`, `AMDVCN2`, HEVC encode/decode flags; live hardware H.264 and HEVC encode/decode reported with status 0 | Reported live tests; original media-test logs not supplied |
| OpenGL / OpenCL | All four OpenGL contexts (`Default`, `Accelerated`, `RGB8`, `RGB10`); OpenCL `3425AMD`, compiler available | Reported contexts/device/compiler; no complete benchmark files supplied |
| TCP PRR | X299 `tools/tcp-prr` guard with `net.inet.tcp.prr=0` reportedly stopped `_tcp_prr_update + 0xb2` divide-error panics | Attributed to the user's observed result |
| Storage | X299 FSKit feature-flag changes, `DAMountMethod=kext` and `FSImplementation=['kext']` reportedly avoided fskitd/LaunchServices hangs with FAT32/exFAT | Post-install filesystem report; does not change first-setup drive-isolation guidance |

## Exact package correspondence remains separate

The user describes a dual weak-link installation of `amd_onequeue.dylib`
and the PCI-guarded MPSGraph helper into `AMDRadeonX6000MTLDriver`, followed
by re-signing. Raw Mach-O load commands, source revisions, complete file
hashes and the final overlay manifest were not supplied. In particular,
this report does **not** establish that the combination is byte-identical
to the published generic three-file `navi23-73ff` Full-Sync overlay, or to
a Navi 21 MPSGraph output. Its own Navi 23 MPSGraph adaptation is recorded
as reported, without making it a new published reference package.

The screenshot and report establish the contributor's reported working
desktop baseline. Exact binary/reference correspondence, HDR, benchmark
readbacks, snapshot/fallback identities and longer-uptime validation remain
unestablished. Those limits do not diminish the contribution or require
the tester to undertake another debugging programme.

This Intel B360 / RX 6600 XT result does not resolve the separate Ryzen
5 3400G / RX 6600 Setup Assistant failure tracked in
[HAO-X299 issue 2](https://github.com/kgp-macPro/HAO-X299/issues/2).
The existing installation and post-install sequence is unchanged.

## Original desktop screenshot

<a href="../screenshots/images/december-27-bliss95-navi23/b360-rx6600xt-desktop.jpg"><img src="../screenshots/images/december-27-bliss95-navi23/b360-rx6600xt-desktop.jpg" alt="bliss95's reported ASUS B360, Core i5-8400 and RX 6600 XT Golden Gate 26B131 desktop with validation summary and About This Hack" width="760"></a>

*Unmodified screenshot supplied with bliss95's user report. The terminal
validation summary and About This Hack show the reported desktop state;
the image alone does not independently verify every test listed above.*

[Screenshot SHA-256](../screenshots/images/december-27-bliss95-navi23/SHA256SUMS).
