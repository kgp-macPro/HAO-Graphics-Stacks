# Credits and provenance

- **[artefvck](https://github.com/artefvck):** the [first user-reported successful
  Ryzen build reaching the desktop in this project](docs/DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md),
  on Ryzen 5 3400G with Navi 23 and Picasso, and the original screenshots.
  Thank you for the hardware investigation and persistence. The announced
  Zen+ workaround is unreviewed; this credits his report, not an accepted
  CPU patch or completed graphics/desktop post-installation.

- **Navi 10 RX 5700 / RX 5700 XT integration:** Apple donor/native components,
  [lythka/HAO](https://github.com/lythka/hao),
  [NullMoth/RenderBox](https://github.com/nullmoth/liberator) and
  [proshkin2019/Full-Sync](https://github.com/proshkin2019) provide the component
  foundations. KGP/Codex implemented the [731f candidate and offline checks](docs/NAVI10-731F-BUILD.md).
  Original licences remain in force; all hardware tests are open.


- **[watchthelight / WTLIntelGfx/XeGfx](https://github.com/watchthelight-labs/WTLIntelGfx):**
  primary driver foundation for the separate [Core Ultra 8086:7d67 / 26B131 candidate](docs/CORE-ULTRA-200S-7D67-BUILD.md).
  FreeBSD/LinuxKPI/i915, Intel, NullMoth's inherited carrier/display work,
  steelbrain/Metal2Vulkan, Mesa/ANV/libdrm, Khronos, LLVM/Rust/MacPorts and NVIDIA
  header authors retain their component credits and licenses. lythka/HAO,
  vit9696/Acidanthera, NullMoth/RenderBox and proshkin2019/Full-Sync retain their
  existing attribution. KGP/Codex implemented this HAO integration, namespaced
  carrier, scoped UI and offline checks. **Exact 26B131 binding retained; all
  hardware tests OPEN.** [License boundaries and source notices](tools/core_ultra/NOTICE.md).


- **Common RDNA3 source and targeted ports:** **[Sunneva N. Mariu/RX4Darwin](https://github.com/RX4Darwin/AMDRadeonRDNA4.kext)** and **[NullMoth](https://github.com/nullmoth/nvidia-macos-driver)** provide the v0.5.0/GEN=3 foundation; **[Helemen7/RedNavi](https://github.com/Helemen7/RedNavi)** supplies selected BSD GC11 clear-state logic and **[leolivm/Vermilion](https://github.com/leolivm/vermilion)** selected canonical queue-address handling. AMD/Linux, Mesa/AddrLib, LLVM, vit9696/Acidanthera, lythka/HAO, NullMoth/RenderBox and proshkin2019/Full-Sync retain their component credits. KGP/Codex implemented the [common HAO source candidate, proof-gated UI integration and offline checks](docs/RDNA3-FAMILY-BUILD.md). Original [notices and licenses](tools/rdna3/NOTICE.md) are retained; all Golden Gate RDNA3 hardware tests remain open.

- **[bliss95](https://www.insanelymac.com/forum/profile/1215226-bliss95/):**
  [user-reported physical Navi 23 success](docs/DECEMBER-27-NAVI23-B360-USER-REPORT.md)
  on ASUS TUF B360 Pro Gaming / Core i5-8400 / RX 6600 XT / Golden Gate
  `26B131`, with the working baseline, validation summary and screenshot.
  Exact installed-reference correspondence and broader hardware qualification
  remain separate. Thank you for contributing this first Navi 23 desktop report. He also supplied the [LuLu 4.6.0 Tahoe-migration activation report](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/DECEMBER-28-LULU-USER-REPORT.md) and screenshot, retained as a separate user report.

- **KGP / HAO-X299:** Radeon VII adaptation, the two HAO helper binaries,
  physical X299 testing and the build-specific documentation in this repo.
  Development, source review and documentation were carried out with **Codex**.
- **[b00t0x and WhateverXe contributors](https://github.com/b00t0x/WhateverXe):**
  WhateverXe 0.9.0, AppleIntelTGLCompat and [WhateverXe Graphics 0.4.6](https://github.com/b00t0x/WhateverXe-Graphics/releases/tag/v0.4.6)
  supply the foundation of the experimental [Iris Xe 9a49 HAO port](docs/IRIS-XE-9A49-BUILD.md)
  and [Tiger Lake 9a40/9a59 and UHD 770 4680/a780 GG2 candidates](docs/XE-LP-FAMILY-BUILD.md).
  Its inherited vit9696/WhateverGreen/Lilu/MacKernelSDK attribution and source
  licenses are retained. KGP/Codex implemented the separate exact-OS/device
  kernel contract, local compiler/Metal/VA adapters, independent verification
  and HAO recipe preparation. No physical Xe success is attributed to this
  offline integration. GG2 retains the upstream TGLGT2 and ADLSSmall
  firmware/display/resource paths and adds the HAO native-kernel contract,
  exact owner/driver-start guards, local ABI integration and independent UI
  guards. [Original notices](tools/iris_xe/NOTICE.md) · [GG2 notices and limits](tools/xe_family/NOTICE.md).
- **lythka and HAO contributors:** [HAO Patcher](https://github.com/lythka/hao-patcher)
  and [HAO Runtime](https://github.com/lythka/hao-runtime), the translation
  foundation used by the X299 project. The Intel build route pins
  [HAO's HD 4000 profile and common Metal repair source](https://github.com/lythka/hao/tree/b3367205d7244fb4289a186cb487fea3f3a40235)
  where applicable, alongside family-specific OCLP selections.
  His physical MacBookPro9,2 result belongs to that upstream implementation.
  Their code is not relicensed here.
- **[StefanAlMare](https://github.com/StefanAlMare):** His
  [MacBookPro9,1 Golden Gate record](https://github.com/StefanAlMare/GoldenGate-HAO)
  is an independent desktop and hardware reference for the Intel guides.
  His Finder/IconServices, Dock/SkyLight, Foundation and APFS work informed
  the separate [X299 adaptations](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/PROVENANCE.md).
  The new Intel GPU family outputs do not copy his binaries.
- **[dogansan](https://github.com/dogansan):** Contributed the
  [RX 6800 XT OpenCL and MPSGraph source and hashes](https://github.com/kgp-macPro/HAO-Graphics-Stacks/pull/1)
  and physically tested that Z790 graphics configuration, including a
  [reported boot of the later ring-sync trial](evidence/navi21-z790-ringsync-physical-26b131.json).
  He subsequently [reported flicker-free SDR with the December 24 full-sync
  adaptation](docs/DECEMBER-24-RX6800XT-SDR.md), retaining a reported Metal score
  of 133,000. His follow-up supplies the matching 12/12 installed hashes,
  native/fallback and strict-signature checks, and WindowServer activation
  output. HDR cursor artifacts remain open.
- **[galisrule](https://www.insanelymac.com/forum/profile/848298-galisrule/):** Physical RX 6900 XT / Z370 verification of the
  shared MPSGraph and OpenCL fixes and the [later full-sync SDR result](docs/RX6900XT-FULL-SYNC-RESULT.md),
  including readbacks, benchmark outcomes, retained scoped RenderBox and
  the remaining responsiveness finding. HDR remains untested.
- **[mnfesq](https://www.insanelymac.com/forum/profile/270804-mnfesq/):** Kaby/UHD 630
  build-reproducibility reports, preserved manifests and the signature-allocation
  observation that enabled the [exact offline reproduction and recovery](docs/INTEL-BUILD-REPRODUCIBILITY.md#recover-the-reproduced-signature-reservation-variant).
  His Tahoe `25G5511c` completion report now confirms all four offline stages,
  with unchanged final role/Full-Sync reference hashes. His workflow reconstruction
  established the original X299 image baseline; new-image/KC and physical ZBook
  tests remain pending.
- **[proshkin2019](https://github.com/proshkin2019):** Published the
  [dual-surface ring-sync source](https://github.com/nullmoth/liberator/issues/88#issuecomment-7957288840)
  used in local HAO trials. Derived source and helpers retain his Kit's
  PolyForm Noncommercial terms and remain in local build storage.
  His [v20 Metal/ring-sync package](https://github.com/nullmoth/liberator/issues/88#issuecomment-8030911703)
  supplied the synchronization mechanisms combined in the HAO adaptation
  that produced the first flicker-free transparent-Glass Radeon VII/X299
  result on December 24. This combines queue, SDR/HDR ring tracking,
  commit-time Managed notifications and completed waiting; the v20 Metal
  source itself is byte-identical to the earlier Kit. KGP performed the
  physical tests; Codex assisted the HAO adaptation, build integration and
  verification. [Physical record and video](docs/CHRISTMAS-METAL-SYNC.md).
- **NullMoth Systems:** [Liberator](https://github.com/nullmoth/liberator)
  informed the RenderBox comparison. NullMoth's
  [Navi 22/24 and RDNA 3 work](https://github.com/nullmoth/nvidia-macos-driver)
  supplies separate Navi 22/24 research and the generation/IP/firmware basis
  of the [offline common RDNA3 source candidate](docs/RDNA3-FAMILY-BUILD.md).
  Its original file-specific notices, root license and required notice are
  retained. There is no inherited HAO hardware result.
- **[Jeremy Legendre / TCCPlus](https://github.com/jslegendre/tccplus), Dortania and [NullMoth / Liberator](https://github.com/nullmoth/liberator):** the TCC.framework technique, missing-prompt configuration reference and reviewed RuntimeCheck source informed the separately published [X299 camera/audio permission repair](docs/APP-DEVICE-PERMISSIONS.md). Its exact source, scope and physical evidence are maintained in HAO-X299; no permission helper binary is packaged in this graphics library.
- **[Sunneva N. Mariu / RX4Darwin contributors](https://github.com/RX4Darwin/AMDRadeonRDNA4):**
  pinned v0.6.0 provides the common Navi 44/Navi 48 kernel, native Metal,
  runtime, display, firmware integration and compiler route for the
  [RDNA4 HAO source candidate](docs/RDNA4-FAMILY-BUILD.md). Its BSD-3-Clause
  notice and dependency licenses are retained. The hybrid build explicitly
  identifies reused release components. KGP/Codex implemented HAO native
  PCI/KPI repairs, strict activation guards, corrected scoped RenderBox and
  native RDNA4 Full-Sync, builders and offline verification. NullMoth/Liberator,
  proshkin2019, lythka/HAO and Acidanthera retain their component attribution.
  All Golden Gate RDNA4 hardware results are still open. The older v0.5.0 pin
  is the separate [common RDNA3 candidate](docs/RDNA3-FAMILY-BUILD.md) base,
  not the RDNA4 base.

Apple driver and framework inputs are obtained by each user from their own
matching macOS installation. No Apple graphics binaries are included here.

GitHub's **Contributors** panel lists commit authors automatically. It is not
the full provenance or credits list; use this page for the latter.
