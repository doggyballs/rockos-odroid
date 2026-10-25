Historical smoke record: for the current restartable manual session, use [development-launcher.md](development-launcher.md). Its persistent installation and system-service lifecycle supersede the ad-hoc user-service commands below.

# Vendor Ubuntu native runtime smoke — 2026-10-25

## Result and limits

Verified EntropyLab v1.0.0 rendered and derived public BIP84 test addresses on the actual ODROID-M1S Lite 2GB using Firefox 136 / Xorg. This is an application-compatibility baseline, **not production acceptance**, not a Cog/WPE result, and not an air-gap test.

Visual evidence came from the live board X11 root surface at 1280x720, with DRM reporting connected HDMI. No independent PiKVM video capture was obtained. Input was exercised through XTEST mouse/key events; the kernel detected PiKVM USB keyboard/mouse devices, but physical HID delivery was not independently exercised. Vu8S was not connected/tested in this run.

## Access

Created dedicated host Ed25519 identity `~/.ssh/rockos-odroid-dev`, private key outside Git. Public fingerprint: `SHA256:RdvAOMLPAdbyqqdhTQn6ixU/1KSS8MsXdHDms/zlcvY`.

Appended the public key using existing authorized access, then proved a separate SSH login with BatchMode and IdentitiesOnly enabled. Remote `.ssh` is mode 0700 and authorized_keys 0600. Existing access was retained. Default password rotation is still pending secure operator coordination; no credentials were changed or committed. P04 therefore remains partially complete.

## Read-only inventory before package changes

- Ubuntu 20.04.6 arm64, vendor kernel `5.10.0-odroid-arm64`, build 5.10.198-202504021340~focal.
- 1965MiB total RAM, 1800MiB available at initial inventory; swap zero.
- Root filesystem about 29GiB, 25GiB available; `/tmp` initially on persistent root, not tmpfs.
- `/run/user/1000` is tmpfs, mode 0700, approximately 197MiB limit.
- DRM card0/renderD128 both resolve to rockchip-drm; this alone does not establish accelerated GPU rendering.
- HDMI connected, modes include 1280x720 and 1920x1080. PiKVM composite input devices enumerated.
- No installed browser, Xorg, Cog, Cage or Weston executable found.
- Configured apt indexes offered Cog 0.4.0-2 / WPE 2.28.1-1; no Cage candidate. Weston 8.0.0-1 available. These do not reproduce the newer prior RockOS Cog/WPE stack.
- Firefox candidate 136.0+build3-0ubuntu0.20.04.1. Chromium-browser package candidate was 85-era; its package version alone does not establish a usable modern browser runtime.
- User namespace limit 7693. Later Firefox content processes showed UID 1000, NoNewPrivs=1, Seccomp=2; no sandbox-disabling flag was used. This is not a sandbox security audit.

## Board changes actually made

Installed development-only packages using apt-get `--no-install-recommends --no-upgrade`: firefox, xserver-xorg-core, xserver-xorg-input-libinput, xserver-xorg-video-fbdev, xinit, openbox, xauth and x11-utils, plus resolved dependencies. Package installation succeeded. No full OS upgrade, kernel replacement, reboot, firmware write or display-manager/autostart configuration was performed. Packages remain installed for further development; package-manager logs remain on disk.

Installed runtime versions: Firefox 136.0; Xorg 1.20.13; Openbox 3.6.1; Mesa libraries 21.2.6. This old distribution/browser combination is a **temporary compatibility probe**, not an approved maintained production stack. Firefox's main licensing is MPL-2.0, Xorg uses MIT/X11-family licenses, and Openbox is GPL-2.0; package copyright/dependency review remains required before redistribution.

The verified HTML was copied unchanged into `/run/user/1000/rockos-dev/entropylab.html`. Board-side SHA-256 matched `bdf048ebbf9286a3b18998f28e1cccef1f9f9a0284a880c1864875f903adeb8d`.

Created mode-restricted RAM-backed HOME, TMPDIR and Firefox profile plus a random Xauthority cookie under the same session directory. Root Xorg used VT7, cookie authentication and `-nolisten tcp`. Firefox and Openbox ran as odroid using transient user services. Xorg needed privileged device/VT access; the browser itself did not run as root. No application server was needed for this tested file:// workflow.

## Actual workflow and observed outputs

1. Launched Firefox with `--no-remote --profile <RAM-profile> --kiosk file:///run/user/1000/rockos-dev/entropylab.html`.
2. Inspected live display pixels; accepted both experimental-use warnings using mouse and keyboard, including typing zero.
3. Selected Seed phrase, 12 words, disabled word autocomplete for deterministic typing, and entered the **public** mnemonic `abandon` eleven times followed by `about`, with empty passphrase.
4. App displayed master fingerprint `73c5da0a`; selected Native SegWit and clicked Derive Key.
5. Observed successful derivation and opened receive-address table. First two addresses matched [BIP84's published test vectors](https://github.com/bitcoin/bips/blob/master/bip-0084.mediawiki):
   - `m/84'/0'/0'/0/0`: `bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu`
   - `m/84'/0'/0'/0/1`: `bc1qnjg0jd8228aq7egyzacy8cys3knf9xvrerkf9g`
6. Opened address #0 QR dialog; QR and matching address text rendered. QR decoding was not independently tested.
7. End Session closed the EntropyLab tab. **It revealed Firefox's first-run Privacy Notice tab**, rather than ending the browser process. This is a concrete reason stock Firefox kiosk mode is not our finished appliance shell. We did not infer RAM erasure from tab closure.

This proves a bounded BIP39/BIP32/BIP84 application path, not all embedded WASM modules or stations. No real wallet secrets were used. Import/export, PSBT, multisig, worker-specific checks and full feature matrix remain pending.

## Resource observations

During the workflow, `free -m` reported about 1165–1178MiB available RAM with zero swap. This is a point-in-time system measurement, not peak usage or a complete stress result. The app estimated a 1.3-second derivation; that UI estimate was not a timed benchmark. RSS values include shared pages and were not summed as physical memory usage.

## Session teardown and retained evidence

Stopped `rockos-dev-browser` and `rockos-dev-wm` user services, then the root `rockos-dev-xorg` service. Removed the test's RAM-backed session directory, including HTML, profile and X cookie. All three services reported inactive afterward. Available RAM returned to about 1786MiB, swap remained zero, kernel release unchanged. No service was enabled for boot. This cleanup is not proof of secure RAM erasure.

Public-vector screenshots remain outside Git under `artifacts/board-smoke-20261025/`: `rockos-ready.png`, `rockos-addresses.png`, `rockos-qr.png`, `rockos-ended.png`. They are live board surface captures, not workstation renders. Temporary capture/input code was not installed on the board.

## Repeating the manual development session

Use a known-host-verified SSH session with the dedicated key. On the board, only after verifying no existing X server or conflicting VT7 use:

```sh
umask 077
mkdir -p /run/user/1000/rockos-dev/profile /run/user/1000/rockos-dev/home /run/user/1000/rockos-dev/tmp
```

Transfer the verified HTML into that directory, compare its SHA-256 with the pin, and generate a fresh random MIT-MAGIC-COOKIE using `xauth -f /run/user/1000/rockos-dev/Xauthority add :0 . <fresh-32-hex-cookie>`. Do not log or reuse the cookie.

```sh
sudo systemd-run --unit=rockos-dev-xorg --collect \
  /usr/lib/xorg/Xorg :0 vt7 -nolisten tcp \
  -auth /run/user/1000/rockos-dev/Xauthority
systemd-run --user --unit=rockos-dev-wm --collect \
  --setenv=DISPLAY=:0 --setenv=XAUTHORITY=/run/user/1000/rockos-dev/Xauthority \
  --setenv=HOME=/run/user/1000/rockos-dev/home /usr/bin/openbox
systemd-run --user --unit=rockos-dev-browser --collect \
  --setenv=DISPLAY=:0 --setenv=XAUTHORITY=/run/user/1000/rockos-dev/Xauthority \
  --setenv=HOME=/run/user/1000/rockos-dev/home \
  --setenv=TMPDIR=/run/user/1000/rockos-dev/tmp \
  /usr/bin/firefox --no-remote --profile /run/user/1000/rockos-dev/profile \
  --kiosk file:///run/user/1000/rockos-dev/entropylab.html
```

Use only public vectors. These commands do **not** disable Firefox background networking, first-run pages, telemetry or persistent system logs. Do not use this session for secrets. Stop both user services before stopping root Xorg; remove only the test-owned session directory after all processes stop.

## Next gates

- Coordinate password rotation without lockout; existing credentials deliberately unchanged.
- Prove a maintained Cog/WPE + compositor runtime against this same vector; avoid treating the old apt packages as equivalent to the newer Buildroot runtime.
- Implement versioned staging and a reproducible development launcher before checking P12 complete.
- Independent HDMI/PiKVM and physical input confirmation, then Vu8S.
- Bounded feature matrix, imports/exports and offline request observation. The ONLINE indicator and Firefox first-run page show this run was not air-gapped.
- Production session supervisor must close the entire browser/session, not merely its app tab; persistence, network and recovery gates remain open.
