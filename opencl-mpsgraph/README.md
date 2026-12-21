# Z790 RX 6800 XT OpenCL and MPSGraph source

Dogansan contributed the sanitized [RX 6800 XT MPSGraph source](mpsgraph-heap-rx6800xt.m),
[OpenCL 24-file reference manifest](rx6800xt-opencl-manifest.json),
[MPSGraph bundle reference manifest](rx6800xt-mpsgraph-manifest.json), and
[offline build functions](reproduce_rx6800xt_opencl_mpsgraph.py) in
[PR #1](https://github.com/kgp-macPro/HAO-Graphics-Stacks/pull/1).
His physical test used Golden Gate `26B131` on a Z790 with an RX 6800 XT
(`1002:73bf`). The helper checks the **exact** Metal name
`AMD Radeon RX 6800 XT`, the X6000/GFX10 device class and exact MPSGraph
caller addresses and image UUID. These files contain no Apple or licensed
third-party binaries. The [qualification report](../evidence/navi21-z790-qualification-20261219.md)
records his physical Metal and OpenCL result and the unresolved Finder/Dock
flicker separately.

The Python builder has an executable `--component` interface and verifies
outputs against the corresponding physical reference manifest. With this
repository's checked `25G342` OpenCL inputs, the 24-file OpenCL build
matched **24/24**. Dogansan's complete patch/sign block, saved pre-patch
driver SHA-256 `912234c98c4414295ae029deb4ae0c45cbe4bca9b999ae50dff9a6da2c80b633`
and UUID `63247B66-C557-489F-E270-693E77CBFB56`, and installed driver
SHA-256 `3345adf37b0321b22c1a1d32d9e6a8ab602eca0239eb263cf6d5a5fb0b227e6e`
and UUID `028D05D7-FE5D-5A60-B8B1-D1F5BBEB197B` establish the provenance
of his physical MPSGraph patch. The weak load command was inserted without
stripping the existing signature, followed by ad-hoc signing of helper,
driver and bundle on `26B131`.

A local byte-for-byte replay against his physical hash matched 10/11 files
because its input driver had a different ad-hoc signature. That replay is
not a requirement for users: the [shared Navi 21 builder](../tools/stage_shared_navi21_compute.py)
extracts the checked unsigned Tahoe driver from the owner's cache, builds
the complete 11-file bundle, signs it locally, verifies its dependency and
signature, and writes a matching manifest. It requires no file from
dogansan's backup. The resulting shared helper has a different GPU guard
from his original physically tested RX 6800 XT helper. Dogansan has now
physically tested the exact 11-file shared output on his RX 6800 XT:
Metal readback and all 11 Geekbench 7 Metal workloads passed. UI rendering
artifacts remained. Other Navi 21 IDs still need physical tests.

For `73af` and `73a5`, and for RX 6800/6900/6950 testers generally, the
[optional shared Navi 21 OpenCL/MPSGraph trial](../docs/NAVI21-COMPUTE-TRIAL.md)
uses a separate PCI-guarded MPSGraph helper and makes no physical success
claim. The RX 6800 XT reference helper and its hashes must not be copied to
another card. Radeon VII has a separate X5000/GFX9 implementation in
[HAO-X299](https://github.com/kgp-macPro/HAO-X299/tree/main/tools/mpsgraph-heap).
