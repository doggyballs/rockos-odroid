# Prior RockOS-Pi review

Read-only review of `/home/agent/doggyballs/RockOS-Pi`, 2026-10-25. No prior code has been copied into this repository. No native validation was performed during this review.

## Reuse decisions

Use the existing BR2_EXTERNAL packaging pattern and evaluate Cage + Cog FDO/WPE first. The previous launcher uses `file:///opt/rockos/app/entropylab.html`; local-file WASM and worker behavior must be tested with v1.0.0. Old QtWebEngine/Chromium 87 was documented as incompatible with required WASM/ES2022 features; it is not a fallback candidate.

Reference paths: `config/rockos-m1s-lite-cog-dev_defconfig`, `scripts/build-m1s-lite-image.sh`, `rockos-overlay-prod/etc/init.d/S99rockos`, board `rootfs-overlay/etc/default/rockos`, and `scripts/post-build.sh`.

- Explicit EGL/GLES, Mesa legacy Wayland display binding, shared-mime-info, lcms2, xkeyboard-config and fonts matter. Panfrost alone does not imply EGL. Assert final Kconfig includes Cage/Cog/WPE after resolution.
- Cage patches 0001–0003 provide layer-shell for the on-screen keyboard; 0004 adds wl_drm integration needed by the previous Cog export path. Do not copy keyboard UI without its compositor/protocol dependencies.
- wvkbd v0.20 uses build-time `LAYOUT=mobintl`, runtime `--hidden`, and a separate kbd-toggle client. `--mobintl` is not a runtime switch.
- Remove Pi-specific DRM card selection/modifier overrides rather than inheriting them into a board-only project. Select display devices from actual ODROID evidence.
- Preserve volatile HOME/XDG/profile/download directories, but replace the prior root launcher with an appropriately permissioned unprivileged implementation after proving the runtime.
- Separate development/production output directories. Deselecting Dropbear does not remove its previously installed files from an existing target tree.

## Historical source pins (not endorsed boot combination)

| Component | Prior pin |
|---|---|
| Buildroot | `d0c6a0c40eb940bb6cd12f835e00bb34edcba79b` |
| Hardkernel Linux 6.1 | `9816c4139665607fa6a61e98b85d96a4256d3655` |
| Linux archive SHA-256 | `d0dc40c14cf268c1562b78ddba17d365f953fc49bbbd8fb9148f6bdf5f4d7d1d` |
| Mainline U-Boot | 2026.04, odroid-m1s-rk3566 |
| U-Boot archive SHA-256 | `ac7c04b8b7004923b00a4e5d6699c5df4d21233bac9fda690d8cfbc209fff2fd` |
| rkbin files | rk3568_bl31_v1.44.elf; rk3566_ddr_1056MHz_v1.23.bin |
| Vendor comparison U-Boot | `1e8c8a69135d6ab08976e7bb77bf1dff6c174f2b` |

Resolve exact rkbin revision/license from pinned Buildroot before a complete source lock. Require pristine source inputs, not merely matching HEAD. Prior custom wvkbd lacks a package hash file; verify/fix before claiming all sources are hash-locked.

The prior chain mixed mainline U-Boot and vendor Linux 6.1 and did not yield a usable native boot. Its mmc1=SD mapping is firmware-specific, not a universal fact. The vendor comparison retained donor DDR/SPL, ATF, OP-TEE and internal DTB; it was not simply a U-Boot executable replacement. Neither is the new default. The working Ubuntu 5.10.198 eMMC baseline is separate evidence.

## Application and security changes required

Previous post-build logic copied an unpinned HTML and logged a version meta tag. That is insufficient identity: a reported v0.1.3 file contained commit `6f22520d7a37b0a4498c13cb029f9fcbcdcf0b2f`. New builds must verify the pinned release digest before copying and record it in image provenance.

Prior S01airgap reports unsafe state but always exits successfully. Swappiness zero does not disable swap. Production must enforce mount/swap/core policies before allowing secret handling, not merely log them. Investigate documented tmpfs ordering/ENOSPC issues. Offline debug images expose local root shells and are not hardened production images. Network-debug DHCP/Dropbear must remain separate.

## Licensing prerequisites

No repository-wide license was identified in the old tree; local kbd-toggle has no package license declaration. Establish ownership/grants before copying implementation files or applying a blanket license. Preserve existing Wayland protocol notices. wvkbd declares GPL-1.0+; kernel/U-Boot include GPL metadata. Firmware redistribution rights remain to be checked.

EntropyLab contains third-party MIT notices including zears AEZ; do not call the entire HTML public domain. Retain the artifact unmodified and collect full licenses/corresponding-source obligations with Buildroot legal-info plus a manual review of local packages and firmware.

## Native acceptance still required

Independent SD boot; actual root device; HDMI/input; optional Vu8S touch/backlight; GPU rendering and thermal behavior; WASM and application feature matrix; 2GB headroom without swap; read-only root and volatile downloads/state; crash behavior; offline policy and cold/power-loss boots. Historical Pi success and QEMU probes satisfy none of these ODROID gates.
