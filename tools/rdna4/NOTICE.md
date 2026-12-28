# Sources and licenses

The upstream patch applies to [Sunneva N. Mariu / RX4Darwin AMDRadeonRDNA4
v0.6.0](https://github.com/RX4Darwin/AMDRadeonRDNA4/tree/9b20d0f5b663a4a4289957cc9f3b9eda45f700d9).
Its complete BSD-3-Clause notice is retained as [UPSTREAM-LICENSE.txt](UPSTREAM-LICENSE.txt).
The HAO-specific source additions and tooling use [LICENSE-HAO-MIT.txt](LICENSE-HAO-MIT.txt).
These notices do not relicense upstream components, firmware or Apple inputs.

The hybrid build recompiles the kernel, runtime, native Metal bundle,
VideoToolbox plug-in, helpers and rdna4.metallib. LLVM air2amdgpu, Mesa RADV,
Anti-Lag and fsr3.metallib are reused from the exact digest-verified upstream
release. Both AMD firmware sets are compiled from the pinned linux-firmware
input. Retain all [upstream component notices](https://github.com/RX4Darwin/AMDRadeonRDNA4/blob/9b20d0f5b663a4a4289957cc9f3b9eda45f700d9/docs/licenses.md),
including Lilu, MacKernelSDK, AMD firmware/amdgpu, Mesa/Navi48, LLVM,
Microsoft tessellator and FidelityFX. The builder carries the matching
release notices into its local payload; no release archive is mirrored here.

lythka/HAO supplies the Golden Gate assembly/extraction foundation;
vit9696/Acidanthera Lilu and MacKernelSDK supply the plugin/kernel foundation.
NullMoth/Liberator supplied the RenderBox work from which the HAO UI-scoped
adaptation developed. Our corrected status/widget/FileProvider profile is
pinned from HAO-X299. proshkin2019's v20 synchronization work supplies the
queue/ring/Managed/completion mechanisms and copy shader; its original
PolyForm Noncommercial license and notice are retained in the local derived
source. That source, shader and helper remain local.

This publication contains the original guard/class-mapping/activation
adaptation, builders, tests, exact upstream patch and hash-only evidence.
The Apple RenderBox framework, native shaders, extracted caches and generated
overlays are obtained/built locally and are not distributed. No HAO RDNA4
physical result or upstream endorsement is implied. KGP/Codex performed the
HAO integration, offline builds and verification; hardware tests remain open.
