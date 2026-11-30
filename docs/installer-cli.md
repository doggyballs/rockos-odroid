# RockOS Installation CLI (`rockos-install`)

Status: **Implemented in [scripts/rockos-install](../scripts/rockos-install) with automated fixture suite [scripts/test-rockos-install](../scripts/test-rockos-install) (tracked in `PLAN.md` under M4 / P54).**

`rockos-install` runs on a user's connected Linux workstation (zero external Python dependencies; modular `DeviceBackend` ready for a future macOS `diskutil` backend) to verify, prepare, and safely install RockOS images onto SD cards or ODROID-M1S Lite onboard eMMC without modifying upstream EntropyLab bytes or handling wallet secrets.

## Core Principles

1. **Unchanged upstream EntropyLab:** the CLI never patches, rebundles, or injects code into `entropylab.html`.
2. **Transparent, fail-closed verification:** every base image, downloaded release, and EntropyLab snapshot is checked by SHA-256 and optional isolated GnuPG verification (`--sig` + `--keyring`, never touching `~/.gnupg`). Invalid, expired, or revoked signatures (`REVKEYSIG`) and digest mismatches always fail closed.
3. **Safe destructive writes:** SD and UMS eMMC flashing delegates to [scripts/flash-sd](../scripts/flash-sd) (explicit target confirmation, refusal of system/mounted/undersized targets, exclusive writes, and full byte-for-byte readback). Dev Ethernet eMMC flashing delegates to [scripts/rockos-install-emmc](../scripts/rockos-install-emmc) with `fsync` + `BLKFLSBUF` + full readback + SPL/U-Boot prefix verification.
4. **Never handles secrets:** the CLI never touches seeds, private keys, wallet backups, or signing operations.

## Application Channels

- **Signed Release (`--keep-release` / `--base-release TAG`):** uses a verified RockOS release image and its pinned, tagged upstream EntropyLab release directly (no repacking needed).
- **Experimental Edge (`--edge`):** resolves `OogaBoogaX/entropylab` branch `rock` HEAD to an immutable 40-hex commit SHA, fetches `entropylab.html`, `SHA256SUMS.txt`, and `entropylab.html.ots` (if present), verifies the HTML SHA-256 against `SHA256SUMS.txt` (and optional `--expected-html-sha256`), and surgically repacks only partition 2's three application-pin files via unprivileged `debugfs` + `e2fsck -fn`.
- **Specific Commit Hash (`--commit <7-40 hex SHA>`):** uses the exact same verified fetch and repacker path for any immutable EntropyLab commit (useful for audited pinning, instant rollback, or testing specific OTS-upgraded commits).
- **User-Supplied Local HTML (`--html PATH`):** injects a user's locally reproduced `entropylab.html` (for example from `npm run reproduce`) onto a verified RockOS base image.

All `--edge`, `--commit`, and `--html` outputs are explicitly labelled as unsigned/experimental, keep `[0..part2_offset)` (MBR, Hardkernel SPL/U-Boot, kernel, DTB, initrd, `boot.scr`) 100% byte-for-byte unchanged, warn honestly if the HTML predates `?osk=1` touchscreen keyboard support, and emit a derived `.img.json` + `.img.sha256` recording `base_image_sha256`, `source_commit`, `html_sha256`, and `e2fsck_fn_passed: true`.

## Verification Views (Normal & Advanced)

- **Normal view (default):** prints image profile, kernel, EntropyLab channel/release/commit/HTML SHA-256, digest status, signature status, and honest trust/unsigned warnings.
- **Advanced view (`--advanced`):** adds UTC timestamp, every expected hash source, full signer primary/signing fingerprints, rejected GPG events, trust caveats, and copyable standalone `sha256sum` / `gpg` commands.
- **JSON report (`--report PATH`):** writes machine-readable verification evidence containing no private data.

## CLI Reference

```sh
# Interactive guided wizard (default when run with no args on a TTY)
scripts/rockos-install
scripts/rockos-install wizard

# List configured pins, local images, and optional remote GitHub releases/edge
scripts/rockos-install list [--remote] [--json]

# Verify a local RockOS image or EntropyLab HTML artifact (no writes)
scripts/rockos-install verify --image PATH [--expected-sha256 HEX] [--sig FILE --keyring FILE] [--advanced] [--report FILE]

# Prepare a repacked RockOS image from a verified base image (edge, specific commit, or local HTML)
scripts/rockos-install prepare --base-image BASE.img --edge [--output OUT.img] [--advanced]
scripts/rockos-install prepare --base-image BASE.img --commit 0e8c0297 [--expected-html-sha256 HEX] [--output OUT.img] [--advanced]
scripts/rockos-install prepare --base-image BASE.img --html ./entropylab.html [--source-commit 40HEX] [--output OUT.img]

# List candidate removable USB drives (SD cards and UMS-exposed eMMC)
scripts/rockos-install devices [--all] [--json]

# Build a complete RockOS SD/eMMC image locally from pinned upstream inputs
scripts/rockos-install build --check-deps
scripts/rockos-install build --profile production --release [--from-scratch] [--boot-vm] [--output OUT.img]
scripts/rockos-install build --profile experimental --edge [--from-scratch] [--output OUT.img]
scripts/rockos-install build --profile experimental --commit 0e8c0297 [--output OUT.img]
scripts/rockos-install build --profile experimental --html ./entropylab.html [--output OUT.img]
scripts/rockos-install build --profile dev-shell --edge --ssh-pubkey ~/.ssh/id_ed25519.pub [--output OUT.img]

# Guarded flash to SD card (dry-run check by default; add --write under sudo to flash)
scripts/rockos-install flash --image PATH --device /dev/sdX [--advanced] [--dry-run | --write]

# Install to onboard eMMC via USB UMS or dev-shell Ethernet SSH
scripts/rockos-install emmc --method ums --image PATH [--device /dev/sdX --write]
scripts/rockos-install emmc --method ethernet --image PATH --host 192.168.1.252 [--write --confirm-emmc-wipe]
```

## Local Self-Build (`rockos-install build`)

Users who prefer not to rely on a prebuilt GitHub Release `.img` can assemble a complete RockOS SD/eMMC image locally via `scripts/rockos-install build`:

- **Profiles:**
  - `production` (default): builds a `standalone-production` air-gapped image (zero SSH, zero Wi-Fi/BT, `eth0` down, `ro,noload`, `Storage=none`) with a pinned tagged `--release` only; refuses unsigned `--edge`/`--commit`/`--html` snapshots and runs [scripts/verify-production-image](../scripts/verify-production-image) automatically (add `--boot-vm` to also run the ARM64 QEMU air-gap audit).
  - `experimental`: builds an air-gapped `standalone-development` image (zero SSH, zero management payload, `ro,noload`) allowing `--edge`, `--commit <7-40 hex>`, or local `--html` with the exact version/commit baked into the HDMI boot splash.
  - `dev-shell`: builds a connected home-LAN development image with full SSH via [scripts/prepare-management-payload](../scripts/prepare-management-payload) and [scripts/build-sd-management](../scripts/build-sd-management) (requires `--ssh-pubkey` or `--management-dir`).
- **Rootfs modes:** pass `--from-scratch` to build the ARM64 Debian Trixie rootfs directly from GPG-signed `snapshot.debian.org` via `mmdebstrap`, or use a cached runtime tar (`--base-tar`, auto-discovered when present) for a fast ~30s refresh.
- **Hardware inputs & firmware verification:** `--firmware-prefix` accepts either a 16 MiB `vendor-prefix.bin` or a full M1S `.img` and fail-closed verifies that the `[32 KiB..3 MiB)` Hardkernel SPL/U-Boot/ATF/OP-TEE region matches `7a5c1cd0f556a26097f4fc737529e84e1b38c3806152aa6a5a2626941b790263`. Run `scripts/rockos-install build --check-deps` to inspect host tools and inputs without building.

## Extensibility Roadmap

- **Self-contained eMMC Installer SD (`--method installer-sd`):** planned drop-in target mode for `emmc` that builds a single air-gapped SD card carrying the compressed verified production image + HDMI readback status (no Ethernet or USB-OTG cable needed).
- **macOS host support:** planned drop-in `MacOSDiskutilBackend(DeviceBackend)` implementing `list_devices()` and `flash_image()` via `diskutil` + raw `/dev/rdiskN`.
