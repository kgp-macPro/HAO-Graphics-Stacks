# Sources and license boundaries

The HAO kernel patch is based on [b00t0x/WhateverXe 0.9.0](https://github.com/b00t0x/WhateverXe/tree/6a928354b034fa6f43eafba795d0293a6d8ea37c).
Retain its [BSD notice](WHATEVERXE-LICENSE.txt), vit9696/WhateverGreen/Lilu
notices and individual AppleIntelTGLCompat source notices in local builds.
MacKernelSDK and Lilu retain Acidanthera's licenses. The additive HAO
board-reference patch reuses the already published HAO-X299/Z790 source
adaptations; HAO Patcher and Runtime remain lythka and contributors' work.

Private collection proofs call HAO's pinned Intel KDK preparer from its
staged OCLP support tree, retaining that source and its original notices.
The preparer is supplied by the existing HAO input workflow rather than
copied into this directory. Apple KDK payloads remain local inputs.

[WhateverXe Graphics 0.4.6](https://github.com/b00t0x/WhateverXe-Graphics/releases/tag/v0.4.6)
supplies the Common/Tahoe binary inputs. Its packaging-tools license does not
relicense Apple-derived payloads. Obtain those inputs from the official
release and retain its notices; no payload is included here. The exact
released companion programs are adapted locally because their referenced
compiler-source commit was not available from the examined public repositories.
We do not claim to have rebuilt those unavailable upstream companion sources.

The new HAO compiler-route C source, bounded local adapters, verification,
assembly preparation and documentation were implemented by Codex with KGP.
The changes and their limits are described in the [build guide](../../docs/XE-LP-FAMILY-BUILD.md).
They do not represent an upstream WhateverXe release or a physical Xe result.

NullMoth/Liberator supplied the RenderBox foundation. KGP/Codex's corrected
HAO UI scope is reused with the new PCI guard. proshkin2019's pinned v20
synchronization engine and shader header retain their Kit's **PolyForm
Noncommercial** license and notice. Those upstream sources, embedded shaders,
locally derived sources and compiled helpers remain in private local build
storage. The transformation code here is not a relicensing of those inputs.

No Apple driver/framework, private EFI, serial, credential, Kit source,
embedded shader or generated GPU/helper binary is committed in this directory.
