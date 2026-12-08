# Updating a graphics stack

This repository releases **HAO-compatible work**, not copies of upstream
archives. The exact upstream inputs are pinned in [`upstreams.json`](upstreams.json).

## Routine source or documentation update

1. Make one PR for one card family or one documentation correction.
2. Update the source pin and provenance where an upstream version changes.
   Keep the old result and its build-specific evidence; do not silently relabel
   a previous physical test as covering the new version.
3. Run `python3 tools/verify_repo.py`. The same check runs in GitHub Actions.
4. Have a maintainer review the HAO changes and the licence inventory. Merge
   after review. No GitHub Release is needed for documentation or an untested
   source update.

## New or changed binary

1. Submit source, a build script and a manifest for one exact GPU/macOS build.
   Record all kernel and userspace inputs, their origins and hashes. Apple
   binaries remain owner-supplied local inputs.
2. Attach a redacted physical test report. `community-tested` identifies a
   contributor's machine; `maintainer-tested` identifies the HAO-X299 reference
   machine. The status never implies all boards of the family work.
3. Review every distributed component's licence and notice, then reproduce
   the binary build and verify hashes. Do not copy upstream release zips without
   this inventory.
4. Tag and create **one release for that usable package revision**, naming the
   card/build and changes from its prior package. Attach binaries and a
   checksum list. Source and full build instructions stay in Git.

One repository supports many cards. Releases are per usable package revision,
not per PR, documentation edit or upstream commit. A later card may need its
own release while the Radeon VII package stays unchanged.
