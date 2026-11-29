# RockOS Installation CLI (`rockos-install`)

Status: **V1 CLI implemented in [scripts/rockos-install](../scripts/rockos-install) (tracked in `PLAN.md` under M4 / P54).**

Previously, only high-level provenance requirements for a companion installer were sketched in [application-provenance.md](application-provenance.md) (focused on offline update bundles), and CLI implementation was deferred under `D13`. Under `D15`, the installation CLI is promoted into V1 scope so users have a single, auditable command-line tool to prepare and verify RockOS media.

## Purpose and Core Promise

`rockos-install` runs on a user's ordinary connected computer (Linux first; portable Python 3 stdlib where practical) to prepare an offline RockOS appliance without modifying EntropyLab's upstream bytes.

Core principles:
1. **Unchanged upstream EntropyLab:** the CLI never patches, rebundles, or injects code into `entropylab.html`.
2. **Transparent, inspectable verification:** every downloaded image and application artifact is checked by SHA-256 and available PGP signatures, with an explicit **Advanced** view so users can verify everything independently with standard tools (`sha256sum`, `gpg`).
3. **Safe destructive writes:** reuses the guardrails proven in `scripts/flash-sd` (explicit device confirmation, refusal of system/mounted/undersized targets, exclusive writes, and full byte-for-byte readback verification).
4. **Never handles secrets:** the CLI never touches seed phrases, private keys, wallet backups, or signing operations.

## V1 Capabilities

### 1. Channel & Version Selection
- **Release (default):** selects a tagged RockOS image and its pinned, tagged upstream EntropyLab release (never a silent moving `latest`).
- **Experimental Edge (opt-in):** selects an explicit, immutable upstream commit/artifact pin, clearly labelled as experimental/unsigned and unsuitable for real wallet secrets unless independently audited.
- **Local Image / Bundle:** accepts an already-downloaded or locally built RockOS image + manifest for offline/air-gapped host flashing.

### 2. Verification Views (Normal & Advanced)
- **Normal view (default):** runs required SHA-256 and signature checks automatically and prints a concise summary:
  - RockOS release version and image SHA-256
  - EntropyLab version/channel, source commit, and HTML SHA-256
  - Signature check outcome (valid / missing / revoked / skipped) and explicit note that bundled keys are not independent real-world identity authentication
- **Advanced view (`--advanced` / `verify --verbose`):** exposes full verification evidence without weakening failure behavior:
  - Expected vs. computed full SHA-256 digests and their source
  - Original manifest (`SHA256SUMS.txt`), detached signatures (`SHA256SUMS.asc`), and full signer primary/signing fingerprints
  - Option to pass an independently obtained expected hash (`--expected-sha256`) or custom isolated keyring (`--keyring`), without modifying the user's personal `~/.gnupg`
  - Copyable standalone `sha256sum` and `gpg` commands so users can repeat the exact checks outside `rockos-install`
  - Machine-readable JSON verification report (`--report PATH`) containing no private data

Revoked, expired, or invalid signatures fail closed under default release policy; digest mismatches are never bypassable.

### 3. Installation Targets (SD & eMMC)
- **Bootable SD card (V1 primary):**
  - Lists removable block devices with model, size, transport, and mount status.
  - Refuses mounted partitions, root/system disks, symlinks, and undersized targets.
  - Requires typing the exact target device path (or explicit non-interactive flags in scripted tests) before writing.
  - Writes image cleanly and performs full byte-for-byte readback verification.
- **eMMC installation support (V1):**
  - Prepares either:
    1. Direct write when the ODROID-M1S Lite eMMC is exposed over USB mass-storage (UMS / recovery mode), using the exact same guarded write + readback path as SD, **or**
    2. A self-contained verified SD installer/flasher workflow (or documented one-command transfer) that writes the verified RockOS image cleanly to onboard eMMC and verifies readback.
  - Exact eMMC installation mechanism will be finalized during M3 once tested natively on the ODROID-M1S Lite with the existing `P05` eMMC backup as safety net.

### 4. Optional Hardware/Profile Selection
- Production builds default to **air-gapped** (no Wi-Fi/BT kernel code, Ethernet disabled by default, read-only root, RAM-only session state).
- If an explicitly opt-in Ethernet-enabled or development profile is offered, the CLI labels it clearly and warns that connected/development images are not for real secrets.

## Proposed CLI Surface (V1)

```sh
# List available or local RockOS / EntropyLab versions
rockos-install list

# Download and inspect verification evidence (no disk writes)
rockos-install verify [--version TAG | --image PATH] [--advanced] [--keyring PATH] [--report FILE]

# Inspect candidate removable target drives safely
rockos-install devices

# Guarded flash to SD card or UMS-attached eMMC with full readback
rockos-install flash [--version TAG | --image PATH] --device /dev/sdX [--advanced] [--dry-run]
```

## V1 vs. Post-V1 Scope

- **In V1:** Linux Python 3 CLI (wrapping/consolidating `scripts/fetch_entropylab.py` and `scripts/flash-sd`), release + opt-in pinned edge support, normal + advanced verification views, guarded SD flashing and eMMC installation path, unit/fixture tests covering tamper/revocation/wrong-device rejection.
- **Deferred to Post-V1 (V2+):**
  - Desktop GUI wrapper / Windows & macOS signed installers
  - In-appliance offline delta updater (`P55`) — V1 updates by flashing a newly verified whole image via `rockos-install`
  - Hardware-backed verified boot key-signing workflows (`D09`)
