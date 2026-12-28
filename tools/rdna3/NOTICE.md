# Common RDNA3 source and component notices

Original HAO build/check tools and integration changes are MIT; see
[LICENSE-HAO-MIT.txt](LICENSE-HAO-MIT.txt). That does not relicense upstream code,
generated upstream shader programs, firmware, or Apple inputs.

The combined patch retains the source-file notices and includes these inputs:

- Sunneva N. Mariu / RX4Darwin, v0.5.0 commit
  `46310422da175493ecb1198cc0410781b78334eb`, BSD-3-Clause;
  [original license](UPSTREAM-BSD-3-Clause.txt).
- NullMoth v3.3, `8e5351e1367fa00663312415f3a371cf7aebfa05`, RDNA3 generation,
  IP and firmware groundwork. Its root [PolyForm Noncommercial license and
  required notice](UPSTREAM-NULLMOTH-LICENSE.txt) are retained; the imported
  RDNA3 patch also explicitly identifies its BSD-3-Clause files and original
  RX4Darwin copyright. File-specific notices remain in the patch.
  Required Notice: Copyright (c) 2026 NullMoth Systems (https://nullmothsystems.com).
- Helemen7 / RedNavi, `636ab7dfb266de46fe68107bf225f0190327c887`: the selected
  BSD-3-Clause GC11 clear-state implementation. Its BSD notice, full upstream
  notice and root GPL-3.0 text are retained in the patched source under
  `src/rdna3/upstream-notices`. The root license is not substituted for the
  selected file's explicit BSD notice. Other RedNavi GPL implementations are
  not imported by this targeted adaptation.
- leolivm / Vermilion, `9f138ed265c7c6e2bee3f239e72534fa3d1e7482`: selected
  canonical GPU indirect-buffer address handling; the MIT notice is retained
  under `src/rdna3/upstream-notices`. Its complete driver is not this candidate.
- AMD/Linux GPU tables and display sources at
  `6addb4f385570ebc11c4eb499a4f1c149f313e84`, Mesa/AddrLib at
  `f5cb8ee032adabef599ae892ec4e42d796b84da9`, LLVM 23.1.1, and Acidanthera's
  Lilu/MacKernelSDK retain their original file and component terms.

The six-per-target auxiliary code-object arrays in the source patch were
compiled from RX4Darwin's original `tools/metal/m3/kernels.metal`; native draw
probes derive from its shader source. They are GFX11 programs, not relabelled
GFX12 blobs. Their source and compiler hashes are in the reference reports.
Linux firmware is fetched by the user from the pinned upstream and remains
subject to its AMD license and WHENCE notices; it is not included in this kit.

NullMoth/RenderBox, lythka/HAO and HAO's corrected scoped adaptation retain
their credits. Original Apple cache/framework/resources are supplied locally,
validated and rebuilt locally; no Apple binary is published here.

proshkin2019's v20 synchronization source, embedded copy shader, derived full
source and generated helper remain in the user's local build output, under
the original kit's PolyForm Noncommercial license and notice. This repository
publishes transformations and hash-only evidence. The builder requires and
verifies those original local kit files; it does not redistribute them.

The local output also uses two digest-pinned AIR resources from RX4Darwin's
official v0.6.0 release and its FidelityFX notice. Three GFX11 translators,
kernel, native Metal/runtime, AddrLib, scoped adapter and synchronization helper
are built locally. The guide identifies this hybrid source/resource boundary.

No upstream Tahoe hardware report is presented as a Golden Gate family result.
All HAO Golden Gate RDNA3 hardware tests remain open.
