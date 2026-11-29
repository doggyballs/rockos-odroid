# Agent contract

Read [PLAN.md](PLAN.md) before work; claim tasks in its ledger and record verification evidence before marking milestones complete. Parent `/home/agent/doggyballs/AGENTS.md` defines GitHub identity (`doggyballs`) when present.

## Hardware & V1 Scope

- Target **ODROID-M1S Lite 2GB (RK3566, 32GB eMMC)** with **Waveshare 7inch HDMI LCD (C)** (1024×600 HDMI + USB capacitive touch WS170120, `0eef:0005`), optional **USB keyboard**, and optional **USB UVC camera** (`1bcf:c001`) for QR scanning. Vu8S is deferred.
- **V1 core deliverables:** minimal kernel (no Wi-Fi/BT code; Ethernet optional / disabled by default in production), SD boot and eMMC installation support, functional touchscreen (+ upstream EntropyLab touchscreen keyboard PR), optional USB keyboard and camera QR support, read-only root with RAM-only volatile session state, EntropyLab boot splash, and the companion installation CLI (`docs/installer-cli.md`).
- **Keep architecture clean and shippable:** do not let post-V1 hardening (eMMC secure-boot fuses, compiler bootstrapping, in-appliance OTA delta updates) block V1 delivery.

## Fast Development Workflow (Home LAN Presumed Trusted)

- The user's home LAN development environment is presumed secure. Minimize physical SD-card swaps and full-image reflashes.
- **Prefer live Ethernet + PiKVM iteration:** keep full key-authenticated SSH access (shell, `sudo`, `rsync`/`scp`, `reboot`) on development setups and use PiKVM for visual HDMI checks, screenshots, and remote control. Update scripts, systemd units, configs, HTML pins, and `/boot` artifacts over Ethernet where practical; reserve full SD image flashes for partition/layout changes and clean milestone/production sign-off.
- **Strict dev vs. production separation:** development builds/sessions may have Ethernet, full SSH, and writable/live-update helpers, and must be clearly labelled development/public-data-only. **Production images** must have no SSH/debug shells/credentials, no Wi-Fi/BT kernel code, Ethernet disabled by default, read-only root, and volatile RAM-only session state.

## Standing Authorization & Safety Boundaries

- **Standing authorization:** continue autonomously through the agreed [PLAN.md](PLAN.md) roadmap without pausing at routine task, phase, or commit checkpoints. Make focused, regular commits/pushes via the `doggyballs` alias and keep `PLAN.md` current.
- **Ask only when genuinely blocked** by an unresolved product decision, missing credential/access, physical operator action (plugging cables, flipping boot media), or before:
  - overwriting the working eMMC Ubuntu baseline (preserved via `P05` backup; coordinate before any eMMC write),
  - writing to host block devices outside a confirmed target SD/UMS device, or
  - submitting/merging upstream PRs (e.g., the EntropyLab touchscreen keyboard PR).
- **Public test vectors only:** never put real seeds, keys, wallet backups, passwords, or private SSH keys in files, logs, screenshots, commits, or tool arguments.
- **Preserve upstream EntropyLab byte-for-byte in RockOS:** no UI/logic forks, rebundling, or script/style injection inside RockOS builds. Application features (like the touchscreen keyboard) belong in proper upstream EntropyLab PRs; RockOS provenance/installer controls live outside EntropyLab (`docs/application-provenance.md`, `docs/installer-cli.md`).
- **Honest verification:** every behavioral change needs a real smoke test on the affected path (use Ethernet SSH / PiKVM / actual board hardware for UI and boot claims; label QEMU/VM-only checks clearly). Preserve exact release pins and report signature/revocation status honestly without faking independent key authentication.
- **Keep build/download outputs out of Git:** large images, downloads, and private diagnostics belong under ignored `artifacts/` or `build/`.
