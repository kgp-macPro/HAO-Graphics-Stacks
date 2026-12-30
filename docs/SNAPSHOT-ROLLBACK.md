# Native snapshot deployment and rollback

The supported post-install route now uses the repository's
[`snapshot.py`](../tools/snapshots/snapshot.py) with **`--check`, `--deploy`
and `--rollback`**. It uses the earlier X299 mechanism:
`bless --folder MNT/System/Library/CoreServices --bootefi --snapshot UUID`.
The identical helper is included in HAO-X299 and HAO Graphics Stacks.

It preserves a **fixed, explicitly recorded stable snapshot**. Deployment
stages the userspace overlay on the backing System volume, creates and checks
a separate candidate snapshot, restores the backing files, then selects the
candidate by UUID. Rollback selects the original stable UUID; it does not
create a replacement snapshot or use `apfs_systemsnapshot -r`.

## 1. Build and verify the graphics overlay

Follow the exact GPU/RenderBox/compute source guide first. Its pinned donors,
input hashes, strict signature checks and hardware prerequisites still apply.
Keep the generated Apple-derived files and snapshot state local. This helper
supports System-side userspace overlays only; it refuses `.kext`, EFI,
KernelCollection, booter, dyld and cryptex writes. Kernel roles and board EFI
still belong in the family-specific fresh-build/BootKC workflow.

For HAO-X299, set `snapshot` to the helper in the X299 checkout. In the
Graphics Stacks guides, use the identical copy in that checkout:

```sh
py=/usr/local/lib/hao/python/bin/python3.12
hao=/absolute/path/to/the/pinned/hao-patcher
snapshot=/absolute/path/to/HAO-X299/tools/snapshots/snapshot.py
# Or: snapshot=/absolute/path/to/HAO-Graphics-Stacks/tools/snapshots/snapshot.py
overlay=/absolute/path/to/the/verified/local/overlay
state=/absolute/path/to/a/new/local/snapshot-state
```

Use a new state directory for each trial. Keep it with your build records
and real backup; it contains the immutable target/fallback plan, hashes,
transaction journal and deployment/rollback receipts. Do not commit generated
Apple files, backups or state to GitHub.

## 2. Identify the stable fallback on your machine

```sh
diskutil info /
diskutil apfs listSnapshots /
```

Choose a snapshot you have actually booted and verified. For a ring-sync
trial it must already contain the working GPU role, compute fixes and scoped
RenderBox intended as the baseline. Do not automatically choose a diagnostic
snapshot. Record its **Snapshot UUID**, XID and name, plus the System/Data
volume group. The UUID-shaped suffix in `com.apple.bless.…` is **not** the
Snapshot UUID. Never copy the owner's X299 UUID/XID to another installation.

```sh
fallback_uuid="REPLACE_WITH_YOUR_STABLE_SNAPSHOT_UUID"
fallback_xid=REPLACE_WITH_YOUR_STABLE_XID
```

These placeholders intentionally fail until replaced. Keep a working
maintenance/recovery boot and an independent backup. The helper verifies
snapshot presence, content and identity; it cannot establish that an
untested snapshot is a healthy hardware baseline or guarantee APFS retention.

## 3. Check and bind the transaction

Run this on the intended booted Golden Gate system. The check needs root to
mount and inspect the stable snapshot read-only. It writes the local state
and receipt, but changes neither System payload files nor boot selection:

```sh
sudo "$py" -I -B "$snapshot" --check --hao "$hao" \
  --overlay "$overlay" --state "$state" \
  --fallback-uuid "$fallback_uuid" --fallback-xid "$fallback_xid" \
  --expected-build 26B131
```

The check binds the System/container/group UUIDs and the exact local overlay
manifest/payloads. It compares the stable snapshot, running system and backing
volume in the protected scope, allowing differences only at planned overlay
paths. By default the scope covers the **entire Extensions directory,
KernelCollections, HAO interface files, RenderBox, dyld, SystemVersion and
affected signed bundles/frameworks**. It also records the target Preboot
boot files and collection hashes. Add `--preserve-dir System/…` for another
System-side component that must be included in the comparison.

Verify the reported file plan against the source guide: for example three
Metal-bundle writes, four RenderBox update paths, five first-install RenderBox
paths, or the complete 11-file/24-file compute manifest accounted for as writes
or already current. No unrelated path is acceptable. A failed baseline,
signature, identity or scope check must be investigated rather than forced.

After the state exists, omit the setup arguments when repeating the check:

```sh
sudo "$py" -I -B "$snapshot" --check --state "$state"
```

Existing SIP/authenticated-root prerequisites must already permit this HAO
workflow. The helper does not edit SIP, AMFI, authenticated-root, OpenCore,
EFI or BootKC settings. It does not weaken a signature check to make a plan
pass.

### A second snapshot on top of a verified native deployment

After booting and testing a candidate, it may become the stable fallback for
the next stage (for example MPSGraph, then OpenCL, then ring-sync). Native
deployment restores the backing volume, so it may not contain the previous
candidate's additions. Keep the previous state and generated source overlays.
For the **first check of the next stage**, add
`--inherit-state /absolute/path/to/the/previous-successful-snapshot-state`
alongside the new overlay, new state and new fallback arguments.

The recorded candidate in that state must be the new fallback UUID. The helper
checks inherited files against that fallback, carries them into the next
candidate and gives the new overlay precedence at overlapping paths. Thus a
new ring-sync driver cannot be overwritten by the older MPSGraph driver.
Inherited unchanged files appear as already current in the fallback plan;
they can require additional backing-volume staging writes. Every such path
is bound to the retained manifests and checked again in the candidate.
The new state also retains that input chain for later stages. Do not copy
`--inherit-state` when the selected fallback is a different snapshot.

## 4. Deploy the checked overlay

```sh
sudo "$py" -I -B "$snapshot" --deploy --state "$state"
```

Before writing the payload, the helper confirms that native `bless` can
select the stable UUID. It uses HAO's **filesystem journal on the explicitly
mounted volume**, not HAO's live snapshot backend. It creates a separate
snapshot, restores the backing files and attributes, mounts the candidate
read-only, checks planned hashes/attributes and strict signatures, and checks
unchanged Preboot hashes. Only then is the new candidate selected by UUID.
On a staging/verification failure it attempts to leave the stable UUID
selected. Stop and retain the output on any error.

The final line gives the new candidate UUID/XID and fixed fallback. Preserve
`plan.json`, `deployed.json` and the journal in `$state`. Then verify selection:

```sh
diskutil apfs listSnapshots /
```

Save open work and finish any assistant/tool work **before** restarting. No
helper action restarts the computer automatically.

## 5. Verify the booted candidate and test the GPU

```sh
"$py" -I -B "$snapshot" --verify --state "$state"
diskutil info /
```

The running UUID, recorded inventory, signatures and stable fallback must
match. Run the source guide's exact installed output checker as well, then
Metal render/compute readback, MPSGraph/OpenCL where applicable, display,
Finder/Dock/widgets, transparency and repeated-open/reboot/uptime tests. A
snapshot deployment or signature PASS is not a GPU hardware result.

## 6. Roll back to the same stable snapshot

```sh
sudo "$py" -I -B "$snapshot" --rollback --state "$state"
```

This action verifies the recorded System/container/group and the unchanged
stable snapshot content, then selects **that same UUID/XID** with native
`bless`. It does not create a new snapshot, restore overlay files, delete
snapshots or need the HAO checkout/generated overlay still to be present.
It can resolve the recorded target volume from a compatible Intel maintenance
system; preserve the state where that system can read it. Its existing HAO
write/selection prerequisites must still be satisfied.

Check `diskutil apfs listSnapshots` on the target and the final PASS before
rebooting. After the stable system boots:

```sh
"$py" -I -B "$snapshot" --verify --which fallback --state "$state"
```

This is a **System snapshot** rollback. It does not undo Data-volume app,
account or preference changes. It also leaves the checked backing volume
unchanged; that volume's bytes are not the booted snapshot. A later deployment
uses a new state and rechecks the backing scope.

## Existing HAO live-patch installations

The published GPU/RenderBox output hashes and earlier physical reports remain
valid. If a trial was installed with `hao patch --live`, retain its historical
record and backup. To use native rollback, keep that trial's exact overlay,
choose its verified stable fallback and run this helper's `--check` followed
by `--rollback`. Differences at that overlay's planned paths are permitted;
unrelated backing/input differences stop the check. **Do not redeploy a
working trial just to obtain native rollback.** For an already installed
ring-sync trial, use its retained three-file overlay and the verified
pre-ring-sync snapshot:

```sh
py=/usr/local/lib/hao/python/bin/python3.12
hao=/absolute/path/to/the/pinned/hao-patcher
snapshot=/absolute/path/to/HAO-Graphics-Stacks/tools/snapshots/snapshot.py
overlay=/absolute/path/to/the/exact-retained-ring-sync-output/overlay
state=/absolute/path/to/a/new/native-rollback-state
fallback_uuid="REPLACE_WITH_YOUR_PRE_RING_SYNC_SNAPSHOT_UUID"
fallback_xid=REPLACE_WITH_YOUR_PRE_RING_SYNC_XID
sudo "$py" -I -B "$snapshot" --check --hao "$hao" \
  --overlay "$overlay" --state "$state" \
  --fallback-uuid "$fallback_uuid" --fallback-xid "$fallback_xid" \
  --preserve-dir System/Library/Frameworks/OpenCL.framework \
  --preserve-dir System/Library/Frameworks/OpenGL.framework \
  --preserve-dir System/Library/LaunchAgents
```

This check changes no boot selection. Keep the existing GPU output checker
and installed manifest checks: a migrated state has no native deployment
receipt, so `--verify` for a native candidate is not applicable yet. Only
when rollback is wanted, run:

```sh
sudo "$py" -I -B "$snapshot" --rollback --state "$state"
```

After booting the fallback, verify it with `--verify --which fallback`.
For dogansan, select his own verified pre-ring-sync baseline and confirm
scoped RenderBox separately; his boot report does not establish a universal
fallback UUID. For galisrule's reported sequence, the intended pre-ring-sync
combined Metal/OpenCL baseline is XID **203970**, but its actual **Snapshot
UUID must still be read from his machine**. The `com.apple.bless.…` suffix
is not that UUID. Do not select Metal-only XID 201357 when the intended
fallback must retain the later OpenCL installation.

The old HAO-live revert tries `apfs_systemsnapshot -r NAME`; on the X299 this
was refused and HAO created a new restored-volume snapshot. Its CLI also
handled `--revert` before `--dry-run`, so that combination was not a safe
simulation. Those calls are no longer the recommended deployment/rollback
procedure in these guides. Keep historical HAO journals; do not reset them or
change security settings to force a transaction.

## Validation boundary

On December 24 the physical X299 verified **11,123 protected baseline entries**,
selected the original stable XID 925717 by UUID without making a replacement,
and deployed a separate one-file diagnostic snapshot, XID 969079. Candidate
inventory/signatures, backing restoration and unchanged recorded Preboot
hashes passed before selection. No reboot was initiated. These are native
snapshot-operation results, not a new flicker-fix or GPU hardware result.
The [hash-only operation record](../evidence/native-snapshot-x299-20261224.json)
identifies the tested source revision and exact validation scope.
The subsequent inherited-overlay extension is covered by offline transaction
and precedence tests; a cumulative multi-stage hardware boot remains a
separate check. Existing GPU hardware reports retain their original scope.

For existing installations, the helper now reuses the already booted snapshot
as `/` read-only when its actual UUID/name and target group/container match.
It neither mounts that snapshot twice nor unmounts `/`. Other snapshots still
use a private read-only mount. A maintenance-host backing mountpoint removed
by Disk Arbitration is recreated before restoring its read-only mount.
These changes pass the 21 offline snapshot tests, including wrong-identity,
read-only and restoration cases; no new native deployment or rollback was
performed for this change. The repository validation runs this suite.
See the [HD 630/HD 5500 existing-installation entry](INTEL-EXISTING-HAO.md).
The Linux CI inventory supports stat objects without BSD `st_flags`; native
Darwin inventories still require and check the real flags. A missing Darwin
flags attribute is not silently accepted. Both cases have explicit tests.
