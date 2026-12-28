# Original sources and their terms

The root [MIT licence](LICENSE) covers documentation and original code written
for this support repository, including our original Radeon VII helper binaries
identified in their own directory. It does not relicense upstream drivers,
firmware, Apple components or the HAO runtime. A PR that imports third-party
code must keep its original licence and all required notices in that driver
directory. Different licences may coexist here; one blanket licence cannot
replace them.

| Source | Exact input currently reviewed | Licence/handling |
| --- | --- | --- |
| [WhateverXe 0.9.0](https://github.com/b00t0x/WhateverXe/releases/tag/0.9.0) and [Graphics 0.4.6](https://github.com/b00t0x/WhateverXe-Graphics/releases/tag/v0.4.6) by b00t0x and contributors | WEX source6a928354b034fa6f43eafba795d0293a6d8ea37c; exact released Common/Tahoe Graphics package in the [Xe 9a49 guide](docs/IRIS-XE-9A49-BUILD.md). | WEX BSD and individual Compat notices retained; Apple-derived Graphics inputs and locally adapted binaries remain private. Packaging-tools licenses do not relicense those payloads. [Full source boundaries](tools/iris_xe/NOTICE.md). |
| [HAO Patcher](https://github.com/lythka/hao-patcher) and [HAO Runtime](https://github.com/lythka/hao-runtime) by lythka and contributors | HAO-X299 documents its own pinned revisions; the [HD 4000 source](https://github.com/lythka/hao/tree/b3367205d7244fb4289a186cb487fea3f3a40235) is pinned at `b3367205d7244fb4289a186cb487fea3f3a40235`. | Original HAO code is MIT. Apple and OCLP driver inputs keep their own terms; no HD 4000 binary is copied here. |
| [proshkin2019's Liberator Community Kit](https://github.com/nullmoth/liberator/issues/88#issuecomment-7957288840) | The ring-sync build pins the downloaded Kit ZIP at SHA-256 `9435046bc7a58896e4d36b0714c7e827361301282b56ff7cba39aec9b3f96e0f` and checks its source, header and licence hashes. | PolyForm Noncommercial 1.0.0. Kit source, embedded shader, derived source and helper binaries stay in local build storage with the original licence and notice; only our stagers and hash-only evidence are published here. |
| [NullMoth driver source](https://github.com/nullmoth/nvidia-macos-driver/tree/v3.3) by NullMoth Systems | v3.3, commit `8e5351e1367fa00663312415f3a371cf7aebfa05` | Its relevant `package/` source is under [PolyForm Noncommercial 1.0.0](https://github.com/nullmoth/nvidia-macos-driver/blob/v3.3/LICENSE). Noncommercial redistribution is permitted by that licence if its terms and required notice travel with the copy. The common RDNA3 patch retains original file-specific notices and its root license/required notice; [component boundaries](tools/rdna3/NOTICE.md) separate local synchronization/Apple outputs. Navi 22/24 remains separate research. |
| Common RDNA3 source candidate base: [RX4Darwin AMDRadeonRDNA4](https://github.com/RX4Darwin/AMDRadeonRDNA4.kext/tree/v0.5.0) by its contributors | v0.5.0, commit `46310422da175493ecb1198cc0410781b78334eb` | The [driver repository licence](https://github.com/RX4Darwin/AMDRadeonRDNA4.kext/blob/v0.5.0/LICENSE) is BSD-3-Clause and permits source and binary redistribution with the required copyright, licence and disclaimer. Dependencies and firmware have [separate notices](https://github.com/RX4Darwin/AMDRadeonRDNA4.kext/blob/v0.5.0/docs/licenses.md) that must travel with a built package. The [common RDNA3 source patch and tools](tools/rdna3/README.md) retain these notices; generated payloads stay local. |
| [Sunneva N. Mariu / RX4Darwin AMDRadeonRDNA4 v0.6.0](https://github.com/RX4Darwin/AMDRadeonRDNA4/tree/9b20d0f5b663a4a4289957cc9f3b9eda45f700d9) | Common HAO RDNA4 candidate; exact commit `9b20d0f5b663a4a4289957cc9f3b9eda45f700d9`, release ZIP and dependency hashes in the [guide](docs/RDNA4-FAMILY-BUILD.md). | The [BSD-3-Clause text](tools/rdna4/UPSTREAM-LICENSE.txt) travels with our source patch. The [full component/source handling notice](tools/rdna4/NOTICE.md) separates local Apple and v20 outputs, original MIT tools, firmware and reused release inputs. Source/build instructions and hash-only evidence are public; no generated RDNA4 binary package or physical HAO result is claimed. |
| Apple Tahoe `25G342` donor | Locally obtained installer, SHA-256 `3d9551b7a18c1fa2f86e7002a132ec3db34d7915fa842cb1e890480b51be4ef3` | Apple-proprietary input. No Apple kext, cache, driver bundle or modified Apple binary is hosted here. |

An HAO-specific future release should list each included file, origin, exact
version, hash and applicable notice. A single repository licence cannot cover
unrelated third-party and Apple components.

## Direct packaging versus linking

We may host a **candidate source package** from NullMoth or RX4Darwin without
claiming a physical HAO test, provided its own licence and all applicable
third-party notices are included. A prebuilt driver requires a file-by-file
inventory of incorporated code and firmware, exact source revision, build
recipe, SHA-256 and the corresponding licence texts. Do not copy an upstream
release archive merely because the top-level source licence allows it.

Candidate means *available to experimenters*, not *working on Golden Gate*.
Only a report from a user with the exact GPU and macOS build can advance a
candidate to a physically tested entry. Apple driver binaries and modified
Apple bundles remain local donor inputs, not repository assets.
