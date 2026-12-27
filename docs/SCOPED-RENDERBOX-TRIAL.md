# Scoped RenderBox trial for Golden Gate 26B131

**Status:** the corrected host scope has physical reports on Radeon VII/X299
([X299 trial](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/DECEMBER-20-SCOPED-RENDERBOX.md))
and the exact RX 6800 XT/Z790 `rx6800xt` profile
([Z790 scoped snapshot](../evidence/navi21-z790-scoped-renderbox-physical-20261221.json)).
The [RX 6900 XT report](RX6900XT-FULL-SYNC-RESULT.md) identifies a retained
corrected shared/status source profile. [bliss95 now reports scoped RenderBox
on Navi 23/B360](DECEMBER-27-NAVI23-B360-USER-REPORT.md), with working icons;
its complete installed hashes/source correspondence remain unverified.
Polaris and Vega 10 remain offline candidates. The older
broader RX 6800 XT result remains a separate historical stage in the
[Z790 report](../ports/z790-navi21/RENDERBOX-TRIAL.md).

## Why the source changed

The X299 owner reports longer runs without this systemwide lag before
RenderBox was introduced. The lag appeared after the globally activated
helper was added. This timing points to RenderBox but does not isolate one
internal cause or rule out other changes between those installations.

On an X299 with the broadly activated Radeon VII helper, Mail, System
Settings and other applications became slow before 20 hours, with severe lag
after roughly 14 hours. A GPU client census found roughly 970–972
accelerator clients from 482 distinct
creator PIDs; WindowServer logged detach stalls and CoreAnimation timeouts.
This made unnecessary Metal device creation inside RenderBox's constructor
a plausible cause, not a proven fixed client limit. The trial activates the
destination-copy adapter in known UI hosts for status graphics, widgets,
dynamic icons and the login clock while leaving unrelated processes alone.

The first scoped X299 revision queried the main bundle before `fileproviderd`
had an autorelease pool. FileProvider then crashed repeatedly, and iWork
windows and iCloud Settings stalled. The corrected source checks bundle
metadata only for extension executables and wraps those checks in an
autorelease pool. It restored iWork windows and iCloud Settings immediately
on X299. The owner subsequently reported 21 hours of fluid operation with
those functions intact. This correction is what
the `status` source candidates below now stage. The GPU identity guard for
each variant is still separate and must be tested on that card.

| Variant | GPU guard | Physical status of this scoped source |
| --- | --- | --- |
| `rx6800xt` | Exact Metal name `AMD Radeon RX 6800 XT` | Contributor-reported boot on one Z790, XID `41850`; immediate UI checks passed, long uptime pending; known Glass flicker unchanged |
| `shared-navi21` | Effective AMD PCI IDs `73bf`, `73af`, `73a5` | [RX 6900 XT retained corrected shared/status source profile reported](RX6900XT-FULL-SYNC-RESULT.md), installed hashes supplied; newly rebuilt four-file overlay not applied; other IDs untested |
| `navi23-73ff` | Effective AMD PCI ID `73ff` | [B360 / RX 6600 XT scoped activation and icons user-reported by bliss95](DECEMBER-27-NAVI23-B360-USER-REPORT.md); exact helper/source correspondence not established |
| `polaris-67xx` | Effective AMD PCI IDs `67df`, `67ef`, `67ff`, `67e3` | No test |
| `vega10-687f` | Effective AMD PCI ID `687f` | No test |

The Radeon VII has its [own physically tried helper and post-install
stager](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/DECEMBER-20-SCOPED-RENDERBOX.md).
An RX 6800 XT result does not qualify another Navi 21 board or another
GPU family. A RenderBox overlay does not provide missing GPU kernel binding,
userspace drivers, an EFI or an accelerated desktop.

## Build the card candidate locally

Run on a Golden Gate `26B131` test installation with Python 3.14, the matching Apple
RenderBox resources and native OS cryptex cache. Use your own clean public
X299 and Graphics Stacks checkouts plus the pinned HAO Patcher checkout.
The output directory must be new. Replace paths and the variant for your
machine. The staging tool checks exact public X299 source hashes before
copying it. `--build` produces a **four-file** overlay in the new local work
directory; it does not change the installed System or select a snapshot.

```sh
gfx="$HOME/HAO-Graphics-Stacks"
x299="$HOME/HAO-X299"
hao="$HOME/hao-patcher"
variant=rx6800xt
candidate="$HOME/renderbox-${variant}-scoped-1"
cache=/System/Volumes/Preboot/Cryptexes/OS/System/Library/dyld
resources=/System/Library/PrivateFrameworks/RenderBox.framework/Versions/A/Resources

sw_vers -buildVersion
python3.14 -I -B "$gfx/tools/stage_navi21_renderbox.py" \
  --x299 "$x299" --output "$candidate" \
  --variant "$variant" --profile status --build \
  --hao "$hao" --cache "$cache" --resources "$resources"
cat "$candidate/source-record.json"
cat "$candidate/overlay/manifest.json"
```

Check the source record's variant and effective PCI IDs against the actual
card, including any OpenCore spoof. The four-file overlay is appropriate
for a **first** RenderBox trial only after that GPU already has a visible,
accelerated Golden Gate desktop and a known bootable fallback. Follow the
[Z790 dry-run and rollback sequence](../ports/z790-navi21/RENDERBOX-TRIAL.md)
with your own HAO checkout and snapshot identifiers. Never copy another
machine's extracted framework, helper or EFI.

## Update an already installed RenderBox candidate

For a system that already has a signed `rbfix.dylib` loaded by its `26B131`
RenderBox framework, the [post-install stager](../tools/stage_renderbox_postinstall.py)
uses the built card candidate above and the **currently installed** framework.
It checks the variant/profile, source revision, candidate file hashes and
codesign, existing RenderBox load command and signature, and shader resource
hash. It copies the current framework locally, replaces only the helper,
re-signs and emits a **three-file** overlay (`RenderBox`, `rbfix.dylib`,
`CodeResources`). It refuses a different installed shader resource instead
of replacing it. The script does not patch the running System or select a
snapshot.

```sh
update="$HOME/renderbox-${variant}-scoped-update-1" # must not exist
python3.14 -I -B "$gfx/tools/stage_renderbox_postinstall.py" \
  --candidate "$candidate" --variant "$variant" --output "$update"
cat "$update/manifest.json"
snapshot="$gfx/tools/snapshots/snapshot.py"
state="${update}-snapshot"
fallback_uuid="REPLACE_WITH_YOUR_STABLE_SNAPSHOT_UUID"
fallback_xid=REPLACE_WITH_YOUR_STABLE_XID
sudo python3.14 -I -B "$snapshot" --check --hao "$hao" \
  --overlay "$update" --state "$state" \
  --fallback-uuid "$fallback_uuid" --fallback-xid "$fallback_xid"
```

The check must list exactly those three new overlay paths. Follow the
[native snapshot guide](SNAPSHOT-ROLLBACK.md) to identify your own stable
Snapshot UUID/XID. If it is a previous native deployment, add its
`--inherit-state /path/to/previous-state` at the first check. Review the plan
and backup route before deploying on a dedicated test installation:

```sh
diskutil apfs listSnapshots /
sudo python3.14 -I -B "$snapshot" --deploy --state "$state"
```

Reboot, then run `python3.14 -I -B "$snapshot" --verify --state "$state"`.
Check the first-login clock,
icons, status graphics, widgets, app windows, iCloud Settings, FileProvider
launches, GPU-client growth and responsiveness over the previous failure
window. Rollback is `sudo python3.14 -I -B "$snapshot" --rollback --state "$state"`;
it selects the same fixed stable UUID without creating a replacement. Do not treat a
successful source build or an immediate UI result as a long-uptime result.
