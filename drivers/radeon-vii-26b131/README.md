# Radeon VII helpers for HAO Golden Gate 26B131

**Physical result:** ASUS WS X299 Sage/10G, Radeon VII `1002:66af`, macOS
Golden Gate 27.2.1 (`26B131`). The shaderless Maps snapshot and MPSGraph
compatibility helper were tested on this machine. This is a package of **HAO
helpers**, not a complete AMD graphics driver. Apple's local Vega 20 driver,
Metal components and matching system files are still required; see the
[stack guide](../../stacks/RADEON-VII.md).

| File | Purpose | SHA-256 of physically used binary |
| --- | --- | --- |
| `bin/rbfix.dylib` | RenderBox destination reads, widgets and dynamic icons; skips Maps | `6c3278682b8430b51b3feaa35474c77c4a19c1209ec3d33b2975c464d00591cb` |
| `bin/libHAOMPSGraphHeap.dylib` | Radeon VII MPSGraph heap placement correction | `ca0694b05de412fe560bc000b76ace1e9996b4e2f21af01cfe28078df4191a6d` |

The associated source is under [`src/`](src). `StatusRenderBoxFix.m` is the
physical Maps exception. `DestinationRead.*`, `RenderBoxSpecialization.inc`
and `ShaderDestinations.inc` are from HAO-X299's RenderBox adapter.
`mpsgraph-heap.m` is from HAO-X299's MPSGraph builder. See the [build
instructions](build.sh) for an **offline compile only**. Building these
helpers does not install or activate them. Compiler and signing differences
may change a binary hash even with identical source.

The installed RenderBox image and modified Apple Metal driver are deliberately
absent. Reconstruct them locally from the pinned HAO-X299 builders and your
own matching Apple installation. The tested `rbfix.dylib` is only one part of
that overlay. Do not copy it into a live system on its own. No Liberator shader
is included; our physical test removed it after lag and no flicker improvement.

The binaries are staged here for private review. Before a public release,
verify the complete compile provenance, source correspondence and the licence
of every included file. See [NOTICE](NOTICE.md) and [manifest](manifest.json).
