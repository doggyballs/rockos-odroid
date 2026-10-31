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

## Standalone Debian startup

Implemented in `scripts/rockos-kiosk`, `config/standalone/` and the builder's `standalone-development`/`standalone-production` profiles. These produce userspace tars, not complete boot images. The qualified `scripts/rockos-chromium` host launcher remains unchanged: it uses Ubuntu's system manager and a separate runtime root, and deliberately rejects `/` as that runtime root. The standalone units invoke its shared artifact/browser functions instead of bypassing that guard.

### Packaging and boot boundary

The standalone profiles use one Debian root for PID 1 and the kiosk, with static preparation, seatd, Cage/session and failure-status units. The existing development launcher remains available while standalone native acceptance is pending.

Standalone inputs explicitly pin systemd/systemd-sysv/udev `257.13-1~deb13u1`, kmod `34.2-2`, wlr-randr `0.4.1-1` and libbpf1 `1:1.5.0-3`. The first VM boot exposed missing libbpf: compiled-in BPF support alone did not enable cgroup device filtering. Package-owned services/sockets/timers are masked unless explicitly permitted; inherited enablement is removed. The system D-Bus service is disabled, including for the browser.

Initial standalone development image: retain the coherent vendor kernel/DTB/firmware baseline as hashed development inputs, with matching modules and an image-specific initramfs/boot script. Do not run the vendor host's flash-kernel hooks or update its initramfs to assemble another image. Preserve the Waveshare `dwav_usb_mt` blacklist and USB-ID-specific `usbhid` quirk from [the display contract](hdmi-display.md) in the new root and initramfs. Use fresh filesystem identifiers; never copy the eMMC root UUID into the SD boot command line.

Captured kernel configuration supports namespaces, seccomp, tmpfs, memory/PID cgroups and cgroup BPF. `hid_multitouch`, `usbhid`, device mapper, dm-verity and SquashFS are modules. The image must supply/load matching modules at the required boot stage; config symbols alone do not prove they are available. The qualified host uses systemd 245/cgroup v1, whereas the packaged init is systemd 257: cgroup hierarchy, device filtering, limits and cleanup must be requalified with the latter actually running as PID 1.

`scripts/build-sd-image` implements this assembly boundary for the development profile: pinned captured inputs, a fresh MBR/ext2 boot/ext4 root layout, image-specific legacy U-Boot script and minimal BusyBox initramfs. The latter requires the image UUID on MMC partition 2 and a kernel card type of `SD`, rejecting eMMC (`MMC`) and non-MMC roots. Do not use the block disk's `removable` flag: the vendor kernel deliberately leaves it unset even for physical SD cards. The initramfs loads both touch modules, mounts `ro,noload`, checks the root identity and switches to `/sbin/init`; failures report a fixed stage without opening a shell. It does not modify the vendor installation. See [build/flash instructions](../README.md#complete-experimental-sd-image) and [artifact evidence](vendor-runtime-smoke.md#complete-development-sd-image--2026-10-30). The first native trial reached the kernel/initramfs but failed before PID 1 handoff; corrected native boot remains unqualified. Captured firmware can still fall back before our script.

The second SD trial passed root handoff and preparation, then failed at session startup. The packaged `/opt/rockos-session` was absent; a real systemd-257 VM reproduction returned `226/NAMESPACE` on that read-only-root mount destination. Standalone packaging now creates and verifies that root-owned 0755 directory. With it present, the VM executed Cage and reached its expected missing-DRM failure; this is not native display acceptance. The failure screen now reports validated manager result/code/status for preparation, broker and session without exposing raw journal/browser output. Root read-only policy and service confinement remain unchanged.

The third native trial reached session execution but exited 1. The fifth trial's display-only probe and post-session replay now establish native Cage/HDMI-A-1 1024×600 query, mode-setting and verification success with session status 0. No application ran in that probe. A separate actual-browser ARM64 VM run isolated incompatible outer-service restrictions: `RestrictSUIDSGID` denies `openat2`, and `ProtectKernelTunables` obstructs bubblewrap's nested proc mount. Corrected source policy permits Chromium execution with launch-path confinement checks passing; native browser acceptance remains open. Normal appliance logs remain suppressed. See [display acceptance, policy tradeoff and artifact evidence](vendor-runtime-smoke.md#fifth-native-trial-display-pass-and-browser-namespace-policy--2026-10-31).

### Startup and ownership

1. PID 1 mounts the intended system root read-only, establishes `/run` and other designated volatile mounts, starts udev, loads required modules and applies the touch binding. Keep `/boot` unmounted during ordinary appliance use. Production has no swap/hibernation, persistent crash collector or persistent journal; establish the core-dump policy before starting the kiosk.
2. A root-owned preflight verifies the selected application pin and immutable input ownership, expected writable mounts, no swap, disabled core persistence, and the configured DRM/display identity. Choose the intended connector/mode deterministically; do not rely on `card0` enumeration or an arbitrary first connected screen. Missing/ambiguous hardware fails visibly rather than selecting another output silently.
3. Preflight creates only fixed-path volatile session payload/state. Use a dedicated locked non-login kiosk account without sudo or host credentials. Package the account and narrowly required device groups explicitly; do not copy the Ubuntu account database.
4. A dependency-owned seatd unit provides privileged device brokerage. Cage runs unprivileged, with zero effective capabilities and the existing restricted device policy. Preserve host udev netlink delivery to Cage for hotplug while denying IP sockets; placing Cage in an isolated network namespace previously broke hotplug.
5. Before invoking bubblewrap, the launcher requires the compositor's `/sys` mount to be read-only. Chromium then runs through the existing bubblewrap boundary and its own sandbox. It sees only the Wayland socket, selected read-only libraries/config/application and bounded volatile state—not seatd, system D-Bus, storage devices, raw input/DRM, a manager socket or a shell endpoint. Preserve the actual-launch-path confinement self-check, including write-open denial for `core_pattern` and `kptr_restrict` without changing either value.
6. Normal End Session or a compositor crash stops the whole browser cgroup and its seat broker, then removes fixed-path volatile state. Keep `Restart=no`; do not silently reopen the application or hide failure in a restart loop. The initial standalone design ends at a neutral console/status surface, with a fresh boot starting a new session. A later trusted local restart/provenance UI is separate from EntropyLab.

Session preparation/cleanup must be host-owned units outside the browser namespace, with no browser-supplied paths/commands. Broker readiness must be bounded and its socket ownership verified before Cage starts. Preserve serialization and refusal of concurrent sessions. A boot failure must expose a sanitized stage/result on the local console, not application inputs; production must not fall back to a debug shell or unrelated eMMC/network OS.

Do not apply `RestrictSUIDSGID` or `ProtectKernelTunables` to the outer Cage/browser service: their syscall/proc-mount effects prevent the packaged bubblewrap boundary from starting. Retain them on the privileged broker. The session instead retains an explicit read-only `/sys` bind, its non-root identity, zero capability bounds and `NoNewPrivileges`; the launcher checks the mount flag and its browser checks kernel-tunable write denial inside the real namespace. This intentionally forgoes SUID/SGID-bit creation filtering and read-only proc overmounts, not privilege-gain prevention or the browser sandbox. Native security qualification remains required.

### Filesystem and profile policy

- System executables, configuration, application and expected hashes: immutable during a session. Read-only mounting initially prevents ordinary writes but is not authenticated boot. D09 later authenticates the boot chain and root hash; dm-verity without an authenticated root hash is insufficient.
- `/run`, `/tmp`, browser HOME/profile/downloads, caches and permitted logs: explicitly bounded RAM-backed storage. Enumerate other writable paths required by PID 1/udev; do not add a whole-root writable overlay to conceal missing policy.
- Both current profiles lock all accounts, provide no diagnostic login or SSH server, and start no host network services. Development retains a bounded volatile journal and an explicit public-vectors/network-capable warning; production disables journal storage and is labelled an unqualified candidate. The external kernel and boot chain still require offline qualification. Neither profile implements authenticated updates.
- Import/export media remain separate from system storage and absent from the browser until P43 supplies an explicit controlled interface. The successful volatile file-picker test does not implement removable-media access.

### Required acceptance before deployment

Build into a new artifact without touching the live board's boot files. First inspect packaged units/accounts/mount policy and exercise their negative cases. Then, only after P05 recovery and an explicitly authorized SD flash, boot with the packaged PID 1 and prove: actual root/versions, deterministic HDMI/touch, launch-path denials, normal/crash cleanup, idle/load limits, absence of listeners/persistent canaries, repeated cold boot and recovery. Test missing display, invalid HTML, unavailable broker and memory pressure without silent fallback. QEMU CLI or unit syntax checks cannot close these native boot gates. eMMC overwrite and secure-boot fuse programming remain separately unauthorized.
