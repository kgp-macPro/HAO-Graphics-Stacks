# Navi 10 RX 5700 / RX 5700 XT — `1002:731f`

**Golden Gate 27.2.1 / `26B131`: complete offline test candidate with Scoped
RenderBox and final Full-Sync. All hardware tests OPEN.**

The [complete build and verification guide](../docs/NAVI10-731F-BUILD.md)
builds the matching X6000 userspace, original Navi 10 kernel personalities,
HAO extensions role, PCI-guarded scoped RenderBox and GFX10 Full-Sync from
owner-supplied Tahoe `25G342`/native `26B131` inputs. Two independent builds
match; strict signatures, complete manifests, 47 PCI guard cases and actual
off-scope helper loads pass. The [hash-only evidence](../evidence/navi10-731f-26b131.json)
records the scope and new candidate identities.

Only effective **`1002:731f`** is mapped here. The original donor accelerator,
controller and hardware-service plists already match it; no PCI edit or new
kernel source port is required. This is not a family-wide claim for every
retail card or another Navi ID.

No accelerated boot, native kernel-collection link, visible flicker fix,
SDR/HDR, media, sleep/wake, OpenCL or MPSGraph hardware result is established.
Board-specific image/collection/EFI integration remains separate; existing
packages and reference hashes are unchanged. No Apple binary is distributed.

[Build now](../docs/NAVI10-731F-BUILD.md#2-build-the-complete-candidate-twice)
· [Installation routes](../docs/FRESH-BUILD-AND-SNAPSHOT-ROUTES.md)
· [Credits](../docs/NAVI10-731F-BUILD.md#credits-and-licences)
