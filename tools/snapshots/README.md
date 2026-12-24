# Native System snapshot trials

Use [the complete deployment and rollback guide](../../docs/SNAPSHOT-ROLLBACK.md).
`snapshot.py` uses native `bless --snapshot UUID` selection with a fixed,
verified stable fallback. It never reboots the machine automatically.

- `--check`: bind the target volume, fallback UUID/XID, local overlay and
  protected file/signature inventories to a new `--state` directory.
- `--deploy --state …`: stage a separate candidate, restore the backing
  volume, verify the candidate and select its UUID.
- `--rollback --state …`: select the recorded stable UUID without creating
  a snapshot or restoring payload files.
- `--verify --state …`: verify the running candidate; use `--which fallback`
  after booting the stable snapshot.

For a second stage based on a verified native candidate, use `--inherit-state`
at its first check. The earlier candidate must be that stage's fallback.
Keep its original generated overlays available through deployment.

This tool supports userspace overlays only. It refuses EFI, kernel-extension,
KernelCollection, booter, dyld and cryptex writes. It preserves the existing
HAO security prerequisites and verifies strict code signatures.

Run the transaction and failure-path tests on the Intel build host:

```sh
python3 -I -B tools/snapshots/test_snapshot.py
```

The tests cover native UUID selection, scoped writes, backing restoration,
failure fallback, inherited-overlay precedence and mounted-volume discovery.
They do not establish a hardware GPU result or substitute for a boot test.
