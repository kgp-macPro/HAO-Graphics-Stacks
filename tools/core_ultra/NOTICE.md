# Core Ultra candidate: attribution and license boundaries

This is a source/build integration, not an independently authored replacement
for the upstream driver. Original notices and per-file licenses remain in force.
Exact revisions and source URLs are in [sources.json](sources.json).

- **watchthelight / watchthelight-labs, WTLIntelGfx/XeGfx:** primary kernel,
  userspace and build foundation. Core shim and XeGfxIntelFB are BSD-2-Clause.
  The [upstream NOTICE](https://github.com/watchthelight-labs/WTLIntelGfx/blob/ae3cc3e12f421e47b1c6edc77875bbd8aadf2b0f/NOTICE)
  records each folder's terms.
- **FreeBSD, drm-kmod, LinuxKPI, Linux DRM/i915 and Intel contributors:**
  retained MIT/BSD code and headers. The build's source/header license gate
  reports no GPL-only dependency; this is a build check, not a relicensing.
  Intel GuC firmware remains under its original linux-firmware license and is
  fetched separately with its notice.
- **NullMoth Systems and WTL contributors:** Metal carrier, accelerator, AGDC,
  optional NMIntelFB and Darwin userspace adaptations retain **PolyForm
  Noncommercial 1.0.0** where specified upstream. The HAO namespacing does not
  remove these restrictions or imply commercial permission.
- **steelbrain/Metal2Vulkan and its contributors:** the AIR-to-SPIR-V translator
  retained in WTLIntelGfx is **LGPL-3.0**. Its complete corresponding source is
  fetched at the pinned WTL revision; generated packages retain its notices.
- **Mesa/ANV, libdrm, Khronos Vulkan/SPIR-V/glslang, LLVM and Rust contributors:**
  their individual MIT/BSD/Apache/LLVM-exception and other retained terms apply.
  MacPorts distributes the separately verified build tools; those tools are
  not installed into the operating system by this builder.
- **NVIDIA open-gpu-kernel-modules:** MIT headers supply the inherited
  accelerator's type definitions; this route does not build an NVIDIA GPU driver.
- **lythka/HAO, NullMoth/RenderBox, vit9696/Acidanthera and proshkin2019:**
  foundation, original RenderBox corrections, inherited platform work and v20
  Metal/ring synchronization sources. Full-Sync derivation keeps the locally
  supplied Kit's PolyForm license and notices. No Kit shader is republished here.
- **KGP/Codex:** 26B131/7d67 activation contracts, separate HAOWTL namespace,
  closed runtime packaging, scoped integration, public build recipes and offline
  tests. Original HAO-only integration files use [MIT](LICENSE-HAO-MIT.txt);
  patches to upstream files retain the affected source's original terms.

The local package preserves upstream licenses outside its install payload.
Apple frameworks, kernels, providers, SDKs and tools are user-supplied local
inputs and are not redistributed. All physical GPU/display results remain OPEN.
