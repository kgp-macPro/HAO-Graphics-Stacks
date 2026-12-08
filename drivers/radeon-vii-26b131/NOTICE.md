# Radeon VII helper provenance

The helper source and binaries in this directory originate from KGP's
HAO-X299 Radeon VII work. RenderBox design was informed by a comparison with
[NullMoth's Liberator](https://github.com/nullmoth/liberator); no Liberator
shader binary is included. This directory does not contain NullMoth or
RX4Darwin driver code, nor Apple driver or framework binaries.

`src/StatusRenderBoxFix.m` was used in the physically tested Maps exception.
The destination-read and Weather ASTC sources were copied from the corresponding
HAO-X299 local build, as was the MPSGraph source. All source and physical binary
SHA-256 values are pinned in the manifest. An offline build from this source
matched the physical binaries' exported symbols and linked system libraries;
its byte hashes differ with the build and signing environment. These helpers
are made available under this directory's MIT licence;
the HAO runtime and Apple donor inputs retain their original terms.
