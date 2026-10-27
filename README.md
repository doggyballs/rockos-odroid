# RockOS ODROID

Offline EntropyLab appliance development for ODROID-M1S Lite 2GB (RK3566).

**Status:** vendor Ubuntu/eMMC baseline and dedicated SSH access work. EntropyLab v1.0.0 runs on the actual board using a development Firefox/Xorg session; public BIP84 addresses matched and QR rendered. The selected Waveshare 7inch HDMI LCD (C), 1024×600, has user-confirmed picture, external keyboard input and USB touch after a driver correction. Persistent driver selection survived a reboot; the unchanged application was restarted successfully, and the user confirmed physical touch works after reboot. Vu8S is deferred. Independent RockOS SD boot and production Cog/WPE runtime remain unvalidated. This repository is not a production image. Never use real wallet secrets on the network-connected development board.

## Start here

- [Development plan and task ledger](PLAN.md): phased acceptance gates and multi-agent ownership.
- [Agent contract](AGENTS.md): safety, coordination and verification rules.
- [Release verification](docs/release-verification.md): pinned EntropyLab v1.0.0 artifact workflow.
- [Native vendor runtime smoke](docs/vendor-runtime-smoke.md): observed results, temporary package/session changes, teardown, and remaining acceptance gaps.
- [Restartable development launcher](docs/development-launcher.md): on the installed board run `sudo rockos-dev start`, `sudo rockos-dev status`, or `sudo rockos-dev stop`. Manual startup after reboot; no boot autostart enabled. Public test data only.
- [HDMI display baseline](docs/hdmi-display.md): selected Waveshare model, connections, vendor touch-driver conflict, persistence and rollback.

The acquisition script verifies and stages the upstream self-contained HTML on the workstation. This command does not install a browser, change board startup, or flash storage:

```sh
python3 scripts/fetch_entropylab.py --gpg required
```

Requirements: Python 3 and GnuPG; internet access for the initial fetch. Downloads stay in ignored artifacts/. Signatures checked against keys obtained from the same release do not independently authenticate the publishers. See verification documentation for trust limits.

Development uses the existing eMMC Ubuntu installation as a reference. Independent SD boot remains a development/recovery deliverable; production SD versus eMMC storage is unresolved. Target the selected HDMI/USB-touch display, separate system and transfer media, minimal userspace, a sandboxed local browser, read-only system storage, volatile session state, and disabled networking. Vu8S support is deferred. Kernel minimization follows working application and boot acceptance, not vice versa. See [decisions and open questions](PLAN.md#decisions-and-open-questions) for the agreed direction, unresolved choices and evidence required to close them.

No project license has been selected yet. Third-party source and binaries retain their own licenses; redistribution review is a release prerequisite.
