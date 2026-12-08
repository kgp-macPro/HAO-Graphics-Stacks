# RDNA 3: RX 7000 series

**Status:** experimental upstream source; no physical HAO Golden Gate
`26B131` test yet.

RX 7700 XT and RX 7800 XT are Navi 32 / `gfx1101` candidates. NullMoth's
pinned port lists their PCI identifiers (`1002:747e`, distinguished by
PCI revisions) and the GC 11.0.3 firmware family, but its own notes say the
Vulkan path still lacks a Navi 32 device table. Listing them here is not a
claim of a booting desktop or a working Metal stack.

The starting point is NullMoth v3.3
[`package/rdna3`](https://github.com/nullmoth/nvidia-macos-driver/tree/v3.3/package/rdna3),
commit `8e5351e1367fa00663312415f3a371cf7aebfa05`. Its
[`build_rdna3.sh`](https://github.com/nullmoth/nvidia-macos-driver/blob/v3.3/package/rdna3/build_rdna3.sh)
checks out [RX4Darwin](https://github.com/RX4Darwin/AMDRadeonRDNA4.kext)
at `46310422da175493ecb1198cc0410781b78334eb`, applies the RDNA 3 port
patch and builds with `make kext GEN=3`. The default upstream path is read-only
on a card. See [upstream RDNA 3 bring-up notes](https://github.com/nullmoth/nvidia-macos-driver/blob/v3.3/docs/RDNA3.md).

The NullMoth port uses [PolyForm Noncommercial 1.0.0](https://github.com/nullmoth/nvidia-macos-driver/blob/v3.3/LICENSE);
RX4Darwin source has [BSD-3-Clause](https://github.com/RX4Darwin/AMDRadeonRDNA4.kext/blob/v0.5.0/LICENSE).
Keep both notices. A qualified Golden Gate package needs the built kext,
matching userspace components where required, a target-build review and a
physical card report via [PR](../CONTRIBUTING.md).
