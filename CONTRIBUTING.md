# Contribute a tested graphics stack

Make a PR with a directory `drivers/<gpu-and-build>/`. Include source and a
build script, `README.md` describing the exact HAO adaptation, `manifest.json`
with file hashes and target build, and the original `LICENSE` and `NOTICE.md`.
Attach no Apple-derived binary. Place a built driver in a release only after
its complete third-party licence inventory and source correspondence are
reviewed. A physically tested result should contain:

Use the Radeon VII directory as the manifest example. Set `candidate` for an
HAO-specific build without a physical result, `community-tested` for a
contributor's physical result, or `maintainer-tested` for the HAO-X299
reference machine. Do not copy a previous status to a new source revision.
Run `python3 tools/verify_repo.py` before opening the PR. The same check runs
automatically on GitHub; it does not prove that a GPU works.

- Exact GPU name, PCI vendor/device ID **and revision**, board, CPU, macOS
  version/build, HAO Patcher and Runtime commits, OpenCore version and driver
  source commit.
- The patches and build commands, a SHA-256 of the tested output, and a clear
  inventory of kernel and userspace components. State which files came from
  an Apple installer, without attaching those files.
- Cold boot, display output, Metal render/compute and warm restart observations.
  Record failures and untested features rather than calling them working.
- Redacted logs or screenshots that show the result. Remove serial numbers,
  ROM, MLB, UUID, accounts, addresses, tokens and personal paths.
- Upstream licence and notices. Link upstream releases rather than rehosting
  binaries unless every included component has been reviewed for distribution.

A maintainer checks provenance, compatibility and evidence before adding a
result to [tested](tested/README.md). Qualification is for the exact GPU,
machine and macOS build in the report; it is not a promise for every board.
