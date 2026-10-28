# Restartable development launcher

For the current vendor Ubuntu ODROID development board, HDMI only. This is not the production kiosk, an offline-enforcement tool, or the future version-selection installer. EntropyLab bytes are unchanged. Firefox profile preferences suppress first-run welcome pages without modifying the application.

Firefox runs with `MOZ_USE_XINPUT2=1` on Xorg so touchscreen drags use native touch scrolling rather than mouse-drag text selection. This is launcher configuration, not an EntropyLab modification. After changing it, stop/start the development session; that discards temporary session state.

## On the installed board

After reboot, log in as odroid at the console or over SSH, then run:

```sh
sudo rockos-dev start
sudo rockos-dev status
```

Open PiKVM or the connected HDMI monitor. A fresh session starts at EntropyLab's warnings. Use public test vectors only. The system is still network-connected. Stop or restart explicitly:

```sh
sudo rockos-dev stop
sudo rockos-dev start
```

A second start while the display is occupied is rejected without stopping the existing session. A failed integrity check refuses launch; it never updates the expected checksum to match corrupted bytes. No network access is needed to start this already-installed application, but the launcher does not block browser/system networking.

`start` prints the selected release and pinned SHA-256. `status` checks installed bytes and, if present, the runtime snapshot against that pin. These are hash checks, not fresh signature verification or source reproduction. The release signatures were checked on acquisition; key identity limitations from release-verification.md still apply.

## Session model

- Persistent root-owned pin: `/opt/rockos-dev/release.json`.
- Persistent root-owned artifact: `/opt/rockos-dev/releases/v1.0.0/entropylab.html`.
- Launcher: `/usr/local/bin/rockos-dev`.
- Fresh runtime snapshot, profile, HOME, TMPDIR and XDG runtime directory: `/run/rockos-dev/` on tmpfs. Root owns the read-only artifact snapshot; the browser account owns only writable session state and the Xauthority file.
- Root transient system service `rockos-dev-xorg` controls HDMI display :0 / VT7 with cookie authentication and TCP disabled. `rockos-dev-wm` and `rockos-dev-browser` are also system services, but execute as the unprivileged odroid account. No browser sandbox-disabling flag is used.
- No units are enabled for boot. `stop` stops only these named system services and removes the session directory after they stop. A host reboot loses the session; the root-owned installed version remains.
- A lock serializes launcher invocations. Refuses occupied display :0, an existing launcher service, an unsafe installed file/directory or a stale runtime directory. For stale launcher state use `stop`, not arbitrary process killing.

The browser account must already exist; `--user NAME` can select another unprivileged account, but only odroid has been exercised. The launcher requires sudo for display/session management. The installed host private SSH key is never needed by this program.

The application End Session control is not a substitute for `sudo rockos-dev stop`: browser and display process lifecycle is distinct from closing an application tab. Cleanup is not guaranteed secure RAM erasure. System journals and package-manager logs remain persistent; production persistence/network policy is not implemented here.

## Installation from a verified checkout

On the workstation, run `python3 scripts/fetch_entropylab.py --gpg required`. Transfer these files to a private board staging directory such as `/home/odroid/rockos-launcher-install/`:

- `scripts/rockos-dev`
- `config/entropylab-release.json`
- `artifacts/entropylab/v1.0.0/entropylab.html`

Requirements already installed on this board: Python 3, systemd/systemd-run, findmnt, xauth, xdpyinfo (x11-utils), Xorg with the necessary display/input drivers, Openbox and Firefox. Consult vendor-runtime-smoke.md for the development package list. Do not use package installation as an excuse to upgrade/replace the working vendor kernel.

On the board:

```sh
sudo install -d -o root -g root -m 0755 /opt/rockos-dev/releases/v1.0.0
sudo install -o root -g root -m 0644 /home/odroid/rockos-launcher-install/entropylab-release.json /opt/rockos-dev/release.json
sudo install -o root -g root -m 0444 /home/odroid/rockos-launcher-install/entropylab.html /opt/rockos-dev/releases/v1.0.0/entropylab.html
sudo install -o root -g root -m 0755 /home/odroid/rockos-launcher-install/rockos-dev /usr/local/bin/rockos-dev
sudo rockos-dev status
sudo rockos-dev start
```

This manual provisioning procedure is for a trusted development operator, not an atomic updater. Do not replace a running version or pin during use. Retained upstream signatures/manifests are on the acquisition workstation. The future installer must transport and independently verify their evidence on the appliance.

## Diagnostics and recovery

```sh
sudo rockos-dev status
sudo journalctl -u rockos-dev-xorg -u rockos-dev-wm -u rockos-dev-browser --no-pager -n 80
sudo rockos-dev stop
```

Stop removes `/run/rockos-dev/Xorg.log`; collect it before stopping when diagnosing a failure. Startup failure cleanup removes runtime files; service output remains in the system journal. This launcher does not modify the bootloader, kernel, DT overlays, default target or display-manager configuration. Vu8S needs separate hardware/configuration acceptance before using this launcher there.
