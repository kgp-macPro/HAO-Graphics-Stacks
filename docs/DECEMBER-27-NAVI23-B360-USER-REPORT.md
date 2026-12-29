# RX 6600 XT / ASUS B360: bliss95's Golden Gate user report

**[bliss95](https://www.insanelymac.com/forum/profile/1215226-bliss95/)
reports an accelerated, flicker-free RX 6600 XT desktop with Scoped RenderBox
and his local synchronization/MPSGraph configuration on ASUS TUF B360 Pro
Gaming / Intel Core i5-8400, Golden Gate 27.2.1 / `26B131`.** His follow-up
reports transparent Liquid Glass (`ReduceTransparency=0`) and stable sleep/wake.

**Thank you, bliss95, for the configuration, screenshot and detailed follow-up
inventories and activation output.** This remains a **contributor hardware
report**, not a maintainer hardware rerun or an identical installation of
every published reference artifact. Existing reference packages and hashes
are unchanged; this report requires no change to our proshkin-based Full-Sync.

[Original InsanelyMac report](https://www.insanelymac.com/forum/topic/363448-macos-27-golden-gate-on-intel-x299-with-lythka%E2%80%99s-hao-radeon-vii/page/8/#findComment-2858385)
· [Synchronization/hash follow-up](https://www.insanelymac.com/forum/topic/363448-macos-27-golden-gate-on-intel-x299-with-lythka%E2%80%99s-hao-radeon-vii/page/8/#findComment-2858445)
· [Full supplied inventories and machine-readable comparison](../evidence/navi23-bliss95-b360-user-report-26b131.json)
· [Navi 23 source/build guide](../stacks/NAVI23.md).

## Reported configuration

| Component | User-supplied configuration |
| --- | --- |
| Motherboard | ASUS TUF B360 Pro Gaming |
| CPU / memory | Intel Core i5-8400 (Coffee Lake), 32 GB DDR4 |
| CPU configuration | Kaby Lake CPUID spoof using `Cpuid1Data` / `Cpuid1Mask`, with `DummyPowerManagement=True`, as reported by the tester |
| GPU | AMD Radeon RX 6600 XT 8 GB, Navi 23, reported `1002:73ff`, revision `0x00c1`; original/effective-ID comparison not supplied |
| OS / SMBIOS | macOS 27.2.1 Golden Gate `26B131`, `iMacPro1,1` |
| Boot | OpenCore 1.0.8; `HaoExec.kext`, `IntelCommpage.kext`, CryptexFixup, `-crypt_force_avx`, `agdpmod=pikera` |
| Assembly | Offline `navi23-73ff` role, according to the original report |
| Metal compiler | `libGPUCompilerImplLazy.dylib`, 76,873,216 bytes; full supplied SHA-256 exactly matches the published `26B131` reference |

The CPUID settings describe this user's baseline; they are not established
requirements for every Coffee Lake machine.

## Reported graphics and stability results

| Area | Reported observation | Evidence boundary |
| --- | --- | --- |
| GPU acceleration | `AMDRadeonX6000_AMDNavi23GraphicsAccelerator` active; `DPM=1`, `AccelCaps=15`, `GPUDCCDisplayable=Yes`, Metal 3 | Tester output and screenshot; no maintainer rerun |
| Desktop / synchronization | Follow-up reports **100% flicker-free** transparent Liquid Glass, `ReduceTransparency=0`, stable sleep/wake; GFX10 activation output supplied | Specific local helper layout below; HDR and sustained-uptime qualification remain open |
| Metal compiler | `mtlprobe` reports `shaderCompile: OK`, no MTLCompilerService XPC crashes; full compiler hash now supplied and matches | No separate full render/compute readback record supplied |
| Scoped RenderBox / icons | `rbfix.dylib` active in Dock (`installed=1`); working Desktop, Finder, Dock, menu bar and Control Center icons; seven framework file hashes supplied | `navi23-73ff` status profile / PCI allowlist reported; exact helper source/guard correspondence not independently verified |
| Interface units | Full-sized SkyLight (22,599 bytes) and Foundation (118,525 bytes), paired with Tahoe `25G342` `iconservicesagent` | Tester says keeping the full units avoided Dock-bounce / lsd hangs; no independent causal A/B |
| MPSGraph | Bundled `libHAOMPSGraphHeap.dylib`, reported `73ff` PCI guard and shared-heap to private-VRAM adaptation | Helper hash supplied; source identity and separate matmul/readback/benchmark evidence not supplied |
| Video | `AMDVCN2`, HEVC encode/decode flags; live hardware H.264 and HEVC encode/decode reported with status 0 | Original media-test logs not supplied |
| OpenGL / OpenCL | Four OpenGL contexts (`Default`, `Accelerated`, `RGB8`, `RGB10`); OpenCL `3425AMD`, compiler available | No complete benchmark files supplied |
| TCP PRR | X299 `tools/tcp-prr` guard with `net.inet.tcp.prr=0` reportedly stopped `_tcp_prr_update + 0xb2` divide-error panics | User-observed result |
| Storage | X299 FSKit feature flags, `DAMountMethod=kext` and `FSImplementation=['kext']` reportedly avoided fskitd/LaunchServices hangs with FAT32/exFAT | Post-install report; first-setup drive-isolation guidance unchanged |

## Follow-up: installed layout, hashes and activation

The supplied `otool -L` excerpt identifies two **weak** dependencies:

```text
/Library/NullMoth/lib/amd_onequeue.dylib
@loader_path/../Frameworks/libHAOMPSGraphHeap.dylib
```

The supplied WindowServer activation line is:

```text
amd_onequeue_v14: installed on GFX10_MtlDevice (<private>) (plain 1 count 1 desc 1 ws 1 dmfix 1 fprot 1 wait_mode 2 wait_us 25000)
```

The tester also reports `codesign --verify --deep --strict` passing for the
installed eleven-file Metal bundle. These are supplied results, not signatures
rechecked by the maintainer on his machine. The `v14` log marker alone does
not identify the source release: the Metal source supplied with the v20
package is byte-identical to the earlier Kit source, as recorded in
[the synchronization source comparison](CHRISTMAS-METAL-SYNC.md#what-changed-and-who-developed-it).
Our HAO adaptation has its own constructor/scope/settings changes.

The full compiler SHA-256 matches the pinned `26B131` value exactly:

```text
f6f396f1de9da15ade127b54adc20a82a2d482e83453bc67a55e34919fb8b89b
```

Comparison of the supplied Metal inventory with our **unchanged generic
`navi23-73ff` output** confirms:

- Both inventories have **11 regular files**. Twelve files are not a universal
  Full-Sync requirement; separate retained-MPSGraph branches have that layout.
- Eight common stock/resource files match exactly.
- The Metal executable and CodeResources hashes differ.
- His bundle contains `libHAOMPSGraphHeap.dylib`; the generic reference contains
  `libHAORingSync.dylib`. His `amd_onequeue.dylib` is outside the bundle.

His seven supplied RenderBox file hashes and reported status-profile digest
are retained in the [machine-readable record](../evidence/navi23-bliss95-b360-user-report-26b131.json).
They document his installed variant; they do not independently prove its
source/PCI-guard identity. The external `amd_onequeue.dylib` binary hash and
source revision were not supplied. The tester describes equivalent sync
behavior, but the listed flags and inventories do not establish complete
source, binary or behavioral equivalence to our HAO-derived Full-Sync.

## Qualification

This is a **user-reported flicker-free local Navi 23 configuration**, with
Scoped RenderBox, synchronization/MPSGraph activation and supplied component
hash inventories. It is not labelled as the exact generic reference output.
No driver, Full-Sync code, reference hash, EFI, Runtime or installation
sequence changes for this report, and his working configuration need not
be replaced to match our packaging.

HDR, benchmark/readback files, snapshot/fallback identities and longer-uptime
qualification remain separate. This Intel B360 result did not diagnose the
separate Ryzen 5 3400G / RX 6600 Setup Assistant failure. In a later
[first Ryzen desktop-boot report](DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md),
artefvck reports Navi 23 and Picasso boots after a Zen+-related workaround.
His CPU patch is unreviewed and post-installation remains open.

## Separate Setup Assistant workaround

The author later posted an account-record/home-template Setup Assistant bypass.
It is documented separately in [HAO-X299, with the original source and clear
boundaries](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/SETUP-BYPASS-USER-WORKAROUND.md). It is not a full migration, a proven fix for the
Ryzen AvatarKit/VFX crash, or additional GPU/Full-Sync qualification. The
standard first-boot procedure and Mike's repair remain unchanged.

## Original desktop screenshot

<a href="../screenshots/images/december-27-bliss95-navi23/b360-rx6600xt-desktop.jpg"><img src="../screenshots/images/december-27-bliss95-navi23/b360-rx6600xt-desktop.jpg" alt="bliss95's reported ASUS B360, Core i5-8400 and RX 6600 XT Golden Gate 26B131 desktop with validation summary and About This Hack" width="760"></a>

*Unmodified screenshot supplied with bliss95's user report. The terminal
validation summary and About This Hack show the reported desktop state;
the image alone does not independently verify every test listed above.*

[Screenshot SHA-256](../screenshots/images/december-27-bliss95-navi23/SHA256SUMS).
