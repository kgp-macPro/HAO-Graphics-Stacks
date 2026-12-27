# Camera and audio permissions on HAO 26B131

**December 26 physical X299 result:** Logi Tune 3.16.46, OBS 33.0.3 and
Loopback 2.5.1 / Audio Routing Kit 13.5.6 work after six app-specific TCC
grants, while the existing AMFI configuration and graphics stack remain.

Use the maintained **[HAO-X299 cause, source, Intel build, explicit
application, verification and revocation guide](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/DECEMBER-26-DEVICE-PERMISSIONS.md)**.
It includes the [literal physically executed source and guarded public
builder](https://github.com/kgp-macPro/HAO-X299/tree/main/tools/tcc), a
[sanitized physical record](https://github.com/kgp-macPro/HAO-X299/blob/main/evidence/device-permissions-x299-26b131.json),
and [six original screenshots](https://github.com/kgp-macPro/HAO-X299#december-26-2026--camera-and-audio-permissions-restored).

**December 27 live-call follow-up:** the owner completed a telephone call and
a FaceTime video call on the same physical X299 / Golden Gate `26B131`, with
clear video and audio through Loopback and **no audible audio distortion**.
The [maintained X299 call record](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/DECEMBER-26-DEVICE-PERMISSIONS.md#december-27-follow-up-telephone-and-facetime-calls-with-loopback)
extends the earlier permission and routing checks to actual calls.

## Historical permission failure — resolved in the tested workflows

The MX Brio worked in QuickTime before this change. Logi Tune stayed black,
and OBS could not obtain camera/microphone permission. TCC explicitly
disallowed the Tune/OBS prompts. Disabling Tune's GPU acceleration did not
restore capture. The owner requested Loopback access as well; its required
microphone/system-audio permissions belong to ARK.

| Target | Permissions added in this test |
| --- | --- |
| Logi Tune — `com.logitech.logitune` | Camera, Microphone |
| OBS — `com.obsproject.obs-studio` | Camera, Microphone |
| Loopback's ARK — `com.rogueamoeba.arkaudiod` | Microphone, AudioCapture (system audio only) |

The helper uses the existing TCC.framework setter, with a temporary
manager entitlement on the local helper and verified cleanup. It does not
directly edit a database, re-sign an app, install a driver, or alter EFI,
SIP, AMFI, RenderBox or full-sync. A permission grant needs the owner's
explicit consent. The recipe is limited to the tested `26B131` environment.

This is a user-specific Data permission change. It is not a GPU-role or
System-snapshot overlay; its revocation is through the matching Settings
switches, rather than a GPU snapshot rollback. Existing unrelated screen
recording grants visible in the screenshots were not part of the six grants.

## Qualification and credits

Six saved allow rows and Settings switches were checked; the owner confirmed
all three apps working. The public wrapper has separate read-only/guard
build checks; the literal physical reference identifies the actual grant
implementation tested. No all-app prompt repair, other macOS build or new
GPU hardware qualification follows from this result.

**Jeremy Legendre / [TCCPlus](https://github.com/jslegendre/tccplus)** supplied
the framework-management technique; **Dortania** documented the relevant
missing-prompt configuration. **[NullMoth / Liberator](https://github.com/nullmoth/liberator)**
provided the separately reviewed RuntimeCheck reference. KGP performed the
physical tests, with Codex assistance. [Exact attribution and reference hash](https://github.com/kgp-macPro/HAO-X299/blob/main/tools/tcc/NOTICE.md).
The source is maintained in HAO-X299; no permission-helper binary is hosted
in the graphics library, and its GPU candidate status matrix is unchanged.
