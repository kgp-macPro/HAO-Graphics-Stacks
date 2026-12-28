# Navi 10 candidate controller

Run [build.py](build.py) from the repository root with the owner-supplied
inputs in the [complete guide](../../docs/NAVI10-731F-BUILD.md). It builds
twice into a new private directory outside the source checkout, checks the
complete candidate and never installs/deploys anything.

The other files are internal phases. `verify_candidate.py --work <directory>`
is the separate read-only artifact check. Original Apple and upstream kit
content stays local. [Credits/licence boundaries](../../docs/NAVI10-731F-BUILD.md#credits-and-licences).
