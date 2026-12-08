# Radeon VII helper provenance

The helper source and binaries in this directory originate from KGP's
HAO-X299 Radeon VII work. RenderBox design was informed by a comparison with
[NullMoth's Liberator](https://github.com/nullmoth/liberator); no Liberator
shader binary is included. This directory does not contain NullMoth or
RX4Darwin driver code, nor Apple driver or framework binaries.

`src/StatusRenderBoxFix.m` was used in the physically tested Maps exception.
The other RenderBox source files and MPSGraph source were copied from the
HAO-X299 local repository. The binary SHA-256 values are pinned in the
manifest. These helpers are made available under this directory's MIT licence;
the HAO runtime and Apple donor inputs retain their original terms.
