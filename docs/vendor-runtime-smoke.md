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

## Production runtime assessment started — 2026-10-27

P11/P15/P16 remain open. This assessment preserves the stock application and running Ubuntu baseline; no packages, boot files, network policy or launcher settings were changed.

### Current-session measurements

Read-only SSH inventory used `firefox --version`, `apt-cache policy cog libwpewebkit-1.0-3 cage weston firefox chromium-browser`, `free -m`, `/proc/swaps`, and `systemctl show` for the three development services.

Six samples over 10.29 seconds, spaced approximately two seconds apart, read `/proc/meminfo`, `/proc/loadavg` and each service's `MemoryCurrent`:

| Measurement | Observed |
|---|---|
| Installed Firefox | 136.0 |
| Board RAM | 1965 MiB |
| Available system RAM | 1,270,380–1,271,128 KiB (about 1241 MiB) |
| Browser service memory | 550,428,672–550,457,344 bytes (about 525 MiB) |
| Xorg service memory | 19,050,496 bytes (about 18.2 MiB) |
| Openbox service memory | 5,951,488 bytes (about 5.7 MiB) |
| Swap | None configured; zero used |
| One-minute system load | 0.02–0.03 |

These are existing-session observations with no injected workload, not fresh-launch timing or peak memory. Service cgroup memory is not PSS and can include charged cache. System load is not browser CPU utilization; `CPUUsageNSec` was unavailable. Do not infer workload headroom or production acceptance from this sample.

### Candidate decision

- Keep Firefox/Xorg as the working compatibility control, not an approved production version.
- Do not install the configured Focal Cog 0.4.0 / WPE 2.28.1 packages as a representative production comparison. No Cage candidate appeared in the configured indexes. The Chromium 85-era package version is not proof of the actual engine delivered by its packaging.
- The preserved M1S Buildroot package recipes specify Cog 0.18.5 (MIT), Cage 0.3.0 (MIT) and WPE WebKit 2.50.5 (LGPL-2.1+, BSD-2-Clause). They provide a packaging reference, not a security-approved source lock or an ODROID runtime result. WPE's recipe conditionally enables the bubblewrap sandbox; that setting and effective runtime confinement must be checked, not assumed.
- Do not adopt the preserved WPE version unchanged: upstream [WSA-2026-0006](https://wpewebkit.org/security/WSA-2026-0006.html) lists affected versions before 2.54.0. Resolve a currently patched release and its dependencies before the production candidate build; audit the full dependency/license set. Offline operation does not remove risks from imported data.

Next comparison is a separate arm64 userspace on the existing vendor kernel, with no firmware or OS replacement. Prove Cage/WPE display and input compatibility before switching the visible session; keep the stock launcher as rollback. A chroot alone is not a security sandbox.

### Bounded comparison contract

Use identical, unchanged v1.0.0 HTML and public inputs for each candidate. Before optimization, use provisional engineering targets: visible interactive startup within 15 seconds, at least 384 MiB system memory available during the bounded workloads, no swap or OOM, and no UI freeze longer than two seconds during ordinary interaction. Record failures rather than weakening these targets to match a candidate.

Measure three fresh-profile launches; settled idle; the published BIP84 derivation and QR path; a bounded worker-backed workflow; public-file import/export; and End Session. Record startup-to-interactive time separately from process launch, sampled/peak service memory, CPU deltas, minimum available RAM and any pressure/OOM events. End Session must terminate the whole appliance session rather than expose a browser tab.

For P16, isolate only the candidate's network namespace while retaining board SSH. Observe attempted network operations, not just successful packets or `navigator.onLine`. Exercise local-file WASM, workers and downloads disconnected. Do not replace file:// with a local server unless a measured requirement makes it necessary.

### Isolated candidate smoke — 2026-10-27

Created a separate Debian sid arm64 userspace at `/var/tmp/rockos-runtime-candidate`; host Ubuntu packages, kernel, boot configuration and stock launcher were not replaced. Installed candidate versions reported Cog 0.18.5, WPE WebKit 2.54.2 and Cage 0.3.1. Bootstrap needed a D-Bus provider (`dbus-x11`); local-file support also required `shared-mime-info`. These are exploratory packages, not a reproducible production lock.

The transient candidate unit ran unprivileged with `PrivateNetwork=yes`, RAM session directories, and Cage nested on the existing Xorg display using its pixman renderer. Observed candidate namespace: loopback only, no routes. This proves network isolation for this run, not absence of attempted network operations or a complete sandbox audit.

- Cog's legacy Wayland path remained black even for a small local HTML/JavaScript probe whose load completed. Nested GLES2 failed with “no DRM FD available”; Xorg reported no DRI3. This does not establish that direct DRM/GPU rendering is unsupported.
- The packaged WPE `MiniBrowser`, using the current WPEPlatform Wayland API instead of `--use-legacy-api`, rendered the probe and then the unchanged EntropyLab v1.0.0. Upstream distinguishes this API from legacy Cog: [WPE FAQ](https://wpewebkit.org/about/faq.html).
- Candidate-visible HTML and the stock runtime file both hashed to `bdf048ebbf9286a3b18998f28e1cccef1f9f9a0284a880c1864875f903adeb8d`.
- Captured the real 1024×600 Xorg surface. Injected pointer and keyboard input advanced the warning, entered its requested digit and dismissed it. This is not physical-touch acceptance or cryptographic/workflow verification.
- Observed candidate cgroup memory was 301,953,024–305,967,104 bytes (about 288–292 MiB), including nested Cage. One system sample had 957 MiB available and no swap. Firefox remained running underneath; different session/workload states prevent treating these observations as a controlled memory comparison.
- Startup was visibly delayed. No reliable startup-to-interactive timing or three-launch measurement was obtained; the 15-second target is not accepted.

Stopped `rockos-runtime-candidate` after the smoke. The underlying Firefox surface returned; `rockos-dev status` confirmed all three stock services running and installed/runtime HTML hashes matching the release pin. The isolated userspace remains available for investigation; it is not enabled at boot.

Operator subsequently confirmed that HDMI and physical touch are working in the restored stock Firefox session. This accepts the display/input rollback only; physical-touch acceptance of the stopped WPE candidate remains open.

Decision: retain Firefox as the working control and investigate current WPEPlatform rather than committing production to legacy Cog. MiniBrowser is a diagnostic launcher, not the appliance supervisor. P11/P15/P16 remain open: direct-display rendering, startup timing, derivation/QR/worker/import/export workloads, actual network-attempt observation, session teardown and full confinement still need acceptance.

### Direct DRM/KMS smoke and radio inventory — 2026-10-27

Stopped the development session temporarily and ran the same WPEPlatform MiniBrowser through Cage directly on `rockchip-drm`, with `WLR_BACKENDS=drm,libinput`, `WLR_RENDERER=pixman`, `LIBSEAT_BACKEND=seatd` and `WPE_PLATFORM=wayland`. A separate root seatd 0.9.3 process brokered devices to the unprivileged candidate. A 180-second systemd rollback timer was armed before stopping Firefox. Manual restoration completed before expiry; automatic timer execution was not tested.

The initial direct launch failed because libinput found no devices inside the candidate filesystem. Providing a read-only bind of host `/run/udev` supplied device classification metadata; the subsequent launch remained active. No “ignore missing input” override was used. Cage detected WaveShare WS170120 but reported that it could not map it to an output device. Actual direct-session touch mapping remains unaccepted.

Cage selected HDMI-A-1 at 1024×600, approximately 59.852 Hz. A root diagnostic used `drmModeGetFB` and `DRM_IOCTL_MODE_MAP_DUMB` to read the active scanout buffer identified by `/sys/kernel/debug/dri/0/state`. The captured 1024×600 framebuffer visibly rendered the unchanged EntropyLab landing page, without Xorg/Openbox or a nested window. This proves direct KMS rendering, not physical finger input, GPU acceleration or the full application matrix. Earlier capture was black; startup-to-interactive timing remains unmeasured and the 15-second target is not accepted. Nonfatal missing-Xwayland, cursor-theme, accessibility-bus and DRM-lease messages remain in this exploratory configuration.

One settled candidate cgroup sample was 325,640,192 bytes (about 311 MiB); system available memory was 1499 MiB and swap was absent. This is not peak/PSS measurement or a controlled Firefox comparison. The direct session retained private networking and read-only system protection, but exposed devices through the seat broker and host device tree; device-access confinement needs a production-specific audit.

After the smoke, stopped candidate and seatd, restarted `rockos-dev`, checked all three development services and the pinned installed/runtime HTML hashes, and captured the restored Firefox warning screen. Cancelled the rollback timer and removed the temporary raw framebuffer. No boot files, kernel, host packages or persistent launcher settings changed.

#### Read-only wireless inventory

Used `dpkg-query`, `systemctl show`, `/proc/modules`, `/boot/config-$(uname -r)`, sysfs radio classes and installed module/firmware file counts on the running vendor Ubuntu baseline:

| Surface | Observed |
|---|---|
| Radio enumeration | No entries in ieee80211, bluetooth or rfkill sysfs classes; network interfaces were lo and eth0 |
| Radio modules | No matching wireless/Bluetooth/rfkill modules in the loaded-module inventory |
| ModemManager | Installed 1.18.6-1~ubuntu20.04.1; enabled and active |
| Bluetooth, wpa_supplicant, NetworkManager, avahi-daemon services | Not found/inactive |
| Avahi | Client/common libraries installed; this does not imply a running discovery daemon |
| Kernel options | BT, CFG80211, MAC80211 and RFKILL modular; WIRELESS/WLAN and Broadcom/Realtek WLAN vendor options enabled |
| Installed optional module trees | Bluetooth protocol: 5 files; wireless core: 1; mac80211: 1; wireless drivers: 31; Bluetooth drivers: 14 |
| linux-firmware | Version 1.187.39; 2697 file paths under /lib/firmware, summed apparent size 952,588,810 bytes; not all radio firmware and not a unique-block disk-use measurement |

Production direction: exclude ModemManager and unused radio/discovery userspace; build without Bluetooth/WLAN/rfkill support where dependencies permit; include only firmware required by verified display/storage/input hardware. Do not delete the entire firmware package blindly: non-radio consumers must be checked. Absence of currently attached radios is not enforcement against later USB adapters. Preserve USB HID touch/keyboard support and browser sandbox prerequisites. No packages, drivers or services were removed from the development baseline during this inventory; P42/P44 remain implementation and hardware-verification gates.

### Direct touchscreen routing investigation — 2026-10-27

The mapping message above is not proof of failed touch. Cage v0.3.1's [`map_input_device_to_output`](https://github.com/cage-kiosk/cage/blob/v0.3.1/seat.c) logs it at INFO when the device has no explicit output name; `handle_new_touch` still attaches that device to the cursor. Live udev classified the WS170120 as `ID_INPUT_TOUCHSCREEN=1`, with no explicit output assignment. The installed wlroots version was 0.20.2-1.

Ran another bounded direct DRM session with a 180-second rollback timer. Read actual device ABS/MT ranges (X 0–1024, Y 0–600, five slots), then injected two synthetic contact/release sequences through the WS170120 evdev node. The first contact opened the application warning; a second at the visible “I Understand” button advanced to the numeric acknowledgement screen. Active KMS framebuffer captures verified both transitions. No udev mapping override, compositor patch or application change was needed.

This verifies synthetic touch routing through the actual device's kernel/libinput/Cage/WPE path and the tested screen target. It does not verify physical sensor delivery, edge accuracy, scrolling, multitouch or completion of the acknowledgement. Physical finger acceptance remains open, but the INFO message alone is not a runtime blocker.

Stopped the candidate and seatd, restarted Firefox with all three services running and matching installed/runtime hashes, cancelled the timer, and removed the raw framebuffer. No persistent input settings changed.

### Three fresh-session startup checkpoints — 2026-10-27

A bounded systemd measurement job stopped Firefox, started the isolated seat broker, and launched/stopped three direct WPE sessions sequentially. Each launch recreated the RAM runtime directory/private profile. Captures were scheduled against `time.monotonic()` immediately before invoking `systemd-run`: at 15 and 60 seconds, read the active KMS scanout and candidate cgroup memory. No reboot or page-cache flush occurred, so these are fresh-session tests, not cold-boot measurements.

| Trial | 15-second surface | 60-second surface | 60-second MemoryCurrent |
|---|---|---|---|
| 1 | Black | Experimental-software warning rendered | 299,286,528 bytes |
| 2 | White/blank | Experimental-software warning rendered | 299,847,680 bytes |
| 3 | Black | Experimental-software warning rendered | 298,573,824 bytes |

Scheduled observations began at 15.015 seconds in all trials and 60.039–60.045 seconds at the later checkpoints; framebuffer acquisition adds overhead. All six service-state samples were active. The 15-second visible-interactive startup requirement **fails for this configuration in all three trials**. Rendering at 60 seconds is not an exact ready time or proof that all workflows are interactive. No peak-memory/CPU or workload-acceptance claim follows from these point samples. Do not lower the target to accept this runtime.

Live `/proc` inspection during the experiment found Cage, MiniBrowser, WPENetworkProcess and WPEWebProcess running as UID 1000 with NoNewPrivs=1 and network namespaces distinct from the host. WPEWebProcess had a nested PID namespace and Seccomp=2; Cage, MiniBrowser and WPENetworkProcess reported Seccomp=0. Bubblewrap processes were present. This is evidence of some effective confinement, not a complete sandbox audit; in particular, do not claim every browser process has a seccomp filter.

The measurement job completed successfully and restored Firefox in its `finally` cleanup. All three stock services and both application hashes passed `rockos-dev status`. Cancelled the fallback rollback timer after completion. Candidate startup performance remains a production selection blocker; investigate the cause before adopting or optimizing this stack. Physical-touch acceptance remains independent.

### Display wake versus WPE startup — 2026-10-28

After a new eMMC boot, started the manual stock launcher and captured the visible Firefox warning screen. Direct Xlib/Xext queries returned screen-saver timeout/interval 600 seconds, DPMS enabled with standby/suspend/off timeouts all 600 seconds, and initial DPMS level 0 (on). Forced DPMS level 3 (off), verified that state, then sent a synthetic contact through the WS170120 event device. DPMS returned to level 0 and the warning screen remained rendered. This reproduces a wake-on-touch mechanism consistent with the operator's pre-shutdown observation; it cannot retroactively establish the exact cause of that observation. No persistent display policy was changed.

Repeated a fresh direct WPE launch with fixed framebuffer/KMS observations and a synthetic contact immediately after the 15-second capture:

| Checkpoint | Surface | KMS enable/active | MemoryCurrent |
|---|---|---|---|
| 15.015 seconds, before contact | White/blank | 1 / 1 | 510,750,720 bytes |
| 16.001 seconds, after contact | White/blank | 1 / 1 | 515,162,112 bytes |
| 60.035 seconds | Application warning rendered | 1 / 1 | 569,778,176 bytes |

WPE's blank frame was being scanned out by an active display controller; the early contact did not immediately reveal the application. The 15-second failure is therefore not explained by the tested Firefox DPMS behavior. The exact application/rendering bottleneck remains unresolved. Memory accounting was higher than in the previous boot's runs; cgroup samples include charged cache and are not comparable PSS or proof of a leak.

The bounded job completed successfully, stopped candidate/seatd and restored Firefox. Verified all three stock services and installed/runtime hashes, cancelled the rollback timer and removed the temporary framebuffer/results files. No kernel, package, network or persistent launcher/input changes.

### Startup CPU localization — 2026-10-28

Ran another bounded fresh direct session with `/proc` process/thread CPU and wait-state samples at 5/15/30/45/60 seconds, plus active framebuffer captures. No application instrumentation or input was injected. Frames were black at 5/15 seconds, showed the application without the modal at 30 seconds, and showed the warning modal at 45/60 seconds. These are observation bounds, not exact readiness times or interaction acceptance.

| Checkpoint | Web-process cumulative CPU seconds | Web main-thread CPU seconds | Compositor-thread CPU seconds |
|---|---|---|---|
| 5 | 4.40 | 3.77 | 0.33 |
| 15 | 20.11 | 8.36 | 9.86 |
| 30 | 35.47 | 8.47 | 24.72 |
| 45 | 52.04 | 8.53 | 39.26 |
| 60 | 54.38 | 8.60 | 39.62 |

The compositor thread (kernel name truncated to `eadedCompositor`) was runnable at 15/30/45 seconds; the main thread was in `do_sys_poll` at those samples. Cage consumed only 0.15 cumulative CPU seconds by 60 seconds. This localizes most measured late-startup CPU work inside WPE's compositor, not Cage or sustained main-thread JavaScript execution. It is not yet a function-level profile.

The experiment explicitly uses `WLR_RENDERER=pixman` and `LIBGL_ALWAYS_SOFTWARE=1`. Web-process threads named `llvmpipe-*` were observed. Native kernel inventory shows `CONFIG_DRM_PANFROST` disabled, a vendor `/dev/mali0`, and `renderD128` bound to `rockchip-drm`, not a Panfrost GPU driver. Hardware acceleration in this separate Mesa userspace is therefore not established; merely removing the software override is not proof of GPU operation. No kernel or graphics-library replacement was made. The job restored stock services and matching application hashes.

Repeated the same bounded experiment with only `GALLIUM_DRIVER=softpipe` added to the candidate environment. At 5 seconds the frame was white; at 15 seconds the application was visible but the acknowledgement modal had not appeared; at 30/45/60 seconds the modal was visible. The compositor thread still consumed 10.26/25.26/40.25/47.27 cumulative CPU seconds at 15/30/45/60 seconds respectively. This run did not meet the complete 15-second warning/readiness target and did not eliminate sustained compositor CPU work. It does not establish that LLVM shader compilation alone caused the original delay. Renderer identity was not independently queried, so this is evidence for the environment-selected experiment, not a verified renderer benchmark.

The 15-second frame transiently displayed the application's ONLINE label despite the launch retaining `PrivateNetwork=yes`; that label is not network-reachability evidence. Actual attempted-network observation remains pending. No persistent rasterizer selection was adopted. Both profile jobs completed successfully and restored Firefox; stock service/hash checks passed, fallback timers were cancelled and temporary frames/results were removed. Retain the working baseline and continue with function-level compositor/graphics investigation rather than weakening the startup target or modifying upstream HTML.

### Native compositor stack sampling — 2026-10-28

Installed GDB 18.1 in the isolated Debian candidate root only. Bounded debugger services used a private network namespace and a 12-second runtime cap, with independent Firefox rollback. Initial attempts failed host-side executable lookup or could not resolve sandboxed library paths; launching through `/bin/sh` inside the candidate and setting a local GDB sysroot resolved shared-library stacks. GDB still warned about differing PID namespaces and initial target-path lookups, so these samples are not a complete thread/source-level audit.

At the 20-second checkpoint, a compositor-named thread was executing:

```
llvm::ScheduleDAGSDNodes::EmitSchedule
llvm::SelectionDAGISel::CodeGenAndEmitDAG
llvm::SelectionDAGISel::SelectAllBasicBlocks
llvm::SelectionDAGISel::runOnMachineFunction
llvm::MCJIT::emitObject
llvm::MCJIT::generateCodeForModule
llvm::MCJIT::finalizeObject
LLVMGetPointerToGlobal
libgallium-26.2.5-1.so
```

This directly observes Mesa/LLVM compilation during delayed startup. Other sampled compositor-named threads were waiting in libc/Gallium. Debugger attachment perturbs execution; this run is not startup timing acceptance. All bounded jobs restored Firefox and passed stock service/hash checks.

The installed MiniBrowser advertises `AcceleratedCompositing` and `HardwareAcceleration` feature switches. A fresh trial disabling only `AcceleratedCompositing` still showed blank frames at 5/15 seconds, page content at 30 seconds and the warning at 45/60 seconds; 60-second web-process CPU was 36.09 seconds. Matching 2.54.2 source inspection explains why this is not a complete GL bypass: `AcceleratedSurface::usesGL()` is true for composited rendering **or** enabled hardware acceleration. Testing the fully software/shared-memory path separately; no permanent settings adopted.

### CPU rendering and disconnected workflows — 2026-10-28

Disabling both features with `--features=-AcceleratedCompositing,-HardwareAcceleration` removed the observed slow GL startup path without modifying the pinned HTML or disabling the browser sandbox. In the first trial, the warning was visible at the 5-second checkpoint; at 60 seconds, cgroup memory was 154,513,408 bytes and cumulative web-process CPU was 8.18 seconds. The warning's background blur was absent: physical visual acceptance must explicitly cover this rendering difference.

Three further fresh sessions each displayed application content at 5 seconds, the warning at 15 seconds, and the numeric acknowledgement after synthetic touchscreen input at 16 seconds. These are scheduled observations, not exact ready times, cold boots, physical-touch acceptance or peak-memory measurements. No persistent runtime selection was installed.

A separate native session retained private networking and traced network syscalls from launch through public workflows. It exercised unchanged `file://` HTML:

- The public twelve-word `abandon`/`about` fixture derived the expected BIP84 first receive address and displayed its QR. QR decoding was not independently verified.
- Recovery-sheet export downloaded 10,814 bytes with fingerprint `73c5da0a` and private material explicitly omitted.
- Watch-only wallet export downloaded `entropylab-73c5da0a-watch-only-wallet.dat` (12,288 bytes). Read-only SQLite `PRAGMA integrity_check` returned `ok`; the `main(key BLOB PRIMARY KEY NOT NULL, value BLOB NOT NULL)` table existed. This does not establish Bitcoin Core import acceptance.
- A single-worker derivation grind over account 0 only, prefix `bc1qc`, completed one candidate with one match at `m/84'/0'/0'/0/0`, showing the public BIP84 address beginning `bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu`. This exercises a worker-backed function, not sustained-load performance.
- Fast synthetic typing could lag behind delivery; acceptance used settled visible field values, not sent-event counts.

Across 143 trace files, the syscall audit counted 29 sockets, 16 connects, 30 sendto calls and substantial sendmsg/recvmsg traffic, but no `AF_INET`/`AF_INET6` entries. This is observation of this bounded session, not a guarantee about every feature or future runtime. Browser/compositor and web-process network namespace identities differed. Import/file-chooser acceptance, the broader application matrix and complete production confinement remain open.

Selecting the application's End Session action closed MiniBrowser, its browser subprocesses and Cage. The candidate service subsequently reported `inactive/dead`, `Result=success`; `/run/rockos-runtime-test` was absent, including downloaded public fixtures and traces. This verifies transient-directory cleanup, not secure RAM erasure. Stopped the temporary input injector and seat broker, restored all three Firefox development services, verified installed/runtime application hashes and cancelled the rollback timer. No boot, kernel, network-access or persistent launcher changes were made.

Started a separate physical-review session afterward, with the same two feature switches and a 30-minute Firefox rollback timer. The first launch failed because the temporary command used `/usr/bin/seatd`; the journal identified the missing executable. Corrected it to the previously working `/usr/sbin/seatd` and relaunched. This is a temporary hardware-review session, not a persistent launcher change.

Operator physical acceptance: all four requested checks passed in the CPU-rendered WPE session: finger activation of the warning, numeric acknowledgement using an external keyboard and touch confirmation, finger scrolling and tapping tabs/fields/dropdowns, and warning readability without background blur. Operator described the session as “Very responsive overall.” This accepts those physical interaction/visual checks, not measured latency or the complete production runtime.

USB keyboard hotplug remains a known failure: the operator plugged in a Logitech USB keyboard after launch but received no input. Linux enumerated it as event3/event4/event5. After restarting the candidate with the keyboard attached, Cage and seatd had those devices open and the numeric acknowledgement field visibly contained the entered digit. Restart is a workaround; no hotplug root cause or permanent fix is established.

### Keyboard hotplug isolation repair — 2026-10-28

Compared host `udevadm monitor --udev --subsystem-match=input` with the same command entered into the candidate network namespace. Triggering a change notification for the enumerated keyboard's event3 produced an event on the host monitor but none in the candidate. The shared `/run/udev` database permits initial device enumeration; it does not deliver host netlink notifications into a private network namespace.

Changed only the temporary launch arrangement:

- Removed the candidate service's `PrivateNetwork=yes`, allowing Cage to receive host udev events.
- Added `RestrictAddressFamilies=AF_UNIX AF_NETLINK` to the service. It applies to Cage and descendants; it does not expose an IP-enabled compositor.
- Wrapped MiniBrowser (after Cage's `--`) in `/usr/bin/bwrap --unshare-user --unshare-net --die-with-parent --bind / / --dev-bind /dev /dev --proc /proc --`. These paths are inside the existing systemd candidate root. Kept `NoNewPrivileges=yes`, strict system protection, the RAM runtime directory, memory limit and both disabled acceleration features. WebKit's own sandbox remains enabled.

Native smoke evidence:

- WPE rendered the unchanged warning on HDMI.
- Created a synthetic keyboard through host uinput **after** Cage started. Cage and seatd acquired its event6 descriptor without restarting. Its digit `8` appeared in the acknowledgement field and enabled confirmation.
- Removed the keyboard; both processes released event6. Recreated it and entered `9`, visibly disabling confirmation. Cage retained the same PID throughout attachment, removal and reattachment.
- Cage shared the host network namespace; MiniBrowser had a different namespace with no IPv4 routes; WPEWebProcess had another namespace. All three reported `NoNewPrivs=1` and `Seccomp=2`.
- A separate UID-1000 smoke process using the same systemd address-family filter successfully created AF_UNIX/AF_NETLINK sockets; AF_INET, AF_INET6 and AF_PACKET socket creation failed with errno 97. This tests the filter on the board, not syscall injection into the browser. An initial attempt to run this Python probe inside the candidate failed because that root does not contain Python; no packages were installed to work around it.

Stopped the synthetic keyboard helper and removed its socket/capture. Left the corrected WPE session at an empty acknowledgement field for physical USB unplug/replug verification, with the existing Firefox rollback timer active. Actual USB reconnection remains operator acceptance; uinput proves compositor hotplug delivery but not the USB transport. No persistent production launcher or boot setting changed. This repair does not close broader confinement, import or application-workflow gates.

Operator subsequently confirmed the physical USB hotplug test passed in the corrected session. Keyboard reconnection no longer required restarting WPE. This closes that physical hotplug check, not broader production confinement or runtime selection.

### Native file chooser acceptance failure — 2026-10-28

Restarted the corrected isolated WPE candidate for a clean session, completed the acknowledgement with synthetic public input, and opened PSBT Inspector. Activating `Upload .psbt File` by touch and then keyboard Enter left the same form visible; no chooser appeared and no file was imported. This is a failed file-import acceptance check, not a successful import through the text-entry fallback.

Matching WPE 2.54.2 source explains the result: `Source/WebKit/UIProcess/API/wpe/WebKitWebViewWPE.cpp:49-52` implements `webkitWebViewRunFileChooser` by returning `FALSE`; the MiniBrowser WPE sources contain no `run-file-chooser` handler. The shared GLib API documentation's default GTK dialog description does not establish WPE behavior. The same WPE file also returns `FALSE` for the default script-dialog handler; application dialog compatibility needs a separate runtime check, not an assumption based on the rendered HTML acknowledgement.

Runtime-selection tradeoff: retain WPE and maintain a RockOS browser-shell chooser via the WebKit request API, or compare a fuller browser runtime with built-in file dialogs before committing to the shell. Neither option permits modifying the pinned EntropyLab artifact, silently dropping imports, arbitrary filesystem exposure or bypassing sandboxing. Existing performance and physical-input passes do not close this gap.

Stopped the candidate, seat broker and synthetic input helper; removed the helper socket/capture and cancelled the rollback timer after restoring Firefox. All three development services were running and installed/runtime hashes matched the pin. No persistent runtime or boot changes.

### Isolated Chromium comparison — 2026-10-28

Operator approved a fuller-browser comparison, not a permanent switch away from WPE. Installed Debian arm64 Chromium 156.0.8078.47-1 and its dependencies only in `/var/tmp/rockos-runtime-candidate`; vendor Ubuntu packages, boot configuration and the pinned application were not replaced. Chromium reported `156.0.8078.47`; GTK was `3.24.52-3`. These sid packages are exploratory, not a production package lock.

Launched Chromium under the same Cage/seatd candidate with native Wayland, `--disable-gpu`, a fresh RAM-backed user-data directory and kiosk mode. Retained the split compositor/browser network isolation, `NoNewPrivileges`, socket-family restrictions and browser sandbox; no `--no-sandbox` flag was used. Observed Chromium processes had `NoNewPrivs: 1`, `Seccomp: 2`, separate network namespaces and empty route tables. This is boundary evidence, not a complete sandbox or network-attempt audit.

On physical 1024×600 HDMI, synthetic touch opened Chromium's GTK file chooser. Selected a public 187-byte binary PSBT generated from `test/fixtures/psbt/locktime-rbf.b64` (SHA-256 `4dd0ad4f5eb5658fa2e09c5c3307a852a4ad66f132b72e7647c2f86679455440`). The unchanged application imported it and displayed one claimed 42,000-sat input, one 40,000-sat output, a 2,000-sat unverified fee and a completed BIP-174/consensus cross-check. The application correctly retained incomplete-analysis warnings; successful parsing does not authenticate previous-output claims.

After import, candidate `MemoryCurrent` was 284,831,744 bytes (about 272 MiB); `/proc/swaps` listed no swap devices. This workload sample is neither idle nor peak memory and is not directly comparable to WPE's warning-screen sample. Native chooser capability is established, but physical finger acceptance, restricted transfer-media access, cancellation/error paths and the broader application matrix remain open.

Three fresh-session trials captured KMS frames at 5, 15 and 60 seconds. All showed application content at 5 seconds, but the warning was absent or still transitioning in those early frames; all showed the fully rendered warning with background blur at 15 and 60 seconds. These scheduled observations are not exact readiness times, cold boots or physical-response measurements.

| Trial | MemoryCurrent at 5 s | At 15 s | At 60 s |
|---|---:|---:|---:|
| 1 | 281,145,344 B | 266,493,952 B | 231,370,752 B |
| 2 | 255,963,136 B | 267,137,024 B | 231,870,464 B |
| 3 | 282,267,648 B | 267,710,464 B | 232,136,704 B |

The 60-second warning samples were about 221 MiB, versus about 147 MiB in the earlier CPU-rendered WPE sample. Chromium provides a working native chooser and preserves blur, but these checkpoints show no startup advantage over the accepted CPU-rendered WPE path. WPE remains the leading candidate pending the operator's runtime-maintenance choice: implement a controlled chooser in the RockOS WPE shell, or accept Chromium's larger runtime and continue its physical/functional acceptance.

The measurement harness stopped the candidate and seat broker and restored Firefox. All three development services were running and installed/runtime application hashes matched the pin. Cancelled the rollback timer after restoration; removed temporary input socket, public fixture runtime directory and measurement captures. No permanent launcher, kernel or boot changes.

### Dual-artifact compatibility assessment — 2026-10-28

Runtime selection remains withheld. Tested the unchanged pinned v1.0.0 release separately from the retained experimental keyboard HTML, SHA-256 `f47cf4beafac80407ff43b545725b2745ee35224e3bf5f831b390f8f3fef9d04`. No application rebuilding, script injection or cryptographic changes were used.

Additional native WPE release checks exercised PSBT inspection and editing, clipboard copy/paste, BIP85 child derivation, silent-payment receive generation and multisignature derivation. Public PSBT claims were 42,000 sats input, 40,000 sats output and 2,000 sats fee. Independent embit derivation from the public `abandon` × 11 + `about` mnemonic produced BIP85 24-word child index 0 fingerprint `c2f2dd51` and the same sorted 2-of-2 native-Segwit multisignature address decoded from the rendered QR. An independent ZXing decoder also read the rendered silent-payment QR; decoding alone does not independently validate that address's derivation. End Session removed the transient runtime directory; Firefox was restored between artifact assessments.

MiniBrowser's `g_file_new_for_commandline_arg` conversion drops the query from `file:///opt/entropylab-osk-compat.html?osk=1`; a local Gio check reproduced this. A temporary external landing-page link preserved the opt-in query without changing the fork HTML. WPE then displayed the numeric dock with the prompt, field and confirmation above it, but injected touchscreen taps on digits and Hide did not change the field or dismiss the dock. The event-level cause is not established. This fails the tested fork input path; rendering the keyboard is not acceptance.

The identical fork HTML under isolated Chromium accepted injected touchscreen digits. Incorrect input kept confirmation disabled; backspace cleared the field; the requested digit enabled confirmation; tapping confirmation dismissed the modal while the dock was open. PSBT text entry accepted lowercase and uppercase OSK input and Hide. A public PSBT loaded in the editor; two OSK backspaces changed its output from 40,000 to 400 sats across rerenders, with claimed fee recalculated to 41,600 sats. Two OSK zero taps restored 40,000 sats and the 2,000-sat fee without refocusing. These are native HDMI/browser checks using synthetic input, not operator physical-finger acceptance.

Neither runtime has full application or fork acceptance. WPE still lacks the file chooser in this launcher and fails the tested fork touchscreen keypad path. Chromium's bounded passing checks do not certify all signing, journal, vault, import/export, specialized keyboard or session-cleanup paths. Production confinement and restricted transfer-media policy remain separate gates.

Chromium fork End Session closed the browser/compositor: candidate service reported `inactive/dead`, `Result=success`, and `/run/rockos-runtime-test` was absent. Stopped the helper and seat broker, restored Firefox, verified all three development services and installed/runtime release hashes, then cancelled the rollback timer. Removed staged fork/landing HTML and temporary input socket/capture. Restored stock warning was visible on HDMI. No persistent launcher, application or boot changes; transient-directory removal is not secure memory erasure.

Remaining acceptance matrix: release signing/verification and nonce analysis, journal encryption/import/export, vault controls, complete format/error/cancellation coverage for file transfer, specialized entropy keyboards and broader derivation modes need native checks beyond the bounded runs above. Fork physical review must cover numeric acknowledgement (incorrect/correct/delete), full text/case/space/newline, derivation-path and decimal editing, specialized-keyboard exclusions, modal scrolling, dynamic multisig/editor fields, and End Session. Existing workstation tests or source inventory do not substitute for these board checks. Do not choose a production runtime from this assessment alone.

Fork attribution limitation: the tested retained HTML still stamps footer commit `39f6ec030f38e347403bdf480c0c45e9b811167a`, while the branch ledger names tip `3a44235`. Its observed SHA-256 is the `f47cf4be…` digest above, not the older documented `9050a36c…` artifact. The measured modal reservation is present in these bytes, but no reproducible tip-to-artifact rebuild was performed in this assessment. Treat acceptance as hash-specific, not proof that a clean build of the branch tip has identical bytes.

### Matched resource comparison and touch-event isolation — 2026-10-28

Compared WPE 2.54.2 and Chromium 156.0.8078.47 in sequential fresh candidate sessions on the same board, Cage/seatd, software rendering, sandbox and unchanged release HTML. Both decoded the same public PSBT and edited its 40,000-sat output to 39,000 sats. Measurements cover the candidate service cgroup (including its compositor), not whole-system memory or browser executable size. The seat broker and synthetic-input helper are outside that group. No swap devices were listed.

| Checkpoint | WPE | Chromium |
| --- | ---: | ---: |
| Settled warning memory | 170.6 MiB | 220.5 MiB |
| After transaction edit memory | 178.5 MiB | 243.7 MiB |
| Session memory high-water mark | 185.8 MiB | 287.4 MiB |
| PSBT-entry/decode observation window CPU | 10.81 CPU seconds / 21.00 wall seconds | 16.37 CPU seconds / 19.05 wall seconds |
| Post-edit idle CPU, one-core equivalent | 0.44% over 33.27 seconds | 1.08% over 31.65 seconds |
| Memory-controller failure count | 0 | 0 |

WPE used about 65 MiB less memory after editing and its session high-water mark was about 102 MiB lower. CPU windows include synthetic typing, UI interaction, captures and remote-command delays; they are not isolated decoder timings or equal-duration throughput benchmarks. One small-transaction session per runtime does not establish sustained CPU, large-import/worker/signing peaks, thermal behavior or long-session growth. The earlier approximately 147-MiB WPE warning sample is not substituted for this run's 171-MiB sample.

A separate local diagnostic HTML (no EntropyLab code) logged touch/pointer/mouse/click events for three buttons: normal, cancelled `pointerdown`, and cancelled `mousedown`. Identical native synthetic touchscreen taps produced click counts **1/0/1 in WPE** versus **1/1/1 in Chromium**. In WPE the cancelled-pointer button received touch pointerdown/up and touchstart/end but no click; both other buttons worked. This isolates the fork failure to cancelled-pointerdown click delivery, not missing touchscreen input or failed keyboard initialization. The fork's `src/js/general-osk.js:148-155` cancels pointerdown to retain focus and activates keys via click, matching the failing diagnostic.

[Playwright issue 43569](https://github.com/microsoft/playwright/issues/43569) independently reports the same event sequence in its WebKit integration. Its comments explicitly limit the result to that integration; it is corroboration, not proof that all Safari/WebKit platforms share the failure or that a released WPE fix exists. [WPE/GTK issue 311544](https://bugs.webkit.org/show_bug.cgi?id=311544) concerns suppression of compatibility mouse events, not verified restoration of click. No patched engine or newer packaged WPE was tested.

Decision: retain WPE's measured resource advantage as meaningful, but do not select it on memory alone. An unchanged-fork WPE route now needs a verified runtime-level touch correction in addition to file selection and query-preserving launch. Injected JavaScript click fallbacks would change application execution and trusted-input semantics; do not use them. Chromium avoids those observed blockers but still needs the remaining functional and physical acceptance matrix above. Keep Firefox as the working baseline; neither candidate is selected for production.

Restoration: stopped the candidate, seat broker and synthetic-input helper, restarted Firefox and verified the three development services plus installed/runtime hashes against the release pin. The stock warning was visibly restored on HDMI. Cancelled the rollback timer after restoration; removed diagnostic HTML from host/candidate, input socket and capture; candidate runtime directory was absent. No permanent launcher, application, kernel or boot changes.

### Firefox baseline touch-scrolling repair — 2026-10-28

Operator reported that the restored Firefox session selected text when dragging the main content instead of scrolling; the narrow scrollbar remained usable. Live Firefox 136.0 service environment lacked `MOZ_USE_XINPUT2`. Xorg/libinput classified WaveShare WS170120 as TOUCHSCREEN (event2), so the device was not missing or misclassified.

Added `--setenv=MOZ_USE_XINPUT2=1` to the Firefox invocation in `scripts/rockos-dev`, installed the launcher and restarted the development session. The running service environment confirmed the setting. Native injected touchscreen taps opened/completed the acknowledgement (public digit entered through the keyboard device). A native event2 swipe from (500,550) to (500,180), away from the scrollbar, moved the main page from its introduction to seed-length/dice settings with no visible text selection. HDMI captures verified before/after content. This proves the injected native-touch path; operator physical-finger acceptance remains pending. EntropyLab bytes and boot configuration were unchanged.

### Chromium functional qualification — 2026-10-28

**Not accepted for production:** native testing found contradictory nonce-reuse verdicts in the unchanged pinned v1.0.0 application. Chromium 156.0.8078.47 ran in the existing isolated Cage/seatd candidate with a RAM-backed profile and timed Firefox rollback. HTML SHA-256 remained `bdf048ebbf9286a3b18998f28e1cccef1f9f9a0284a880c1864875f903adeb8d`. No application instrumentation, rebuilding or byte changes. Interactions used synthetic native input and actual HDMI captures, not physical-finger acceptance.

Observed workflow results:

- Native PSBT chooser cancellation returned to the application. A truncated binary containing only `70736274ff` was rejected; a subsequent valid public binary PSBT imported successfully.
- Nonce-history upload of `{}` reported “Unsupported nonce history format or version.” A valid history exported from this session was subsequently cleared and reimported through the native chooser: “Loaded 1 nonce history record(s); 1 record(s) are now in memory.”
- An independently signed P2WPKH PSBT using public test scalar 7 matched RFC 6979. The application correctly noted the high-r signature and possible Bitcoin Core grinding.
- Changing that signed transaction's output from 900 to 899 sats without resigning produced “This signature does not verify against the reconstructed input digest.” History comparison reported only *possible* reuse because one signature did not verify.
- A two-input PSBT with valid signatures using the same public key and fixed nonce produced a red **“Reused nonce detected for the same public key”** warning **and a green “No repeated ECDSA nonce r values were found for the same public key in this PSBT”** simultaneously. This contradictory security result blocks acceptance; it is not a passing reuse check. Both signatures were independently verified using embit 0.8.0 before import. [Native screenshot](nonce-reuse-20261028.png).
- Clearing history disabled its download/clear buttons and reported that memory history was cleared, but an adjacent status still said “The current records are now in memory.” This is a separate misleading status observation, not evidence of secure erasure.
- With public BIP39 `abandon` × 11 + `about`, native watch-only sheet and wallet.dat downloads succeeded. The 12,288-byte SQLite wallet passed `PRAGMA integrity_check`; its record types contained no private-key records. All eight external/internal descriptors had independently valid checksums and public account xpubs matching embit derivation for purposes 44/49/84/86. The sheet's four first receive addresses independently matched; the mnemonic, xprv and master private scalar were absent from that public export. This is not Bitcoin Core import acceptance.
- Browser processes had separate network namespaces with no routes, `NoNewPrivs: 1` and seccomp filtering. These spot checks do not replace production confinement or restricted-removable-media acceptance.

Reproducer for the contradictory verdict: open PSBT → Nonce Inspector, enter public scalar 7 as 64 hexadecimal digits in Session key, and import the following PSBT hex (whitespace removed). The public fixture has two 1,000-sat claimed inputs, one 1,800-sat output, key 7 and fixed nonce `1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef`. SHA-256 of its 419 binary bytes: `b3f9a1ac01e61e6475b912bb713df57c880c7e05b399ffd02503d23529db75b4`. Never use this key or fixed nonce for funds.

```text
70736274ff01007b020000000211111111111111111111111111111111111111111111111111111111111111110000000000
fdffffff11111111111111111111111111111111111111111111111111111111111111110100000000fdffffff0108070000
000000001600145dedfbf9ea599dd4e3ca6a80b333c472fd0b3f69000000000001011fe8030000000000001600145dedfbf9
ea599dd4e3ca6a80b333c472fd0b3f692202025cbdf0646e5db4eaa398f365f2ea7a0e3d419b7e0330e39ce92bddedcac4f9
bc483045022100bb50e2d89a4ed70663d080659fe0ad4b9bc3e06c17a227433966cb59ceee020d022009ae63591172a7db6a
050b61556864444eab9d17e6e597e16d4c60a86db25b95010001011fe8030000000000001600145dedfbf9ea599dd4e3ca6a
80b333c472fd0b3f692202025cbdf0646e5db4eaa398f365f2ea7a0e3d419b7e0330e39ce92bddedcac4f9bc483045022100
bb50e2d89a4ed70663d080659fe0ad4b9bc3e06c17a227433966cb59ceee020d02200f297d9e5ca56440400935014003ec83
b30dca079259324c42b457a957165cf3010000
```

Scope corrections: the pinned HTML's workspace navigation explicitly says “Lightning and Journal are held back” (line 3292), matching the live board navigation. Journal encryption/import/export therefore has no supported entry in this release; hidden controls were not exposed or programmatically invoked. Earlier plans overstated this as an available qualification workflow. Signature creation likewise must not be conflated with inspection of externally signed transactions. No signing claim follows from the nonce checks above.

The passphrase vault is the masked BIP39 input implementation, not a standalone unlock/lock screen. On the actual Key Station surface, entered public `tesx`, backspaced and entered `t`: four masked characters yielded fingerprint `871e1865`, independently matching BIP39 with passphrase `test`. Show passphrase revealed `test`; hide followed by select-all/delete restored the empty field and base fingerprint `73c5da0a`. This verifies editing, reveal/hide and clearing behavior, not memory-forensic erasure.

Restoration: application End Session closed the candidate (`inactive/dead`, `Result=success`) and `/run/rockos-runtime-test` was absent, including its generated fixtures and downloads. Stopped the seat broker/input helper, restored Firefox with `MOZ_USE_XINPUT2=1`, verified all three development services and installed/runtime HTML hashes, and visually observed the stock warning on HDMI. Cancelled the rollback timer and removed the transient input socket/capture. No persistent browser selection, application, kernel, boot or storage changes.

Remaining acceptance is not closed: the contradictory security verdict needs an upstream application correction and qualification of a separately pinned artifact, not a RockOS HTML patch. This run does not cover Jade hardware transcripts, every transaction/script type, large workloads, restricted-media policy, physical touchscreen acceptance or a production confinement audit. Firefox remains the development baseline; Chromium and WPE remain unselected.

### Firefox physical touch acceptance — 2026-10-29

Operator returned to the panel and reported “all those tests passed” for the restored Firefox baseline: warning acknowledgement, finger swipes up/down in main page content away from the scrollbar, scrolling rather than text selection, and normal control taps. This closes physical acceptance of the `MOZ_USE_XINPUT2=1` scrolling repair. Evidence is the operator report, not a new automated run. It does not qualify Chromium, the experimental on-screen-keyboard fork, or production confinement; the nonce-verdict blocker remains open.

### Chromium physical touch acceptance — 2026-10-29

Operator reported all six physical checklist steps passed and described “The whole experience was very smooth, good scrolling.” Scope: touch acknowledgement with external-keyboard digit entry, main-content finger scrolling without text selection, tabs/fields/dropdowns, native file-picker cancellation and continued usability, selection of the public 187-byte PSBT (42,000-sat claimed input / 40,000-sat output / 2,000-sat fee with incomplete-analysis warnings), and End Session. This was unchanged pinned v1.0.0 under temporary Chromium, not the experimental keyboard artifact.

Post-test service observation: candidate `inactive/dead`, `Result=success`, and runtime directory absent. The subsequent redundant stop found the transient candidate unit already unloaded. Stopped seat broker, restored Firefox, verified all three development services and installed/runtime hashes, visually checked the warning screen, and cancelled the rollback timer. No persistent runtime selection or boot/application changes. Physical results are operator evidence, not repeated automated tests.

Chromium is now the preferred candidate for continued qualification on compatibility and physical usability evidence, not a selected production runtime. Experimental keyboard physical acceptance, heavier workload resource checks, production confinement and the application nonce-verdict blocker remain open.

### Experimental keyboard physical acceptance — 2026-10-29

Operator reported “all tests passed” for the temporary Chromium keyboard session. Checklist: touch-only wrong acknowledgement digit, backspace, correct digit and confirmation with unobscured modal controls; lowercase/uppercase, space, newline and backspace in PSBT Editor; Hide/reopen and scrolling with the keyboard visible; public PSBT output edit from 40,000 to 39,000 sats with 3,000-sat fee and no missed/duplicated digits or lost focus; End Session.

Acceptance is specific to retained experimental HTML SHA-256 `f47cf4beafac80407ff43b545725b2745ee35224e3bf5f831b390f8f3fef9d04`, launched with `?osk=1`, not the stock release or a reproducible build of the branch tip. The earlier artifact-attribution limitation remains. Initial review timed out safely to Firefox; the test was reopened with a 60-minute rollback and later restarted at operator request before the passing report.

After the report, candidate was `inactive/dead`, `Result=success`, and runtime directory absent. Stopped seat broker, restored Firefox, verified all three services and installed/runtime release hashes, and observed the settled warning on HDMI (initial startup capture was black). Cancelled rollback and removed staged experimental HTML. No permanent application, browser-selection or boot changes. Physical checklist evidence is the operator report; heavier workloads, production confinement, artifact provenance and nonce-verdict correction remain separate gates.

### Keyboard rebuild and larger Chromium workloads — 2026-10-29

Built the experimental `osk-v1-durable` checkout at `3a442354c3028a1bc6b78866b67b88a525e8ab36` twice with `node scripts/build.mjs --out <separate-temporary-directory>`. Both 6,921,024-byte HTML outputs had SHA-256 `83ebd32736e9370c348ad3dd17f267da651d1973509c0fe9ee0723e9bf4856f6`. The retained physically tested artifact (`f47cf4be…`) is not that exact build: its footer and LifeHash identify `39f6ec030f38e347403bdf480c0c45e9b811167a`, and its service-worker cache token differs. Normalizing those commit labels and cache token made the HTML bytes equal. This bounds the discrepancy; it does not retroactively make the old hash reproducible from the branch tip.

The new hash was separately staged under temporary Chromium with `?osk=1` and verified on the board. Native injected touch opened its numeric keypad; wrong digit `1` left confirmation disabled, backspace followed by required digit `2` enabled it, and confirmation opened the application. Modal controls remained above the keypad. End Session exited successfully and removed the runtime directory. This is a bounded native smoke, not a repeat of the operator's full physical checklist on the new hash.

Larger workloads used the unchanged pinned v1.0.0 release, isolated Chromium/Cage, software rendering and the existing 900M cgroup limit. Measurements below are whole candidate-service cgroup v1 memory/current/high-water and `cpuacct.usage`, not browser-process RSS. CPU deltas include surrounding UI activity; observation windows are not precise operation latency or throughput benchmarks.

| Workload | Post-operation memory | Session high-water at sample | CPU delta / observation window |
| --- | ---: | ---: | ---: |
| Native import/render, 100-input public PSBT | 265.68 MiB | 296.28 MiB | 1.931 CPU s / 6.212 s |
| Native import/render, 1,000-input public PSBT | 300.25 MiB | 305.78 MiB | 5.696 CPU s / 9.325 s |
| Large-result idle observation | 305.24 → 313.36 MiB | 313.61 MiB at end | 0.377 CPU s / 33.300 s |
| Four-worker finite passphrase search | 292.59 MiB | 334.22 MiB | 15.695 CPU s / 9.181 s |

All samples had `memory.failcnt=0`. The 334.22 MiB high-water was already reached before the worker launch during key/UI preparation; do not attribute that peak to workers alone. Host `MemAvailable` was 1,546,456 kB after the worker observation. The short idle window is not a leak/soak test.

Reproducible PSBT construction: embit `PSBT(Transaction(...))`, N inputs with txid bytes `i+1` encoded as 32-byte big-endian values and vout index 0; each input has a 42,000-sat witness UTXO with script `0014` + twenty `22` bytes. One output pays `40000*N` sats to script `0014` + twenty `11` bytes. N=100 serialized to 7,653 bytes, SHA-256 `aff66e4630488e5423dc70e104663709014df7b980277dddcc7dc8a5a96666aa`; N=1,000 serialized to 76,055 bytes, SHA-256 `289d85db27a916c1ec8642936649f8c1065a6cb9db800eca773add40819f23ea`. These are synthetic unsigned transactions, not independently authenticated funding data.

Worker setup: public BIP39 `abandon` ×11 + `about`, empty base passphrase, derived key fingerprint `73c5da0a`; Vanity Address existing-key passphrase search, Native SegWit P2WPKH, custom characters `zzzz`, passphrase length 8, start counter 0, range 1,000, four workers, stop-on-first-match unchecked. Native display reported “Range complete: 1,000 candidates, 0 matches. Next counter: 1000.” This exercises bounded worker completion, not independent verification of every searched candidate.

Restoration: stopped seat broker and input helper; restored Firefox and verified all three development services plus installed/runtime pinned-release hashes. Observed the stock warning on HDMI. Cancelled the rollback timer; removed staged rebuilt HTML, transferred fixture and transient input/capture files. Temporary local build outputs were removed. No permanent browser selection, application, boot or storage changes. Chromium remains preferred for continued qualification; production confinement, full workflow coverage and the independent contradictory nonce-verdict blocker remain open. These larger workloads were not rerun on WPE and do not establish a new matched-runtime comparison.

### Chromium runtime confinement qualification — 2026-10-29

Implemented and installed `scripts/rockos-chromium` as `/usr/local/bin/rockos-chromium` on the development board. This is a manual, bounded runtime qualification, not an offline production image or permanent browser selection. The unchanged v1.0.0 HTML remained pinned to SHA-256 `bdf048ebbf9286a3b18998f28e1cccef1f9f9a0284a880c1864875f903adeb8d`. Public fixtures only; no boot, eMMC layout, network-access or application changes.

Runtime contract:

- Root-owned launcher/pin/runtime inputs; dedicated non-login `rockos-kiosk` account. Preflight rejects enabled swap, a core pattern other than `/dev/null`, unsafe ownership/modes and HTML hash mismatch. It does not change host swap or crash policy itself. The existing administrator-supplied Debian runtime under `/var/tmp/rockos-runtime-candidate` remains a trusted development dependency, not a reproducible production rootfs.
- Root seatd broker, unprivileged Cage compositor, and separate bubblewrap browser namespaces. Browser sees read-only `/usr`, selected configuration and immutable application payload, private `/proc`/minimal `/dev`, RAM-only home/profile/downloads/tmp, and only the compositor's Wayland socket. Host credentials, block devices, input/DRM nodes, seatd and system D-Bus are not exposed to the browser.
- Systemd address-family filtering denies Internet sockets; browser additionally has its own network namespace. Cage retains host udev netlink for input hotplug, while IP sockets remain denied. Broker has a private network namespace. Chromium's sandbox remains enabled; observed renderers had seccomp enabled and distinct namespaces.
- `NoNewPrivileges`, bounded device/capability access, native syscall architecture, forbidden privileged syscall groups, 900M compositor/browser memory limit and 256-task limit. Browser/compositor stdout and stderr go to null; core dumps and Chromium crash reporting are disabled. This does not hide systemd lifecycle metadata.
- Browser mutable state disappears when its namespace exits. `BindsTo`/`After` plus broker `StopWhenUnneeded` stop seatd on normal or abnormal Cage exit. The remaining root-only broker directory, immutable payload and volatile unit definition are removed by `stop`; they contain no browser profile/download state. `stop` is required before a subsequent `start`. Discard is not secure RAM erasure.

Native board evidence:

| Exercise | Observed result |
| --- | --- |
| Real browser pre-exec checks | IPv4/IPv6 socket creation denied; forbidden host surfaces absent; `/usr` write rejected; zero effective capabilities and `NoNewPrivs=1`; report hash matched the pin |
| Administrator-entered namespace probes | Writes to HTML and `/etc/passwd` denied; host SSH credentials, eMMC, DRM/input, seatd, D-Bus, X11 and `/proc/1/root/run/seatd.sock` hidden; seatd/D-Bus connections failed; IPv4/IPv6 routes unavailable; remount failed |
| Native UI | Warning acknowledgement, GTK chooser cancellation/recovery, public PSBT import and analysis, RAM-only download and End Session worked on HDMI |
| Download integrity | `inspected.psbt`: 187 bytes, SHA-256 `4dd0ad4f5eb5658fa2e09c5c3307a852a4ad66f132b72e7647c2f86679455440`; byte-identical to public input; native fee display was 2,000 sats, explicitly unverified |
| Input hotplug | Synthetic keyboard recreation reached the live application after preserving Cage's host udev netlink; not a new operator physical-touch acceptance run |
| Crash/restart | SIGKILL of service main process removed browser runtime, stopped broker and removed its socket; `stop` then `start` succeeded; public crash canary absent in fresh private home |
| Normal exit | Native End Session left browser and broker inactive/dead with `Result=success`; browser runtime and broker socket absent |
| Fail-closed integrity | Isolated root-owned temporary fixture exercised the real artifact loader: altered HTML and writable pin rejected; live `start` rejected an already active session without replacing it |

The administrator namespace probes do not inherit the service's seccomp filters. Their route-denial results establish namespace isolation; socket-creation denial is established separately by the verifier executed in the actual browser launch path. Neither check is a comprehensive kernel/browser exploit audit.

Lifecycle fixes found during the run: an `ExecStopPost=systemctl` inside the confined service could not reach the host manager; replaced it with dependency-owned broker teardown. Systemd 245's implicit `RuntimeDirectory` bind overlapped the broker's `/run` bind and broke a repeat launch; broker socket directory is now launcher-owned, without that overlapping mount. Correct socket group/mode is established before Cage starts. Final policy passed forced-crash/restart and normal End Session after these fixes.

Manual interface: `sudo rockos-chromium check`, `start`, `status`, `stop`; `--root /absolute/runtime/root` overrides the development root. Install the script root-owned and executable; the root must provide Chromium, bubblewrap, Cage, seatd and Python 3, and the host must have the dedicated non-login account. `check` is preflight only; start additionally exercises the in-boundary verifier. An existing Firefox session must be explicitly stopped, not silently displaced. On this Ubuntu host, `check` intentionally rejects the restored piped crash handler. For this qualification only, the original core pattern was saved in `/run`, changed to `/dev/null`, and protected by a timed Firefox/core-policy rollback. Do not bypass this guard or treat the current development host as production-safe.

The manual interface now refuses all actions while the standalone kiosk's
ownership marker exists, and shares its nonblocking operation lock with
standalone preparation/cleanup. Use the standalone service controller for
standalone sessions; manual `stop` must not remove their shared volatile paths.
Existing installed launchers/images are not upgraded by this source change.

Restoration verified: Firefox/Xorg/window-manager services running, installed and runtime application hashes matched, `MOZ_USE_XINPUT2=1` preserved, stock warning visible on HDMI. Original host core pattern restored byte-for-byte; rollback timer/input helper stopped; temporary probes, diagnostics, canaries, staged launcher and generated unit/payload/socket directories removed. No Chromium processes remained. The root-owned launcher and dedicated account remain for repeat qualification; the candidate root gained Python 3 as a launcher dependency.

Remaining production gates: immutable/reproducible boot image and runtime provenance, system-wide offline policy with no development SSH/credentials, production swap/hibernation/core/logging policy, power-loss/residue and sustained-load testing, controlled transfer-media import/export, full workflow and physical qualification under the final image, and the independent contradictory nonce-verdict defect in the upstream application. Transfer media remain inaccessible; this session does not accept a usable removable-media workflow or certify the appliance for real secrets.

### Minimal-rootfs prerequisites and vendor DTB reconstruction — 2026-10-29

Read-only live continuation: SSH succeeded; `sudo -n true` reported that a password is required. No credentials were requested or stored. Firefox/Xorg/Openbox remained running; no service, network, boot, storage or kernel changes were made. `systemctl --plain list-units --type=service --state=running` listed 26 services, including ModemManager, multipathd, snapd, udisks2, SSH, logging and network services. `lsmod` included camera/V4L2, Btrfs, RAID/multipath and IPv6 support. These are candidates for exclusion from a separate production image, not permission to remove components from the recovery host. Root remained writable ext4; `free -m` reported zero swap.

The candidate root's dpkg database contains 358 packages. Measured versions: Chromium/chromium-common `156.0.8078.47-1`, Cage `0.3.1-1`, bubblewrap `0.13.1-1`, seatd `0.9.3-1`, wlroots `0.20.2-1`, libc6 `2.43-7`, Python `3.14.8-1`, systemd `262.1-1`. This is a development inventory, not a production dependency lock. Host systemd used for confinement is distinct from systemd installed inside the candidate root. Local ignored inventory: `artifacts/kernel-reconstruction/candidate-packages.tsv`. Build host had 56 GiB free; board root had 23 GiB free.

P20 route blocker: the retained Buildroot package tree has no standalone Chromium package; its Chromium directories are under Qt5 WebEngine, the older engine already rejected in the prior-build review. Do not silently substitute that engine or WPE for the qualified Chromium runtime. Recommended decision is a minimal Debian-based rootfs with distro-maintained Chromium, explicit package/source pins and image-level offline/persistence policy. This changes the planned Buildroot route and requires operator agreement. Alternative: retain Buildroot and own a current Chromium external package, dependencies, cross-build integration and ongoing security updates. Do not transplant Debian binaries into a different libc/runtime without qualifying that ABI mixture.

P21 concrete reconstruction:

- Public source candidate: [Hardkernel Linux commit `72b282f7564db3b9436944b307b340fc2333a88e`](https://github.com/hardkernel/linux/commit/72b282f7564db3b9436944b307b340fc2333a88e), selected from `odroidm1-5.10.y` history before the packaged kernel's 2025-04-02 timestamp. Date proximity alone is not exact kernel attribution.
- Download: `https://codeload.github.com/hardkernel/linux/tar.gz/72b282f7564db3b9436944b307b340fc2333a88e`; measured archive SHA-256 `0527757f831e1c8b25946b5e1385f08d89166ba609572fafda83e7765704dc1d` (download fingerprint, not independent signer authentication).
- Rechecked the captured working archive SHA-256: `6bab14fcba8de9b6317b7d64a98e4a49868026b0b1cb2676703b37596bf86a06`, matching the recorded baseline. Extracted `boot/config-5.10.0-odroid-arm64`, SHA-256 `f0b3632385e5898a2503fd70cf5fcae243f6480e8d64cee548ddb29156c7835f`.
- Resolved the archive's actual `boot/dtb-5.10.0-odroid-arm64` symlink to `dtbs/5.10.0-odroid-arm64/rockchip/rk3566-odroid-m1s.dtb`; did not infer the selected DTB solely from the generic boot-script fallback filename.
- Used retained Buildroot GCC 15.3.0 and the vendor tree's own DTC. The first configuration attempt exposed the vendor wrapper's missing `python` command. A local `python3 -m venv --without-pip tools` supplied that interpreter name without changing vendor sources or the host Python installation.
- `olddefconfig` succeeded. `scripts/diffconfig` recorded compiler/assembler/linker capability changes versus the original GCC 9.4/binutils 2.34 configuration; therefore this is not an exact kernel build-environment reproduction.
- Built `rockchip/rk3566-odroid-m1s.dtb`. Vendor DTC emitted one `i2c_bus_reg` warning for the disabled `/i2c@fe5b0000/touchscreen` node's missing `reg`; left source unchanged.
- **Rebuilt DTB and captured working DTB are byte-identical:** `cmp` exited 0; both SHA-256 `869094bdb00ffb13278d2788a9c0e4c2d8493be575eaf10c9c48e393a64451e4`.

Reproduction layout is under ignored `artifacts/kernel-reconstruction/`: source archive/tree, `boot/` baseline inputs, `output/` and `tools/`. After extracting the recorded inputs and copying the baseline config to `output/.config`, commands from the project root were:

```sh
python3 -m venv --without-pip artifacts/kernel-reconstruction/tools
env PATH="$PWD/artifacts/kernel-reconstruction/tools/bin:/usr/bin:/bin" \
  make -C artifacts/kernel-reconstruction/linux-72b282f7564db3b9436944b307b340fc2333a88e \
  O=../output ARCH=arm64 \
  CROSS_COMPILE=/home/agent/doggyballs/RockOS-Pi/buildroot-m1s-lite/output/host/bin/aarch64-buildroot-linux-gnu- \
  olddefconfig
env PATH="$PWD/artifacts/kernel-reconstruction/tools/bin:/usr/bin:/bin" \
  make -C artifacts/kernel-reconstruction/linux-72b282f7564db3b9436944b307b340fc2333a88e \
  O=../output ARCH=arm64 \
  CROSS_COMPILE=/home/agent/doggyballs/RockOS-Pi/buildroot-m1s-lite/output/host/bin/aarch64-buildroot-linux-gnu- \
  rockchip/rk3566-odroid-m1s.dtb
cmp artifacts/kernel-reconstruction/boot/dtb-5.10.0-odroid-arm64 \
  artifacts/kernel-reconstruction/output/arch/arm64/boot/dts/rockchip/rk3566-odroid-m1s.dtb
```

Source licensing: kernel `COPYING` specifies GPL-2.0 with Linux-syscall-note and applicable per-file licenses; board DTS specifies GPL-2.0+ OR MIT. This does not establish firmware-blob redistribution rights. No kernel Image was rebuilt or booted, no kernel features trimmed, and no reconstructed artifact installed. P21 remains partial: matching DTB reproduction is established, exact kernel binary/source attribution, original toolchain and firmware licensing remain open. P20 is blocked on the material rootfs build-route choice; privileged board deployment separately requires coordinated interactive sudo access. No screen or physical interaction was exercised in this read-only/source-build continuation.

Operator subsequently selected the minimal Debian-based route; PLAN.md D08 resolves Q11 and supersedes the Buildroot wording in P20. Checked a fixed Debian snapshot endpoint (`https://snapshot.debian.org/archive/debian/20261029T000000Z/dists/trixie/Release`): metadata identifies stable Debian 13.7. This read alone is not archive-signature verification or a dependency lock.

Bootstrap access checks on the build VM: `command -v mmdebstrap debootstrap proot qemu-aarch64-static dpkg-deb unshare fakeroot` found only dpkg-deb, unshare and fakeroot. APT has candidates for mmdebstrap, debootstrap, QEMU and proot, but they are not installed. `sudo -n true` requires a password. `unshare --user --map-root-user --mount true` failed writing `/proc/self/uid_map` with `Operation not permitted`. Debian archive-keyring and uidmap packages are also absent. Do not weaken host namespace restrictions, grant blanket passwordless sudo, or equate package extraction/proot with a production sandbox to work around this. Next operator action is installing build dependencies on the VM and coordinating the privileged bootstrap command; no board reboot or media flash is needed for that step.

### Pinned Debian ARM64 runtime build — 2026-10-29

Operator installed mmdebstrap `1.4.3-6`, qemu-user-static `1:8.2.2+ds-0ubuntu1.18`, binfmt-support `2.2.2-7`, debian-archive-keyring `2023.4ubuntu1` and uidmap `1:4.13+dfsg1-4ubuntu3.2` on the build VM. The newly available uidmap tooling allowed mmdebstrap's subordinate-user namespace path to succeed; the earlier direct `unshare --map-root-user` failure did not establish that this supported bootstrap path was impossible.

`arch-test` was omitted by the initial no-Recommends installation. Downloaded Ubuntu's `arch-test_0.21-1_all.deb` into ignored artifacts, extracted it locally, and adjusted only the staged script's helper-directory lookup to its extracted `usr/lib/arch-test` location. No host installation or global permission change was made. Put `artifacts/bootstrap-tools/usr/bin` first on PATH for this run. Normal future build hosts should install arch-test rather than depend on this local staging.

Implemented `scripts/build-debian-runtime` and `config/debian-runtime.json`. Inputs pin Debian trixie and trixie-security snapshots at `20261029T000000Z`, mmdebstrap 1.4.3, and archive keyring SHA-256 `0ae76038c1b1c9dd42647f0d71733523a7633b371d2f2ce9b7ea39b1a95e53ce`. APT signature and package-hash checks remain enabled; historical Valid-Until checking alone is disabled. The minbase build explicitly adds Chromium, Cage, seatd, bubblewrap, Python, DejaVu fonts and Mesa software-rendering support without Recommends. No kernel, bootloader, startup unit or production profile is installed.

The first real build configured all packages but failed at the customize hook because subordinate root could not traverse the user's private home directory. Fixed the builder to stage only public script/config/keyring/HTML inputs in a unique read-only-file, traversable temporary directory. The user's home permissions were not changed. Staging and incomplete tar files are removed automatically. The corrected complete build succeeded using:

```sh
env PATH="$PWD/artifacts/bootstrap-tools/usr/bin:/usr/sbin:/usr/bin:/sbin:/bin" \
  scripts/build-debian-runtime build \
  --html artifacts/entropylab/v1.0.0/entropylab.html \
  --output artifacts/debian-runtime/rockos-trixie-arm64-20261029.tar
```

Output: **973,309,440 bytes**, 292 installed packages, tar SHA-256 `1e2018c891167bdc9760ed2fca2d5fcab2b6f53d8e4108f4876310c7140e99a8`. The earlier sid development candidate contained 358 packages; package count is not an exploitability or RAM measurement. The tar contains unchanged EntropyLab under `/opt/rockos-dev/releases/v1.0.0/`, the release pin, and `/usr/share/rockos/runtime-manifest.json` recording exact binary/source package versions, build-input hashes and execution results. HTML hash matched the original pin before staging, inside the hook and after tar creation. Build inputs retain full third-party docs/licenses; corresponding-source/SBOM release work remains open.

| Component | Packaged version |
| --- | --- |
| Chromium/common | `156.0.8078.47-1~deb13u1` |
| Cage / wlroots | `0.2.0-2` / `0.18.2-3` |
| seatd | `0.9.1-1` |
| bubblewrap | `0.12.0-1~deb13u1` |
| libc6 | `2.41-12+deb13u4` |
| Python default | `3.13.5-1` |

Real ARM64 executables ran through QEMU inside the configured root: Chromium reported version 156.0.8078.47 on Debian 13, bubblewrap 0.12.0 and Python 3.13.5. Required bubblewrap flags were present. Cage and seatd executable files were present, but their compositor/device behavior was not exercised in emulation. The build rejected unwanted host-service packages (SSH server, Dropbear, ModemManager, udisks2, snapd, NetworkManager, multipath-tools) if present and removed generated host resolver/hostname/machine identity. It does not establish offline policy for arbitrary use of this root outside the confined launcher.

Post-build inspection verified all 14,215 archived `/usr` and `/etc` entries have root ownership, with non-symlinks not writable by group/other, matching that portion of the host launcher's preflight contract. Negative command smokes rejected altered HTML without publishing output, rejected a wrong archive keyring, and preserved an existing output file unchanged. No permanent wiring tests were added.

Transferred the exact tar to a fresh user-owned staging directory on the ODROID; board SHA-256 matched. Firefox, window-manager and Xorg services remained active; board root had 22 GiB free afterward. At this build checkpoint the archive had not been extracted, launched or booted. Subsequent operator-authorized native qualification is recorded below. P20/P22 have a working runtime artifact, not completed production profiles; production P23/P24/P25, boot/recovery and kernel minimization remain open.

### Pinned Debian native runtime qualification — 2026-10-29

Operator authorized privileged execution on the ODROID. Rechecked the staged tar's SHA-256 as root, extracted through a fresh temporary directory, and installed only the separate `/var/tmp/rockos-trixie-runtime-20261029` tree. Chromium executed natively as version 156.0.8078.47 on Debian 13. Its standalone chroot version command emitted a missing `/proc/mounts` wrapper diagnostic; the actual launcher supplies its own mounts and passed preflight. No boot files, boot selection, storage layout or Ubuntu packages were changed.

Used existing `rockos-chromium --root` support with the unchanged release pin. Saved the host core-handler setting in root-owned `/run` state, armed a timed Firefox/core-policy rollback, temporarily selected `/dev/null` as the core target, stopped the development display, and launched the new runtime. `/run` is noexec: the initial timer command rejected executing the rollback file directly before policy/display changes; invoking it through `/bin/sh` corrected this. The recovery command was subsequently exercised, restoring the original core handler and all three Firefox development services with installed/runtime HTML hashes matching the pin.

Observed actual 1024×600 HDMI scanout through read-only DRM framebuffer capture. Input was injected from a separate host-side uinput helper, not browser automation, DevTools, an injected application script, or a modification to EntropyLab. Native results:

- Warning acknowledgement, PSBT navigation and native GTK chooser displayed. Cancel/reopen worked; selecting the public fixture imported successfully.
- The unsigned 127-byte PSBT used a claimed 42,000-sat witness UTXO and a 40,000-sat output. The UI showed the expected 2,000-sat **unverified** fee and incomplete analysis; no signing/safety assertion follows.
- Native `Download .psbt` produced exactly the input bytes: SHA-256 `38d9113b98a1bc08a8079619ad5b1d732707066533096f2d53b16ef3e8b22cf7`. Fixture and download existed only inside volatile browser storage; no removable media was exposed.
- Launcher report confirmed actual browser-launch-path network-socket denial, hidden host surfaces, read-only runtime, no-new-privileges and unchanged HTML SHA-256 `bdf048ebbf9286a3b18998f28e1cccef1f9f9a0284a880c1864875f903adeb8d`.
- Browser UID 997, zero effective capabilities, `NoNewPrivs=1`, `Seccomp=2`; mount/PID/network/user namespaces differed from host PID 1. All three observed Chromium renderer processes also had zero effective capabilities, no-new-privileges and seccomp mode 2. An initial audit accidentally included its own command text; corrected process selection to Chromium before asserting renderer properties.
- Independent unprivileged namespace probes could not write `/usr`, `/etc/passwd` or the pinned application. Browser view hid block storage, raw DRM/input devices, seatd/system D-Bus sockets, host root/shadow and the PID-1 seatd path. IPv4/IPv6 documentation-address connections returned `ENETUNREACH`. These externally entered probes establish mount/route/permission boundaries, not inherited service seccomp; the launcher-path report supplies the socket-denial evidence.
- Normal application End Session stopped the browser and broker, removed runtime state/socket, and a fresh launch had no public canaries, fixture or download.
- Killing the compositor main process produced the expected signal failure, stopped the dependency-owned broker and removed state/socket. Repeat launch succeeded with the crash canary absent.
- Stopping and recreating the external uinput device while Cage remained running delivered a fresh pointer click and keyboard acknowledgement successfully. This is synthetic hotplug, not physical USB-touch acceptance.

One post-workflow `MemoryCurrent` sample was 462,295,040 bytes. It is neither a peak nor a matched comparison, sustained workload result or resource acceptance. The unchanged host kernel and Ubuntu development network/SSH remain outside the browser confinement boundary. No secure-RAM-erasure, offline-appliance, cold-boot, source-release or kernel-minimization claim is made.

Remaining exact-stack operator checklist: warning readability/keyboard acknowledgement, main-content finger scrolling without unwanted selection, control taps, chooser cancel/reopen and public fixture selection, physical USB-input unplug/replug without restarting Cage, and End Session. The earlier sid-stack physical acceptance does not automatically qualify this trixie Cage/wlroots combination. Public inputs only; production profiles, full workflows, controlled transfer media, persistence/power-loss checks and the upstream contradictory nonce verdict remain open.

After the successful rollback rehearsal, verified the restored Firefox warning on actual HDMI. Staged a fresh trixie session for the operator checklist, with only `/home/kiosk/public.psbt` as a public volatile fixture. Both synthetic-input helper services were stopped and their socket removed. A separate one-hour `rockos-trixie-physical-rollback.timer` runs `/bin/sh /run/rockos-trixie-restore`, stopping Chromium, restoring the saved core handler and restarting Firefox; initial scheduled deadline was 2026-10-29 17:17:56 UTC. At handoff Chromium is intentionally active, Firefox stopped and the temporary core target still `/dev/null`, pending physical feedback or timed rollback. End Session alone stops the candidate; it does not immediately restart Firefox. The root-owned `/run` rollback script/core backup remain intentionally available for this window. This is a reversible development test, not a permanent browser selection.

### Exact-stack physical acceptance — operator follow-up

The first timed test window had ended before the operator returned; read-only status showed Chromium inactive and Firefox active. Started a fresh session against the same trixie runtime with a new one-hour rollback, verified the actual HDMI warning and launcher confinement report, and staged only the public 127-byte PSBT in volatile storage. No synthetic input was used during the operator checklist.

Operator reported all tests passed: touch/physical-keyboard warning acknowledgement, main-content finger scrolling and controls, native chooser cancel/reopen/public PSBT selection, physical USB-input unplug/replug without restarting, and End Session. Operator also reported input seemed possibly slightly laggy after hotplug, but thought it was fine. Preserve this as a subjective latency observation, not a failed checklist or a measured performance pass; sustained input/resource qualification remains open.

After the report, observed browser and seat broker inactive with successful results, browser runtime directory absent and seat socket absent. Cancelled the remaining rollback timer and executed the recovery command. All three Firefox development services were running, installed/runtime HTML hashes matched the pin, and the restored core-handler bytes matched the saved original. This closes the bounded exact-stack physical checklist only; production image, full workflows, persistence, sustained performance and secure-boot qualification remain open.

### Exact Debian runtime performance baseline and startup design

Measured the unchanged trixie runtime at `/var/tmp/rockos-trixie-runtime-20261029` under the existing confined launcher, vendor kernel and Ubuntu system manager. No reboot, cache flush, boot-file change or installed-package change. Three fresh volatile sessions, each observed through 60 seconds; these are warm-host starts, not cold boots. Armed a 30-minute rollback before switching away from Firefox.

Method and criteria fixed before measurement: obtain the service's ControlGroup, read cgroup-v1 `memory.usage_in_bytes`, `memory.max_usage_in_bytes`, `memory.failcnt` and `cpuacct.usage`, and capture actual DRM scanout at intended 5/15/60-second checkpoints. Require no service exit/allocation failures and flag a peak above 720 MiB (80% of the existing 900 MiB service cap); this is a provisional investigation threshold, not a production sizing decision. Counters cover the compositor/browser service, not the separate broker, diagnostic helper or whole host.

The launcher returned after 6.94–7.26 seconds, so the intended five-second checkpoint was missed: actual first samples were at 6.98–7.30 seconds. Those captures were black. All three 15-second and 60-second captures showed the complete warning. Frame capture follows sampling and takes additional time; these observations do not measure exact first paint, interactive readiness or touch latency. The earlier first-frame path was not silently relabelled as a successful five-second start.

| Trial | Launcher return (s) | Memory at ~60 s (MiB) | Session high-water (MiB) | CPU accumulated at ~60 s (CPU-s) | Allocation failures |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 7.069 | 220.77 | 284.27 | 19.882 | 0 |
| 2 | 7.259 | 219.08 | 282.69 | 19.593 | 0 |
| 3 | 6.945 | 219.34 | 282.29 | 19.988 | 0 |

On trial 3, acknowledged the warning using external public uinput, imported the 127-byte public PSBT through the native chooser, observed its 2,000-sat unverified fee and downloaded it byte-for-byte unchanged. Post-workflow service memory was 228.71 MiB; high-water remained 282.29 MiB and allocation failures zero. The instrumented workflow window accumulated 4.690 CPU-seconds over 40.210 wall seconds, including manually paced UI actions/captures; this is not a parsing-throughput measurement or a large-PSBT test.

At the same transaction-result surface, a 30.053-second no-input window used 0.651 CPU-seconds (about 2.17% of one core). Stopped/recreated the external synthetic input device while Cage remained active; the next 30.054-second idle window used 0.214 CPU-seconds (about 0.71% of one core). End-of-window memory was 230.72/231.13 MiB respectively, with unchanged session high-water and zero allocation failures. Subsequent Page Up and pointer input visibly moved the page and opened End Session. This single ordered pair shows no sustained CPU rise in that synthetic case; settling/order effects are uncontrolled, physical touch was not instrumented, and it neither disproves nor diagnoses the operator's possible post-hotplug lag.

The launcher confinement report still passed. End Session left browser and broker inactive/successful, with runtime state/socket absent. Cancelled the timer, stopped the input helper, restored Firefox and original core-handler bytes, verified all three development services and pinned installed/runtime HTML hashes, and removed the temporary rollback/helper state. No performance tuning or permanent runtime-policy change was made.

Recorded the standalone startup design in [development-launcher.md](development-launcher.md#standalone-debian-startup). The retained package manifest confirms systemd/systemd-sysv 257.13 and libudev1 but no udev daemon/kmod; those device-management inputs must be added explicitly. Captured kernel config has required basic isolation/cgroup support but USB HID, dm-verity and SquashFS are modular. Running the packaged system manager as PID 1, matching modules/initramfs, explicit accounts/units/mounts and cold-boot recovery remain unqualified. This work produces measurements and a design, not a standalone image. P05 recovery remains a prerequisite before changing boot behavior; no eMMC overwrite or fuse programming is authorized.

### Standalone userspace implementation and PID-1 smoke — 2026-10-30

Added explicit development/production builder profiles, packaged static kiosk units and fixed-path startup with no browser-controlled privileged endpoint. The host qualification launcher and upstream HTML remain unchanged. The builder captures policy inputs before bootstrapping, records their hashes and verifies their packaged ownership/modes/content before publication. Both profiles deny inherited host-service activation, lock all accounts, and provision no shell/SSH credentials.

The initial 296-package development tar was separately hash-verified and extracted on the board without installing its units. Under the existing Ubuntu qualification harness, Chromium launched and its confinement report passed; the newly packaged `wlr-randr` set and read back HDMI-A-1 at 1024×600. Actual DRM scanout was captured and inspected. Stopped the candidate, restored Firefox and the saved core-handler bytes, verified the development services/application hashes, and removed temporary rollback state. This is native userspace/display-tool compatibility, not native standalone PID-1 acceptance.

Full-system smoke uses isolated QEMU ARM64 `virt`, 2 GiB RAM, no NIC, a signed-snapshot Debian 6.12.113 kernel with matching modules, a disposable initramfs/ext4 disk and snapshot writes. This is not the ODROID kernel or a flashable board image. VM-only instrumentation adds an observer and a static `DevicePolicy=closed` probe; its preparation timeout is 120 seconds rather than the shipped 30 seconds. Emulation timing cannot qualify the board's startup deadline.

The first boot failed: missing libbpf disabled systemd's BPF features, and preparation timed out. Explicitly pinned libbpf1 `1:1.5.0-3`; do not count configured device policy as enforcement evidence. A subsequent diagnostic fixture exposed its own group-writable helper directories and the inability to use `systemd-run` with the deliberately disabled system bus. Corrected fixture permissions and used a static probe rather than enabling a bus in the appliance.

With that fixture corrected, systemd 257 ran as PID 1, preparation reached the expected missing-display rejection, the broker/session stayed inactive, and the sanitized failure status ran without a shell or restart. Read-only root, bounded tmpfs mounts, locked accounts, no swap, core pattern `/dev/null`, no TCP listeners and absent session payload/state were observed. Opening `/dev/vda` succeeded in the unrestricted root observer but failed with `EPERM` in the closed-device service. The initial diagnostic inserted the signed libbpf library into its disposable copy; final artifact qualification below must use the library actually packaged by the builder.

Host systemd 255 syntax checking warned about the newer `run-lock.mount`; actual systemd 257 VM boot mounted it successfully. The host checker is not used as proof of the packaged manager's behavior.

Final rebuilt artifacts each contain 297 packages and are 998,981,120 bytes:

| Artifact under `artifacts/` | SHA-256 |
| --- | --- |
| `standalone-development-20261030-bpf.tar` | `7f804f1c8d8dcd25c8cbf49ee139fe5651fbe47ea000e64de696124333e455a3` |
| `standalone-production-20261030-bpf.tar` | `f275fb7376547935c5dae1ce341f58ad260dcf10029e19bedd56ddc399f39afa` |

Both builds completed signed-snapshot acquisition, packaged-input verification and ARM64 Chromium 156.0.8078.47, bubblewrap 0.12.0 and Python 3.13.5 execution smoke. Both manifests contain libbpf1 `1:1.5.0-3` and 141 masked units. Development packages `Storage=volatile`; production packages `Storage=none`.

Final VM runs used the library from each published tar, with no injected replacement:

| Profile / case | Observed result |
| --- | --- |
| Development / no matching display | `display failed; session refused`, `ROCKOS_VM_PASS=missing-display` |
| Development / appended public HTML tamper marker | `application-integrity failed; session refused`, `ROCKOS_VM_PASS=tampered-html` |
| Production candidate / no matching display | `display failed; session refused`, `ROCKOS_VM_PASS=missing-display` |

All three observed read-only root, bounded volatile mounts, locked accounts, no swap, disabled core persistence, no TCP listeners, absent session state, inactive broker/browser and enforced raw-device denial with the unrestricted positive control. The production VM emitted a journald notification error during shutdown after PID 1 had begun termination; it still unmounted and powered off. No claim of warning-free boot is made.

These negative boots do not exercise a successful standalone Cage/browser session, broker-crash cleanup, memory pressure, physical HDMI/touch, the shipped 30-second startup deadline, outbound networking with a NIC, or power-loss residue. Those remain native image gates. Temporary VM disks/helpers were discarded after recording results; published tars remain available.

The next operator gate is P05: establish a tested recovery route before boot changes, then explicitly identify/authorize a known-good removable SD for the independent image. The board currently exposes only its 29.1-GiB eMMC, with the existing `/boot` and `/` mounted; all three Firefox development services remain active. The historical boot archive and first-16-MiB capture are not a full installation backup. No reboot, SD/eMMC flash, live boot-unit installation or fuse change was performed.

### Complete development SD image — 2026-10-30

Implemented `scripts/build-sd-image`, `config/sd/init`, pinned local inputs in `config/sd-inputs.json`, and `scripts/flash-sd`. The build is an actual partitioned disk image, not a renamed runtime tar. No physical device was opened for writing and no board boot configuration was changed.

Firmware evidence was checked directly rather than relying on a contradictory exploratory report. The captured prefix has a valid MBR at byte zero, with its original ext2 boot partition beginning at LBA 6144 (3 MiB). `RKNS` is at byte 32768 (32 KiB); SPL identifies `2017.09-g1e8c8a69135` built April 7, 2025. A FIT begins at 1 MiB. Independent `dumpimage` inspection identifies U-Boot, six ATF components, OP-TEE and a U-Boot DTB, with default configuration `rk3566-odroid-m1s`. The copied range is `[32768,3145728)`, SHA-256 `7a5c1cd0f556a26097f4fc737529e84e1b38c3806152aa6a5a2626941b790263`; it stops before the old filesystem and excludes the MBR.

Decoded the captured SPL DTB with `dtc`: `mmc0` aliases non-removable `sdhci@fe310000`, `mmc1` aliases enabled `dwmmc@fe2b0000`; `u-boot,spl-boot-order` lists `/dwmmc@fe2b0000` then `/sdhci@fe310000`. This contradicts the exploratory claim that the firmware is eMMC-only or must be relocated to 128 KiB. It supports retaining the observed layout for an SD experiment, but does not prove native SD boot or prohibit firmware fallback before our script. No source reproduction, signature authentication or redistribution approval is claimed.

A read-only SSH capture supplied the exact working `5.10.0-odroid-arm64` kernel, configuration, DTB tree and matching modules. The capture tar SHA-256 is `9c535f6825fe75c1930e3aeafecdb9abee176cdee9bbc48a371ba63146424f4b`. Kernel configuration has MMC/SD controllers, ext4 and Rockchip DRM built in; `hid_multitouch` and `usbhid` are modules. The new initramfs includes those exact modules and the established `0eef:0005` quirk, accepts only its fresh UUID on removable MMC partition 2, mounts root `ro,noload`, and switches to packaged systemd. Failure waits without an interactive shell or alternate root. The script uses the bootloader-selected MMC device, supplies explicit boot arguments and stops if loading/booting fails.

`fakeroot -- python3 scripts/build-sd-image --inputs artifacts/sd-vendor-inputs --output artifacts/rockos-m1s-development-sd-20261030.img` completed:

- Image size: **2,298,478,592 bytes**, with a fresh MBR disk ID and fresh boot/root UUIDs.
- SHA-256: **`dc10e643071da7e13c0c52d5f5424bf6c7606d62621e5e07c38b4e18ebccd57b`**.
- Partition 1: ext2, offset 16 MiB, size 128 MiB.
- Partition 2: ext4, offset 144 MiB, size 2 GiB; unsupported `orphan_file` and `metadata_csum_seed` features explicitly disabled.
- Adjacent `.img.json` records input fingerprints, boot-file fingerprints, layout and qualification limits.

Verification exercised the real builder. Both staged filesystems passed `e2fsck -fn`; independently extracted partitions from the assembled image also passed. `sfdisk --json` matched both offsets/sizes; actual firmware bytes matched the pinned region. `debugfs` read back the new root UUID, exact upstream HTML (canonical pin `bdf048ebbf9286a3b18998f28e1cccef1f9f9a0284a880c1864875f903adeb8d`), all boot-file hashes and matching touchscreen modules. Parsed the actual compressed newc initramfs and checked its init script/modules/root UUID. Independent `dumpimage` accepted the generated legacy AArch64 script; ARM64 BusyBox `sh -n` accepted the init script. The initial verifier hit its time limit, then a hand-copied digest typo; using sparse temporary extraction and the canonical JSON pin completed the checks. Neither required changing image bytes.

The real flasher's default/check mode passed against the currently attached authorized `/dev/sdb`, 15,931,539,456 bytes, reader `000000002961`, using the final image digest. Negative CLI cases refused wrong capacity, wrong reader serial, a partition target, the system disk, a wrong image digest, a symlink image and unprivileged `--write`. The builder refused overwriting the existing image. Empty slots in a multi-slot reader do not count as additional media-bearing disks; multiple populated disks with the same reader serial remain refused.

The operator subsequently ran the privileged flash command and reported: `PASS: 2298478592 image bytes flushed and read back byte-for-byte.` The tool reported remaining device bytes untouched, no secure-erasure claim, no partitions mounted/formatted and no boot scripts invoked. This is operator-provided physical write/readback evidence, not an assistant-observed board boot. Mounted/holder and cross-namespace rejection are implemented but not claimed as independently exercised fault cases. Native SD startup, the shipped preflight timeout, successful standalone browser/broker lifecycle, input, network and power-loss behavior remain open. The image contains no diagnostic login; it is not a recovery environment or full eMMC backup. P05 must be cleared before a coordinated board boot. Temporary verification files were removed; retained public input artifacts and the image remain local under ignored `artifacts/`.

### External installation backup preparation

Operator selected preservation of the working eMMC installation, conditional on sufficient VM resources. Read-only probes measured:

- VM destination filesystem available: 49,253,285,888 bytes; 8,005,055 free inodes.
- Available RAM: 16,387,440,640 bytes; 6 CPUs. Existing swap usage is not justification for holding an image in RAM.
- Board eMMC user area: 31,293,702,144 bytes; each hardware boot area is 4,194,304 bytes.
- Mounted root uses 9,103,323,136 bytes and `/boot` uses 38,535,168 bytes, but full-image capacity budgeting must use device size, not filesystem usage.

One full raw user-area image plus both boot areas leaves approximately 16.7 GiB of the currently available VM filesystem capacity. Require at least a 10-GiB operating reserve and recheck immediately before acquisition. Use bounded streaming I/O and verification without a second full image or extracted root tree. No compression savings are assumed; underlying hypervisor thin-provisioning capacity has not been measured. No installation data has been copied or storage reserved yet.

The root filesystem is mounted writable. A live raw `dd` is not accepted as a consistent recoverable installation snapshot. Noninteractive sudo on the board is unavailable. Prefer coordinated clean shutdown and offline eMMC access through the vendor USB mass-storage utility; never use its installer/write steps against the working eMMC. Restrict backup access and keep all installation data, credentials and machine identifiers out of Git and diagnostic output. A user-area image does not include boot0/boot1, RPMB, OTP/fuses or external signing keys; record actual coverage rather than calling it a complete hardware clone.

[Home Assistant's M1S installation guide](https://www.home-assistant.io/installation/odroid/#flashing-an-odroid-m1s) documents Hardkernel's `ODROID-M1S_EMMC2UMS.img`, a micro-USB data cable and an SD utility card. Only its non-destructive mass-storage access procedure is relevant here. Direct HTTPS download from `https://dn.odroid.com/RK3566/ODROID-M1S/Installer/ODROID-M1S_EMMC2UMS.img` returned HTTP 403 with both default curl and browser-style user agents; managed-browser fallback failed to launch. The utility has not been acquired, inspected or booted. Physical cable, recovery card and VM USB passthrough remain to be coordinated. Backup comparison/filesystem validation and documented restore coverage remain pending; no destructive restore test is authorized.

Operator supplied `artifacts/recovery-inputs/ODROID-M1S_EMMC2UMS.img` and explicitly authorized erasing another spare SD. The regular file is 3,145,728 bytes, SHA-256 `69a8052c40c31087ae261bfca6ffd592d78f1003545da39514827b8870862eb7`. Binary inspection found RKNS at 32 KiB, FIT magic at 1 MiB, M1S identifiers, U-Boot `2017.09-g97ab962d1ed-230719-dirty` dated October 30, 2023, and UMS mode strings. This is identification evidence only, not source reproduction, signature authentication or proof of executed behavior.

The replacement card is observed as unmounted removable writable USB `/dev/sdb`, 15,931,539,456 bytes, reader serial `000000002961`; it exposes one 1,840,250,880-byte ext4 partition rather than the RockOS layout. Reader serial and capacity do not independently distinguish cards; physical replacement is operator-reported. `scripts/flash-sd` check mode passed using the supplied utility's exact digest and current target metadata. No writes, board shutdown or recovery boot were performed. Operator privileged flash/readback and physical USB enumeration remain pending; the working eMMC is unchanged.

Operator subsequently reported successful recovery-SD flashing: `PASS: 3145728 image bytes flushed and read back byte-for-byte.` Remaining card bytes were not overwritten; no secure erasure, partition mounts/formats or boot-script execution was reported. This closes the recovery-media write/readback step only. Offline recovery boot, cable/USB enumeration, VM passthrough and eMMC backup acquisition remain pending.

Recovery boot and USB passthrough subsequently exposed the expected 31,293,702,144-byte eMMC user area. Operator verified unmounted/read-only disk and partition flags on Proxmox, then reapplied protection inside the Ubuntu VM because USB passthrough did not preserve the host flags. Offline acquisition wrote only `artifacts/emmc-backup/emmc-user-area.img.partial` in a private directory. During a laptop connectivity loss, the copy and VM writeback workers were observed in uninterruptible I/O wait; later the workers recovered and the file reached full size. Operator suspected a laptop VPN for lost management access; that does not establish the cause of the I/O wait.

In a subsequent root-console verification, the operator reported successful filesystem flush, full byte-for-byte comparison against read-only eMMC, and SHA-256 `5c2151f70b94519c5d6d4932b7211bfcc514d6c6f838aa05111896e4d61c41c0`. Independent `sfdisk --json` inspection of the saved image found DOS partition table ID `0x21585aa6`, boot start/size 6144/1048576 sectors and root start/size 1054720/60065792 sectors, with 512-byte sectors, matching the original layout. This is a complete, byte-verified user-area capture, not yet filesystem-validated or restore-tested. Hardware boot0/boot1, RPMB and fuses are not exposed by this UMS capture and are not included. No backup contents or credentials are committed.

### Validated eMMC user-area backup and restore scope

Operator ran `e2fsck -fn` on both partitions of a read-only loop attachment of the saved image, without mounting or repairing them. Both checks completed all five passes and returned success: BOOT 104/32768 files and 11563/131072 blocks; rootfs 115980/1880480 files and 2366058/7508224 blocks. The shell reported `PASS: both backup filesystems passed read-only checks.` Its exit trap detached the loop device.

Published `artifacts/emmc-backup/emmc-user-area.img` from the validated `.partial` using a no-overwrite hard link followed by unlink and directory fsync; no image data was copied or extra full-image capacity consumed. The image remains mode 0600 in the private mode-0700 backup directory. `emmc-user-area.img.sha256` records `5c2151f70b94519c5d6d4932b7211bfcc514d6c6f838aa05111896e4d61c41c0`. Image length is 31,293,702,144 bytes. These artifacts remain outside Git. They contain the configured installation and must be treated as sensitive, not redistributed as firmware.

This satisfies P05's external-installation-preservation alternative for a coordinated, non-destructive SD trial. The exercised recovery path is the retained EMMC2UMS SD, physical USB cable, Proxmox USB passthrough, exact device identification, read-only protection and offline access. The backup covers the eMMC user-area MBR, captured boot firmware in that area, `/boot`, root filesystem and remaining user-area bytes. It does not capture hardware boot0/boot1, RPMB, OTP/fuses or external keys. UART capture and an actual destructive restore are untested. One VM-local backup is not protection against loss of that VM's backing storage; no second independent copy is claimed.

Recovery procedure and authorization boundary:

1. For an unsuccessful SD trial with unchanged eMMC, stop the board, remove the experimental SD and cold-boot the preserved eMMC. Observe and verify the returned OS; do not treat Ubuntu fallback as successful RockOS boot.
2. If the eMMC installation is damaged, stop rather than attempting in-place repair. Obtain separate explicit authorization before any eMMC restore. Preserve the recovery SD and original backup, and revalidate the checksum before use.
3. Boot the retained EMMC2UMS recovery SD, identify the exposed eMMC afresh by USB identity, exact 31,293,702,144-byte capacity and partition metadata where still available, and ensure no partitions are mounted or held. Device letters and host read-only flags do not survive passthrough reliably. The exercised path depends on the currently working boot chain; recovery from destroyed early firmware or changed fuses is not established.
4. Only after restore authorization, remove read-only protection on that verified target and write the complete validated image to its user area through a guarded exclusive-access workflow, flush it, and compare every byte by readback. Do not use the removable-SD flash guard as an unqualified eMMC restore tool. No hardware boot partition, RPMB or fuse write is covered by this procedure.
5. After successful readback, detach USB, power off, remove the recovery SD, cold-boot eMMC, and verify the original kernel, filesystem identifiers, pinned application and HDMI/touch development baseline. These restore/write and post-restore boot steps have not been executed.

### First native SD trial and root-card guard correction — 2026-10-31

Operator's HDMI photograph shows the Linux console, `mmc1` detecting a 14.8-GiB SDHC card, `mmcblk1: p1 p2`, USB HID registration, then `RockOS early boot failed; no shell or alternate root. Power off and remove SD.` PCIe link-failure messages appear afterward. This proves kernel/initramfs execution and SD enumeration, not successful root mount, packaged systemd or application startup. It does not establish whether every early firmware stage ran from SD rather than eMMC.

Found a definite bug in `config/sd/init`: it required `/sys/class/block/mmcblkN/removable` to equal 1. In the retained vendor source revision `72b282f7564db3b9436944b307b340fc2333a88e`, `drivers/mmc/core/block.c:2384-2399` explicitly does not set `GENHD_FL_REMOVABLE` for MMC block disks, including physical SD cards. The old guard therefore rejects an otherwise valid SD root. The photograph's generic failure cannot independently identify the exact failing check, but this guard is unconditionally incompatible with that kernel.

Replaced that condition with `/sys/class/block/mmcblkN/device/type = SD`. The vendor `drivers/mmc/core/bus.c:30-54` exports this attribute with distinct `SD` and `MMC` values. The image-specific UUID, MMC partition-2 restriction, `ro,noload` mount and in-root UUID check remain unchanged. Added fixed failure-stage names rather than a shell or alternate root. No kernel, DTB, firmware, application or eMMC modification is part of this fix.

An isolated predicate smoke used the actual pinned ARM64 BusyBox under qemu-aarch64 with temporary sysfs-value fixtures. The original guard rejected an SD card with `removable=0`. The corrected guard accepted that SD card and rejected eMMC (`type=MMC`), USB `/dev/sdb2`, MMC partition 1 and a missing type attribute. ARM64 BusyBox shell syntax validation passed. This exercises the selection predicate, not an entire native boot; fixtures were removed. User-namespace execution was unavailable on the build VM. Corrected native boot still requires an operator trial.

The corrected build exceeded the initial 3–5-minute estimate and hit its 600-second command deadline after both filesystem checks and while finalizing the disk image. No builder remained running. Recovered the existing staging directory rather than allocating another build: revalidated all pinned input hashes, MBR layout, firmware digest, generated boot script and initramfs, and compared every partition byte in `sd.img` against the staged filesystems. Zero bytes needed repair. Flushed the image, computed its digest and published it with a manifest explicitly recording assembly recovery. Independent `debugfs` extraction and newc parsing of the actual boot filesystem confirmed its packaged init is byte-identical to the corrected source. This is completed/recovered assembly, not a claim that the original timed-out command returned success.

Corrected artifact: `artifacts/rockos-m1s-development-sd-20261031.img`, 2,298,478,592 bytes, SHA-256 `0d64776c7b19e66cc8e3b4f92a390aa58fff3c21786762fc3e7ee4bc5184779b`; adjacent `.img.json` records fresh UUIDs and exact input/boot hashes. No physical card was written. Native acceptance remains open until the corrected image is flashed and booted. The prior image and validated eMMC backup are retained; interrupted-build staging and the temporary recovery helper are removed after publication.

### Second native SD trial: packaged session mountpoint — 2026-10-31

Operator reported full write/readback success for the corrected `20261031` SD image. Its native HDMI photograph then showed packaged systemd reaching the basic target, successful `rockos-kiosk-prepare.service`, successful device-broker startup, and failure of `rockos-kiosk-session.service`. Broker/preparation cleanup and the sanitized failure service ran. This establishes that the corrected root-card guard permits the native root/PID-1 handoff and preparation checks; it does not establish a running application or full native confinement/lifecycle acceptance.

Inspection of the pinned standalone tar found no `/opt/rockos-session`, although the session service binds its payload onto that path. Reproduced the error using the actual packaged systemd 257 and session/broker services in an isolated ARM64 QEMU VM with the SD image as a snapshot-backed disk. The VM fixture supplies prepared public payload/display settings instead of running the board-specific display preflight; it enables session output only inside the disposable VM. The real manager reported `226/NAMESPACE`: it could not create `/run/systemd/mount-rootfs/opt/rockos-session` on the read-only filesystem, then failed to bind the payload there.

Adding only the missing root-owned 0755 directory in the disposable disk snapshot before remounting root read-only allowed the same service to start Cage. Cage subsequently exited because this VM has no DRM display; that expected hardware limitation is not a successful GUI smoke. The positive run separately exercised new sanitized failure metadata: prepare and seat reported success/status 0, while session reported exit-code/status 1. Only fixed unit names and validated manager result/code/status fields reach the status screen; raw browser or journal output remains suppressed in the appliance.

The runtime builder now provisions the mountpoint for both standalone profiles and verifies its directory type, numeric ownership and mode in the final tar. This corrects packaging rather than making the appliance root writable or weakening its mount namespace. Existing earlier production-candidate tar bytes are unchanged and retain the same missing-mountpoint defect; new builds use the corrected packaging. No EntropyLab, firmware, kernel or eMMC changes are part of this fix. The initial rebuild attempt lacked locally staged `arch-test` on PATH; retry uses the existing `artifacts/bootstrap-tools/usr/bin` prerequisite. The superseded first (`20261030`) SD image was removed to preserve build headroom; its manifest, the `20261031` diagnostic baseline, recovery utility and validated eMMC backup remain.

The corrected standalone-development rebuild completed with the same 297 pinned packages and real ARM64 Chromium/bubblewrap/Python execution smoke. Tar `artifacts/standalone-development-20261031-mountpoint.tar` has SHA-256 `f70839b891fc1cf37fa296a30454b68056fd7fb249680f29a0aafd0d233f544c`; final-tar validation checked the new mountpoint and packaged policy hashes/ownership. `config/sd-inputs.json` now pins this runtime. No production tar rebuild or new production qualification is claimed.

The real SD builder completed successfully, including both filesystem checks, in 1397.53 seconds. New artifact `artifacts/rockos-m1s-development-sd-20261031-session.img` is 2,298,478,592 bytes, SHA-256 `97332f2ceee2af9a32424fcebf112f69ab8059c531f1144ab9decf3fd14fdeaa`. Its adjacent manifest records fresh identifiers and input/boot hashes; no recovery-from-timeout helper was needed for this build.

A final 32-second full-system VM run used that published image in snapshot mode, without creating the mountpoint in the fixture and without injecting a replacement kiosk script. Board-specific preparation remained replaced by the same explicit VM fixture because there is no Rockchip HDMI hardware. Packaged systemd successfully started the actual Cage session; it subsequently reported the expected no-GPU failure. Packaged sanitized diagnostics reported prepare/seat success and session exit-code/code 1/status 1, and the VM powered down. Thus final-artifact namespace setup and manager-status reporting are exercised; native HDMI/browser success remains untested. Disposable VM helpers/initramfs and generated bytecode are removed after recording evidence. No physical SD/eMMC writes or recovery-backup changes occurred.

### Third native SD trial: session execution and bounded display diagnosis — 2026-10-31

Operator reported full flash/readback success for `rockos-m1s-development-sd-20261031-session.img` (SHA-256 `97332f2ceee2af9a32424fcebf112f69ab8059c531f1144ab9decf3fd14fdeaa`). The supplied HDMI photo shows `rockos-kiosk-session.service` **Started**, followed by cleanup and sanitized status: preparation `result=success code=1 status=0`, seat broker `result=success code=1 status=0`, session `result=exit-code code=1 status=1`. The missing mountpoint correction therefore permits native session execution. Status 1 does not distinguish Cage/backend failure from display-tool or later browser-launch failure. The preceding PCIe link warnings do not establish causation.

The next experiment is a separate **display-only diagnostic**, not another speculative runtime fix. It derives from that exact image and changes only the boot partition's initramfs. Before switching root, the initramfs checks the development profile and installs root-owned RAM-only service overrides. The original Cage executable/backend settings, user, capability/device/address-family restrictions, read-only root and volatile mounts remain in place; an additional read-only bind substitutes a fixed no-browser display probe for Cage's child script only inside the session namespace. The child is invoked explicitly through the immutable Python interpreter because its RAM source remains `noexec`. The probe queries `wlr-randr`, requires HDMI-A-1, applies the same 1024×600/scale/transform settings, rechecks the current mode, and exits without invoking Chromium or EntropyLab.

Only this diagnostic enables compositor/broker/display-tool console output; the broker uses debug-level startup logging. The session has a 45-second runtime cap and display-tool calls have ten-second limits. No application runs, no SSH/login/shell is added, and normal appliance logging policy is unchanged. Existing preparation, ownership and cleanup remain packaged code. The initramfs retains SD/card-type, UUID, read-only-root and root-identity guards. Firmware/kernel/DTB/boot-script bytes, all bytes outside the boot partition, and the complete root filesystem must remain unchanged. This diagnostic cannot establish application, touch, confinement, offline or production acceptance.

The initial disposable VM run exposed an error in the diagnostic itself: executing the RAM-bound script directly failed with `Permission denied`, because the source `/run` mount is `noexec`. That unqualified probe artifact was discarded without physical flashing. The diagnostic now uses `/usr/bin/cage -- /usr/bin/python3 /usr/libexec/rockos-kiosk output`, preserving `noexec` rather than clearing a confinement flag. A separate no-DRM VM run already showed actual seatd/Cage missing-device/backend errors on the console and successful packaged cleanup; this is diagnostic plumbing evidence, not the cause of the native status 1.

Corrected diagnostic artifact: `artifacts/rockos-m1s-display-probe-20261031.img`, 2,298,478,592 bytes, SHA-256 `c1f4d1cb686f3e06fb30a65cf24517f1ce710afb507d50a6f71d2f8640e2ee7b`. Its adjacent JSON manifest labels it display-only, records diagnostic file/boot payload hashes and the exact base image, and records the byte-identical outside-boot check. Assembly verified the base digest, read back the embedded replacement initramfs, matched every other boot payload hash, passed `e2fsck -fn` on the modified boot filesystem, and compared all bytes before/after the boot partition with the base. Root and filesystem identifiers intentionally remain those of the byte-identical base; this is a replacement for the same RockOS card, not an independently identified second appliance image. The derived early-boot script and RAM installer passed shell syntax checks. No physical media was written.

Final-image diagnostic smoke passed in two isolated ARM64 full-system QEMU runs, using snapshot-backed access to the published image and diagnostic payload files verified against its manifest. Both use the packaged systemd/session/broker/cleanup code; an explicit fixture replaces native Rockchip preparation, and the VM uses Debian 6.12 rather than the vendor kernel. With normal DRM/libinput backend settings and no GPU, the console shows actual broker device-open and Cage backend errors; the probe child never starts. With a VM-only headless backend override, the immutable Python interpreter runs the actual probe, `wlr-randr --json` returns `HEADLESS-1`, and the HDMI-only connector check rejects it with a labelled stage error. Both runs verify console logging, the 45-second configured limit, the read-only script bind and removal of payload/broker state before poweroff. Run times were 36.50 and 36.45 seconds respectively. These are backend-error visibility and real display-query/refusal checks, not native HDMI mode-setting or GUI acceptance.

Disposable assembly/VM helpers, extracted boot filesystem, duplicate initramfs files and generated bytecode are removed after this evidence is recorded; the diagnostic image and adjacent manifest are retained. The VM's fresh block inventory contains no USB card reader. Next physical action: power off the stopped board using its normal power connection, leave OTG disconnected, move only the RockOS SD back into the USB reader and attach the reader to the VM. Re-identify its device/capacity/reader identity before the guarded check and operator-sudo flash; do not substitute the recovery SD or eMMC. After the diagnostic boot, photograph the final screen, including any `DISPLAY PROBE`, Cage or seatd error lines. No physical flash/native result is claimed for this diagnostic yet.

### Fourth native trial: diagnostic output hidden during display ownership — 2026-10-31

Operator reported successful flash/readback of the display-only image `c1f4d1cb686f3e06fb30a65cf24517f1ce710afb507d50a6f71d2f8640e2ee7b`. The final photo shows successful preparation/broker/session startup, a seatd client connection, `Closing active VT0 to activate VT2 for client 1 on seat0`, broker shutdown and packaged volatile cleanup. No probe verdict, Cage error or session exit metadata is visible. This is not proof that display configuration passed or that the original application failure is resolved. [INFERENCE] Diagnostics emitted while Cage owns the graphics/VT surface were not retained visibly on the photographed console.

The next image changes diagnostic reporting, not the application/runtime: `artifacts/rockos-m1s-display-replay-20261031.img`, 2,298,478,592 bytes, SHA-256 `656d6dcf83798924aba2cdd639174562df326c4153b8e9847b77a70b741034e5`. It retains the no-browser probe, confinement and 45-second session limit. A RAM-only preparation-unit drop-in appends a Python `ExecStopPost` after the packaged cleanup. Existing dependency ordering stops Cage and seatd before preparation teardown. The reporter synchronizes the volatile journal, prints validated session result/code/status, then replays up to ten bounded lines of session output/broker errors and a fixed report-end marker. Each journal/status command has a two-second timeout; control characters are replaced. It never reads application state or enables application execution, SSH, login or persistent logs.

Assembly validated the parent image and embedded diagnostic-file hashes, preserved all existing boot payloads except initramfs, read back the replacement initramfs, passed the boot filesystem check and installer shell syntax check, and byte-compared every outside-boot byte with the parent. The complete root filesystem, firmware/kernel/DTB, boot script and identifiers remain unchanged. No physical media was written.

Two actual ARM64 systemd VM smokes passed on the published snapshot-backed image: headless mode replayed the real `wlr-randr` result (`HEADLESS-1`) and connector rejection; the no-DRM run replayed Cage's `Found 0 GPUs, cannot create backend` error. Both verified that the report occurs after packaged volatile cleanup, includes session status, reaches its end marker and leaves no payload/broker directories. The headless log reports both packaged cleanup and the appended reporter exiting 0. Runs took 42.81 and 40.94 seconds. Native preparation is explicitly replaced by a fixture and the VM uses Debian 6.12, not the vendor kernel; native VT/report visibility and the underlying application failure remain unqualified. Disposable build/VM helpers and bytecode are removed; image and manifest retained.

Next physical gate: return the RockOS card to the reader, re-identify it and run the guarded flash check before operator-sudo writing. Boot with OTG disconnected and photograph the `DISPLAY PROBE POST-SESSION REPORT` through `DISPLAY PROBE REPORT END` output. Do not use the recovery card or eMMC. This replay image has no physical flash/native result yet.

### Fifth native trial: display pass and browser namespace policy — 2026-10-31

The operator's replay-image photo establishes native display configuration success: session `Result=success`, `ExecMainCode=1`, `ExecMainStatus=0`; the real probe queried HDMI-A-1 enabled at 1024×600, applied the requested mode, re-queried it and printed `DISPLAY PROBE PASS`. The post-session replay stayed visible through its end marker. Cage's optional XWayland warnings did not prevent this Wayland path from succeeding. No application was launched, so this does not establish native Chromium, touch or complete appliance acceptance. The photo confirms this image booted; a separate fifth full-readback completion statement was not supplied.

Exercised the original packaged browser launcher under actual systemd 257 in an isolated ARM64 QEMU VM using the retained `20261031-session` image as a snapshot-backed disk. The fixture explicitly replaces board-specific preparation/output selection with a headless Cage backend, stages the same pinned unchanged HTML, and enables startup logging only in that disposable VM. The real bubblewrap invocation failed before Chromium: `Can't open source /usr: Function not implemented`.

A controlled syscall probe in the same unprivileged session returned `openat2` errno 38 (`ENOSYS`). Changing only `RestrictSUIDSGID` to false made that syscall succeed and advanced bubblewrap to a separate `Can't mount proc on /proc: Operation not permitted` failure. Changing only the additional `ProtectKernelTunables` setting to false then allowed real Chromium to run. Reading its actual namespace's `confinement.json` verified socket denial, hidden host surfaces, read-only runtime, no-new-privileges and the pinned HTML digest. Each run stopped the real services and verified volatile payload/broker cleanup. This isolates two outer-service compatibility failures in the VM; native browser success remains pending.

Relevant upstream context: [systemd's openat2/RestrictSUIDSGID interaction](https://github.com/systemd/systemd/issues/43314), [bubblewrap 0.12 safe-open implementation and compile-time fallback](https://github.com/containers/bubblewrap/blob/v0.12.0/safe_openat.c), and a [reported nested-proc/ProtectKernelTunables interaction](https://github.com/anthropics/sandbox-runtime/issues/743). The project's controlled before/after runs, not those reports alone, support the correction.

The unprivileged standalone session and manual Chromium service generator now omit those two incompatible outer-service filters. The privileged seat broker retains both. An explicit `BindReadOnlyPaths=/sys:/sys` preserves read-only sysfs; no-new-privileges, zero capability bounds, read-only system/payload, device limits, address-family restrictions, other syscall filters and bubblewrap/Chromium isolation remain. The tradeoff is explicit: the outer session no longer filters SUID/SGID-bit creation or overmounts `/proc` tunables read-only. Privilege gain remains blocked by `NoNewPrivileges`; kernel-tunable writes depend on the dedicated unprivileged identity and capability bounds rather than those proc overmounts. The actual browser-boundary self-check now additionally requires write-open denial for the fixed `core_pattern` and `kptr_restrict` sysctls, without writing any data, before Chromium may execute.

An initial source-policy VM smoke used the corrected unit and launcher, requesting read-only `/sys` through `ReadOnlyPaths` and exercising the new kernel-write checks. Real Chromium ran with the pinned HTML hash and all confinement report fields true, including `kernel_tunables_write_denied`; cleanup passed. That run did not verify the outer sysfs mount flags; the stronger final-artifact check below exposed that gap. This is process/confinement evidence on Debian kernel 6.12, not a visual or vendor-kernel GUI acceptance. No production tar rebuild or qualification is claimed. To recover build space, the superseded `20261031` pre-mountpoint image and first display-probe image were removed while retaining their manifests, the failing `20261031-session` reproduction image, latest replay image, private eMMC backup and recovery utility.

The first signed-snapshot standalone-development rebuild completed in 955.48 seconds with 297 pinned packages and unchanged EntropyLab. Its tar `standalone-development-20261031-browser.tar` had SHA-256 `1139cd5bfc25aa628466a1b4d7ebffe956495b54f63438d771a86d3c5ef1fb88`; final-tar validation checked the session mountpoint and policy hashes/ownership. ARM64 execution smoke reported Chromium 156.0.8078.47, bubblewrap 0.12.0 and Python 3.13.5. This intermediate tar was subsequently withdrawn for the sysfs-policy correction below.

Its standard SD assembly completed in 1084.02 seconds with both filesystem checks passing: intermediate image `rockos-m1s-development-sd-20261031-browser.img`, 2,298,478,592 bytes, SHA-256 `b4c9dcfa0b813e6874df949028015a6278dc46bde4d1b5d0388d60339e7117ea`. The image failed the stronger sysfs mount-flag smoke below and was withdrawn before the next operator handoff. Its manifest is retained; no physical flash is claimed.

The final-artifact smoke found that `/sys` was not mounted read-only in the session despite the packaged `ReadOnlyPaths=/sys` directive. The fixture's explicit `statvfs` assertion stopped before Chromium, rather than treating the unit text as proof. Adding an explicit read-only bind of `/sys` produced an actual read-only visible sysfs mount, permitted `openat2` and bubblewrap's nested proc mount, and ran real Chromium with all confinement report fields true (41.85-second comparison). Replacing—not merely supplementing—the ineffective directive in the source unit/manual generator passed the same mount-flag and live-browser checks in 42.30 seconds. No claim is made about the internal systemd precedence responsible for the ineffective directive.

The launcher now also fails closed before bubblewrap if the compositor's `/sys` mount is not read-only. A separate actual-systemd VM run removed the bind only in a disposable fixture and invoked the real updated launcher: it rejected startup with `Compositor sysfs is not read-only`, never reached Chromium and cleaned volatile state (48.16 seconds). The intermediate image/tar and its input hardlink were removed to recover build space; the final explicit-bind runtime is rebuilding from the same signed snapshot. The final artifact will use normal application startup and suppressed browser logs, not the diagnostic probe/replay overrides.

The final explicit-bind standalone-development runtime rebuilt successfully in 512.81 seconds: `artifacts/standalone-development-20261031-browser-bind.tar`, SHA-256 `11a0405ccc8c1e555cb6fb7a1eab77ced0f1d63a4c39041769e636b29315e6a2`. All 297 packages and the Chromium/bubblewrap/Python execution versions remain unchanged. Final-tar ownership, mountpoint and installed-policy digest checks passed. `config/sd-inputs.json` now pins this replacement, staged by hardlink for a fresh standard SD assembly; no production tar was rebuilt.

Final normal application image assembly completed in 874.61 seconds, including both filesystem checks: `artifacts/rockos-m1s-development-sd-20261031-browser-bind.img`, 2,298,478,592 bytes, SHA-256 `bb29e13a44670f33c403aaf3ad2a4f5fc272d3d82a06e01d2671964c08338786`. This replaces the withdrawn intermediate candidate; the adjacent image manifest records its inputs and fresh boot/filesystem identifiers.

The final packaged-image ARM64 VM smoke passed in 58.99 seconds. It injected no replacement launcher or session confinement policy: the actual packaged browser handoff reached live Chromium, verified the outer `/sys` read-only mount, and reported network-socket denial, hidden host surfaces, read-only runtime, no-new-privileges and kernel-tunable write denial. The HTML digest remained `bdf048ebbf9286a3b18998f28e1cccef1f9f9a0284a880c1864875f903adeb8d`. Stopping preparation removed volatile payload/seat state and completed cleanup. This is headless Cage on the VM's Debian 6.12 kernel with board preparation/output selection replaced by explicit fixtures, not visual proof or a native vendor-5.10 browser acceptance claim. Disposable VM fixtures and generated builder bytecode were removed after this proof.

Fresh host inventory then identified the unmounted 15,931,539,456-byte removable USB SD at `/dev/sdb`, reader serial `000000002961`; the empty zero-byte `/dev/sdc` reader slot was not a candidate. The final image's guarded metadata/digest preflash check passed without device writes. Reader serial is not unique card identity. The next operator action is the guarded write/full readback of this normal application image, followed by a powered-off SD swap and native warning/application observation with public vectors only. No eMMC writes, fuse changes, SSH/login fallback or native browser acceptance occurred during this correction.

### Native SD application and touch acceptance — 2026-10-31

Following the final normal-image handoff above, the operator reported that the board booted from SD and that EntropyLab worked. The operator subsequently confirmed the other requested checks passed: warning dismissal, touch scrolling/control interaction and End Session. No on-screen keyboard appeared. The photograph `/home/agent/.herdr-web-ui/paste-20261031-172614-e67a6b1a.jpg` shows preparation, broker and session startup, followed at approximately 122.8 seconds uptime by `RockOS session ended; volatile state discarded, not secure RAM erasure.` The operator's confirmation resolves the earlier ambiguity: this followed the requested End Session exercise, not an observed application-startup failure. That timestamp is session-end uptime, not measured application startup latency.

This accepts the basic native SD application/touch/normal-exit path on the ODROID-M1S Lite 2GB and Waveshare HDMI/USB-touch display. UI acceptance is operator-reported; the photograph captures the resulting console, not the live application. The cleanup message confirms that the cleanup path ran, not an independent native audit of every process, mount or RAM byte. Detailed confinement and volatile-state assertions were exercised in the packaged ARM64 VM as recorded above. The latest full flash/readback completion was not separately reported; successful native boot is not a substitute for that statement.

The accepted image is `rockos-m1s-development-sd-20261031-browser-bind.img`, SHA-256 `bb29e13a44670f33c403aaf3ad2a4f5fc272d3d82a06e01d2671964c08338786`, using runtime tar SHA-256 `11a0405ccc8c1e555cb6fb7a1eab77ced0f1d63a4c39041769e636b29315e6a2`. Application bytes remain upstream EntropyLab v1.0.0, HTML SHA-256 `bdf048ebbf9286a3b18998f28e1cccef1f9f9a0284a880c1864875f903adeb8d`, not the latest upstream branch or the experimental keyboard fork. Earlier keyboard acceptance belonged to the separate `osk-v1-durable` build launched with `?osk=1`; it does not apply to this stock image. Asking for an on-screen keyboard on the stock image was an incorrect test expectation, not a newly observed regression.

Reproduction and causal path:

1. Preserve the working eMMC and tested separate recovery SD; use only the designated development SD. Retain the independently verified offline eMMC user-area backup.
2. Use the pinned signed-snapshot standalone-development build and standard SD assembly commands in README, with the final runtime staged under `artifacts/sd-vendor-inputs/` and pinned by `config/sd-inputs.json`. The runtime creates the root-owned `/opt/rockos-session` bind destination before read-only boot.
3. Qualify the native preparation/seat/Cage/display path separately: the fifth diagnostic trial verified HDMI-A-1 at 1024×600 without starting the application.
4. Correct the actual browser handoff incompatibilities demonstrated by controlled VM comparisons: omit `RestrictSUIDSGID` and `ProtectKernelTunables` only from the unprivileged session, retain the privileged broker's restrictions, and explicitly bind `/sys` read-only. Keep no-new-privileges, capability/device/network boundaries, bubblewrap and Chromium's sandbox. The launcher rejects writable outer sysfs and checks inner kernel-tunable write denial. The preceding section records the deliberate policy tradeoff and withdrawn intermediate artifact.
5. Exercise the final packaged image with actual Chromium before handoff; then freshly identify the removable card, use `scripts/flash-sd` with exact digest/capacity/reader checks and require full write/readback. With board power disconnected, install the SD, attach HDMI and USB touch, leave OTG disconnected, and boot the normal application image. Use public vectors only.

Next gates: repeat normal cold starts and fresh-session behavior on this unchanged baseline; qualify the standalone public-vector workflow and transfer-media lifecycle rather than borrowing Ubuntu-harness results; then perform instrumented standalone resource, offline/persistence and controlled fault/power-loss checks. An on-screen keyboard requires a separately identified and pinned experimental application build and its own acceptance, not silent replacement of the upstream artifact. Production kernel minimization, verified boot, destructive restore and real-secret use remain unqualified. No eMMC overwrite or fuse programming is authorized.

#### Follow-on cold-start, keyboard and picker report

The operator reported that the requested cold-start checks passed, USB keyboard hotplug passed, and the Upload PSBT file picker opened successfully. No test PSBT was available, so actual parsing/import, export and byte-exact round-trip remain untested. No per-cycle timings were supplied; do not infer startup latency or sustained reliability measurements from this report. USB keyboard hotplug acceptance does not establish USB mass-storage mounting or transfer access.

Checking the current launcher explains a further prerequisite before handing over a fixture: `scripts/rockos-chromium` constructs a private browser filesystem with volatile `/home/kiosk`, binds the application payload and selected runtime files, and explicitly rejects visible `/media` or `/mnt`. It does not bind a transfer directory into the browser. Thus the working picker alone does not establish a way to read a PSBT from a plugged-in USB drive. No `.psbt` files were found under the current local `artifacts/` tree. Earlier public fixture construction is documented above, but the standalone workflow first needs an explicit, bounded transfer path rather than broad host-mount exposure or an assertion that keyboard hotplug qualifies storage.

The next workflow task is to design and exercise that controlled transfer boundary with a deterministic public PSBT, retaining the unchanged stock image as the accepted boot/UI baseline. No fixture, filesystem exposure, image or board configuration was changed for this documentation update. Cold-start and keyboard passes are accepted from the operator report and were not rerun.

### Standalone policy/resource qualification preparation — 2026-11-01

Scope is the accepted `rockos-m1s-development-sd-20261031-browser-bind.img` (SHA-256 `bb29e13a44670f33c403aaf3ad2a4f5fc272d3d82a06e01d2671964c08338786`), not the keyboard/QR branch or camera integration. The user authorized resuming the original appliance roadmap. Basic cold-start/input passes remain accepted; they are not being rerun merely to reconfirm the operator report.

Threat boundary: the selected HTML is immutable, but browser input and removable/optical transfer data are potentially hostile; browser compromise, unintended persistent writes and host networking must not be dismissed because a UI appeared. The development kernel remains network-capable. No boot-authentication, physical-tamper resistance, guaranteed RAM erasure or production certification follows from this qualification. The known application nonce-verdict issue remains a separate upstream acceptance blocker.

The next qualification tools use a full-system ARM64 VM and a separately labelled boot-only native diagnostic derivative. Native firmware, kernel, DTB, boot arguments, application and root partition must remain unchanged; the diagnostic initramfs adds a bounded observer and RAM-only systemd unit. There is no diagnostic login, SSH service, application injection or browser-log replay. The accepted normal image remains the rollback. Only fixed public canaries and sanitized numeric/status data may be collected; root writes, persistent reports and user-data inspection are out of scope.

#### Acceptance matrix and evidence limits

| ID | Check | Required evidence | What it does not prove |
|---|---|---|---|
| SQ01 | Image identity and diagnostic isolation | Exact source/derived hashes, unchanged prefix/root bytes, unchanged kernel/DTB/boot-script bytes, filesystem checks and explicit initramfs delta | Reproducible vendor firmware or authenticated boot |
| SQ02 | Host filesystem policy | PID-1 mount state: system read-only; `/run`, `/tmp`, `/var`, `/home`, `/dev/shm` bounded tmpfs; boot not mounted; no swap; suppressed core dumps | Erasure of RAM or absence of every possible hardware persistence channel |
| SQ03 | Actual browser boundary | Live Chromium namespace's bounded confinement report: pinned HTML, network-socket denial, hidden host surfaces, read-only runtime, no-new-privileges and kernel-tunable write denial | Whole-appliance networking or correctness of every browser/OS security mechanism |
| SQ04 | Host networking | Non-loopback interfaces remain administratively down; inspect INET listener state, with no outbound test traffic; record VM fixture network separately | Kernel networking removal, inability of privileged compromise to enable a link, or physical radio absence |
| SQ05 | Normal session cleanup | Stop dependency owner; browser and broker inactive, owned payload/seat state gone, private browser canary inaccessible, no automatic session restart | Secure RAM erasure or cleanup of an independently instrumented native crash until exercised |
| SQ06 | Crash and restart behavior | VM forced failure through the real packaged lifecycle; fail-closed teardown and fresh-session canary absence, with exact fixture overrides recorded | Native driver/reset/power-loss behavior |
| SQ07 | Reboot persistence | Public canaries written only to verified volatile paths disappear across a guest restart; immutable input image remains unchanged | Native abrupt power-loss behavior or storage-controller guarantees |
| SQ08 | Resource baseline | Time to first observed Chromium process, sampled memory, actual peak if supported, CPU usage, cgroup limit/events and observation duration | Visible warning readiness, precise native startup latency from power-on, sustained workload acceptance or a true peak when only sampling is available |
| SQ09 | Native report handoff | Root-identical diagnostic boot on the board; bounded normal application session and sanitized console report after compositor shutdown | VM results becoming native results automatically |
| SQ10 | Native workload and controlled power loss | Separately coordinated public-vector workload, operator timing, canary recovery checks and actual interruption/recovery observations | Permission to interrupt the working eMMC installation, overwrite eMMC or program fuses |

Security checks are pass/fail invariants, not performance goals. Resource sampling establishes a baseline before optimization: retain the existing 900-MiB session limit, report unsupported counters honestly, and distinguish sampled maxima from kernel high-water counters. No OOM kill or memory-limit failure may be hidden as a successful workload. VM timing/resource numbers are not ODROID measurements. Visible application-readiness timing requires operator/display observation; a process existing is not a rendered warning.

The native observer's added cost must be included in evidence. It stops the preparation owner at its bounded deadline if the operator has not already ended the session, then reports after Cage releases the display. Public vectors only throughout. A diagnostic observer is not shipped production telemetry, and it must not alter service ownership or manufacture passing mount/network observations through its own namespace restrictions.

Build-host preparation found 11,494,760,448 bytes available and about 16.5 GB available RAM. To retain build headroom, the superseded display-only replay image `rockos-m1s-display-replay-20261031.img` was removed; its manifest and prior native evidence remain. The accepted application image, offline eMMC backup and separate recovery image were retained. No card/device writes or board changes were performed during this preparation.

#### Diagnostic construction evidence and native handoff

`scripts/build-sd-qualification` produced `artifacts/rockos-m1s-qualification-20261101.img`, SHA-256 `9743d7960a3bca5f9e12ef5c25b36d2e4325e8850a97d2f2cca7b96a948ff2b9`, in 46.31 seconds using `TMPDIR=/dev/shm`. Its adjacent manifest records verified source/derived boot filesystem checks, root filesystem check, unchanged prefix/root hashes, unchanged kernel/DTB/boot scripts and exact observer/unit/init identities. The accepted source hash was checked again before publication. An attempt to reuse the output path was refused with exit 1. No flashing occurred.

Earlier disk-backed construction attempts timed out. An isolated trace reached `e2fsck -fn` on the extracted boot partition; process diagnostics showed its child in uninterruptible `jbd2_log_wait_commit`. Direct isolated boot-file checks passed. RAM-backed temporary staging completed all original checks; no filesystem check was waived. The builder now honors standard `TMPDIR`, validates its path for the debugfs command parser and releases the extracted root after verification to reduce temporary disk use.

All three Python scripts parsed successfully before integration; `systemd-analyze verify config/qualification/rockos-qualification.service` passed. Invoking the observer unprivileged on the workstation returned sanitized FAIL with zero samples and no guest identified. This is a refusal-path check, not native acceptance.

For the native trial, preserve the accepted normal image and recovery media. Freshly identify the removable target and use the existing guarded `flash-sd` procedure with the diagnostic's exact hash; no device is authorized by this document. Boot with the existing display/touch/power arrangement and public data only. Note operator-observed time to the warning independently of process timing. Leave the session idle for the first bounded resource baseline; it ends after 120 seconds, or choose End Session earlier for a separately labelled shorter observation. Photograph the entire final diagnostic page including PASS/FAIL, memory, CPU, sample count and `QUALIFICATION END`. A missing page, timeout or failure is not acceptance. Restore the accepted normal image through the same guarded procedure if abandoning the diagnostic. Native report rendering and any board reflash remain unexercised here; do not run power-loss trials yet.

The first unflashed diagnostic above was superseded before hardware handoff. VM observation caught an incorrect observer assumption that every Chromium subprocess must have zero capabilities even inside a nested user namespace. Numeric-only evidence showed the main process had zero capabilities; sandbox children temporarily held namespace-local capabilities while retaining `NoNewPrivs=1`, all four host UIDs/GIDs equal to kiosk (996/991 in this fixture), and singleton mappings exclusively to kiosk. The corrected observer requires those host identities, no-new-privileges and exact non-root mappings for every Chromium process; a process in PID1's user namespace must still have zero effective/permitted capabilities. The original launcher's inner zero-capability self-check remains unchanged. This corrects the observer, not browser policy.

**Current native diagnostic:** `artifacts/rockos-m1s-qualification-20261101-host-identity.img`, SHA-256 `9ca3ec8e0236a9a6517f42c3e46e6f610e15877e72ce4b98ff0452eaa821f089`. Its full build/immutable-region/filesystem checks completed in 20.33 seconds. The superseded `9743d796…` image was removed; its manifest remains as historical construction evidence. Use only this current diagnostic for the handoff procedure above. It is still unflashed; native rendering and measurements remain open.

#### Final full-system ARM64 qualification — PASS

`scripts/qualify-sd-vm` completed both boots with overall PASS in `artifacts/qualification-vm-20261101-final/verdict.json`: lifecycle 298.997 seconds and cold restart 172.612 seconds, neither timed out, both QEMU exit 0, no missing required records. Source image identity and SHA-256 remained unchanged. The VM and current native diagnostic use the same observer SHA-256 `a718d7139f689b3259af8958abe0a5849c8a3c59194a5048804527890c920798`.

Observed passes: unchanged packaged preparation (except documented display fixture), live Chromium with the pinned HTML/confinement report, PID1 read-only root and volatile tmpfs, no swap/core persistence, non-loopback link down and no INET listeners, scoped kiosk privileges, enforced 900-MiB cgroup limit with no observed OOM, normal teardown, forced Cage SIGKILL teardown, no automatic restart, private/session canary absence in subsequent sessions, and volatile host-canary absence on a separate cold VM boot. Cleanup also checks session, broker and preparation cgroups. This is not an application UI/End Session click test: the normal path stops the preparation owner through systemd.

Fixture corrections are explicit, not appliance changes: load `crc32c_generic` for ext4's dynamic crypto dependency; replace native display discovery/Cage HDMI handoff with headless operation; extend preparation's native 30-second timeout to 180 seconds only under TCG so the unchanged trust walk can finish. The RAM orchestration unit is bounded to 900 seconds and the host to 1,200 seconds per boot. Preparation status is routed to the serial console; browser/seatd logs remain suppressed. Public canaries inside the browser's user-namespace tmpfs are created with the mapped kiosk identity after opening only the fixed directory, because host root is intentionally unmapped there. No real application data or credentials were collected.

VM-only measurements, not ODROID performance: the two 30-second observation windows yielded 17 samples each. Sampled maximum session memory was 288,464,896 and 291,074,048 bytes; kernel peaks were 289,009,664 and 291,332,096 bytes. Sampled accumulated session CPU was 39,570,710 and 39,523,045 microseconds. Observed system memory-pressure `some` delta was zero. The 500-ms setting is a sleep between sampling passes, not a guaranteed wall-clock sample period; process inspection/emulation adds overhead. The observer and cleanup elapsed about 40 seconds per window. Process presence and these emulated figures do not qualify native readiness, workload capacity or latency.

SQ01–SQ08 now have the bounded construction/VM evidence above; SQ09–SQ10 remain native operator gates. Physical radios, driver behavior, normal-image native resource use without observer overhead, sustained public workloads, abrupt power loss and production policy are still unaccepted. No existing native input/cold-start result was rerun or replaced.

### Native diagnostic pass and summary visibility correction — 2026-11-03

The operator reported successful guarded flashing/full readback of the `9ca3ec8e…` host-identity diagnostic. Photograph `/home/agent/.herdr-web-ui/paste-20261103-035319-ac89ba46.jpg` shows `QUALIFICATION PASS` and `QUALIFICATION END` at about 136.28 seconds of kernel uptime. Visible passes cover browser/host confinement, read-only root/write denial, volatile mounts, no swap, suppressed cores, links down/no INET listeners, memory-limit/no-OOM checks, stopped processes/units, removed session paths/canaries and no automatic restart. This accepts the bounded native observer run, not sustained workloads or production security.

Operator timing from power-on: initial EntropyLab page about 25 seconds, warning about 27 seconds (roughly two seconds later). These are approximate observations from one diagnostic boot, not repeatability measurements; kernel uptime at completion is a separate clock. Resource values and sample count were not visible in the photo. The operator reported that keyboard Page Up did not recover them; no repeated boot or keyboard check was requested to reconfirm that observation.

The diagnostic unit used `StandardOutput=journal+console` while the observer independently cleared/wrote `/dev/tty1`. Asynchronous forwarding can therefore scroll the summary away; the photo shows the forwarded detailed protocol rather than the compact page. Changed only that diagnostic unit to `StandardOutput=journal`. The packaged journald configuration already sets `ForwardToConsole=no` and volatile storage. Observer checks, application, normal runtime policy and cleanup are unchanged.

Affected-path smoke: `artifacts/qualification-console-20261103/verdict.json`, PASS in 178.82 seconds. The existing headless ARM64 fixture started the actual native observer systemd unit with a 30-second observation window, waited for successful service completion, synchronized the journal, and read the kernel VT text from `/dev/vcs1`. Assertions passed for complete detailed journal records, forwarding disabled, summary title/PASS/memory/CPU/sample count/END present, no scrolling CHECK protocol on the VT, and identical screen contents after five more seconds. QEMU exited 0 without timeout. `systemd-analyze verify` also passed. This proves guest VT contents, not physical HDMI rendering. The disposable smoke driver was removed; sanitized verdict/log evidence remains.

Corrected diagnostic built with all original filesystem/immutable-region checks in 16.11 seconds: `/dev/shm/rockos-m1s-qualification-20261103-console.img`, SHA-256 `a7d11a218cefa7bc06046b1835671da671e3a38aa086514b84c248d55423953b`. Its adjacent manifest records the changed diagnostic-unit identity. Host root had only 2,596,859,904 bytes available, so the new image and staging use RAM rather than filling the disk or deleting unrelated data. This is a temporary host artifact: recreate it after a host reboot using the documented builder, `TMPDIR=/dev/shm` and this output path. The normal rollback image and previously tested diagnostic remain untouched.

Next operator action is a separately guarded reflash when the SD is back in the workstation reader, followed by one idle resource-measurement run and a photo of the compact summary. The prior native policy PASS and 25/27-second observations remain accepted; the purpose is to recover missing resource evidence and verify corrected physical report visibility. No board/card/eMMC writes, remote shell, login fallback or power-loss test occurred during this correction.

### Native idle resource report and physical summary acceptance — 2026-11-04

The operator reported successful write/full readback of the corrected console diagnostic (`a7d11a218cefa7bc06046b1835671da671e3a38aa086514b84c248d55423953b`). Photo `/home/agent/.herdr-web-ui/paste-20261104-035901-466c6d42.jpg` shows the compact summary on the physical display: `QUALIFICATION PASS`, 35 checks, zero failed, and `QUALIFICATION END`. This closes the missing idle-report capture and physical summary-visibility gates for this run; no boot/input checks were rerun by the assistant.

| Photographed field | Value | Interpretation |
|---|---|---|
| Observed browser process | 1,792 ms | Relative to observer start; not power-on or visible-page latency |
| Elapsed | 123,615 ms | Observer run including cleanup, not total power-on time |
| Session sampled memory maximum | 595,718,144 bytes (568.12 MiB) | Cgroup sampled maximum, not guaranteed peak or browser-only RSS |
| Kernel memory peak | UNAVAILABLE | No native high-water figure is claimed |
| Session memory limit | 943,718,400 bytes (900 MiB) | Existing cgroup limit |
| Session CPU | 25,736,989 microseconds (25.737 CPU-seconds) | Sampled accumulated session CPU; not an idle-only utilization measurement |
| Samples | 190 | Actual count, not an assumed 500-ms effective cadence |
| System available memory sampled minimum | 1,683,947,520 bytes (1,605.94 MiB) | System MemAvailable; not additive with cgroup memory accounting |

This is one bounded native startup/idle baseline with the diagnostic observer present. The prior operator observations of initial page at about 25 seconds and warning at 27 seconds from power-on remain separate evidence. No additional timing or workload interaction is inferred from this photograph. Full workloads, true memory peak, native crash/reboot canary persistence, controlled power loss and production offline/security acceptance remain open. Preserve the current SD; the next gate is a defined public-workload measurement, not another report-format reflash.

### Native UI workload acceptance and public PSBT procedure — 2026-11-04

Operator confirmed exactly one minute of tab switching/scrolling with no noticed lag or freezing. Photo `/home/agent/.herdr-web-ui/paste-20261104-041328-2def21f3.jpg` shows PASS, 35 checks/zero failures, 194 samples, 123,422 ms observer elapsed, 594,280,448 bytes sampled maximum session memory, 943,718,400-byte limit, unavailable kernel peak, and 1,683,218,432-byte sampled minimum system MemAvailable. Enlarging the original photo confirms CPU **80,063,848 microseconds (80.063848 CPU-seconds)**; the earlier chat answer incorrectly transcribed this as 8.006 seconds. The correction does not alter the policy PASS or responsiveness report. CPU includes startup and the observation window, not only the interaction minute. This is a light UI workload, not transaction processing.

The operator previously reported an interrupted run/power cut and apparent non-boot; the later successful diagnostic and responsiveness report do not establish its cause or qualify power-loss recovery. Suspected board USB-C connection trouble is an operator hypothesis, not a verified hardware diagnosis. Prefer leaving the board connector seated and switching the adapter at a rated switched outlet after diagnostic completion; that remains a power cut, not an OS shutdown.

#### Public PSBT workload P15-PSBT-01

Reuse existing `entropylab-osk-v1/test/fixtures/psbt/locktime-rbf.b64`, already exercised in the earlier Ubuntu harness, without importing any fork application code. It is a synthetic unsigned fixture with a deliberately fictitious all-`ff` previous txid, not a transaction to fund, sign or broadcast. Binary length 187 bytes; SHA-256 `4dd0ad4f5eb5658fa2e09c5c3307a852a4ad66f132b72e7647c2f86679455440`. The manual 252-character entry handoff was withdrawn after the operator correctly identified that accurate transcription could not fit the two-minute window. No native PSBT trial was attempted under that procedure. The exact fixture is now embedded and validated in `scripts/rockos-stage-public-psbt`.

Independent host byte decoding consumed every PSBT byte and established: transaction version 2; one input, previous output index 5, sequence 4,294,967,293; one output; locktime 850,000; witness-UTXO claimed input 42,000 sats; output 40,000 sats; arithmetic difference 2,000 sats. Input script `001406afd46bcdfd22ef94ac122aa11f241244a37ecc`; output script `0014751e76e8199196d454941c45d1b3a323f1433bd6`. No previous transaction or chain validation is implied.

Workstation smoke used the exact release HTML, freshly verified SHA-256 `bdf048ebbf9286a3b18998f28e1cccef1f9f9a0284a880c1864875f903adeb8d`, in installed Chromium. Actual keyboard events entered all four lines into the visible editor with browser offline emulation enabled. Load succeeded; rendered values matched the independent decode. Five cycles of output amount 40,000 → 39,000 → 40,000 produced fees 2,000 → 3,000 → 2,000 sats. Exported base64 was decoded in memory: the 39,000 version differed only at the expected unsigned-transaction amount bytes, and each restoration matched the original input byte-for-byte. The application retained its unverified-claim disclaimer and ANALYSIS INCOMPLETE result. Screenshots verified the actual 1024×600 editor surface; no app internals were invoked to bypass parsing. Browser tab/process and disposable profile were removed. This is workstation functional evidence, not native workload acceptance or whole-appliance offline proof.

#### RAM-staged public PSBT workload P15-PSBT-02

The separate `--public-psbt` diagnostic stages a fixed preparation `ExecStartPost` hook in RAM. It requires the development profile, read-only root, RAM-backed `/run`, trusted root-owned payload/cleanup marker and pinned HTML before creating one root-owned 0444 file. No caller-supplied fixture/path, symlink traversal or overwrite is accepted. Dependent browser startup waits for this hook; failure refuses the session and invokes existing preparation cleanup.

The browser sees `/opt/rockos-session/public.psbt` through its **existing** read-only payload bind. No new host directory, block device, transfer media, camera, network or login interface is exposed. The source rootfs, normal launcher, application HTML, kernel, DTB and boot scripts remain unchanged. Normal/crash cleanup removes the whole session payload; the public fixture is recreated for each new session. This is diagnostic-only public data, not a production import/export channel or secure-erasure claim.

Native observation is **300 seconds**, starting before the warning, with the existing **345-second service fail-safe**. VM lifecycle observation remains 30 seconds and does not certify the native five-minute workload. Idle diagnostics without `--public-psbt` retain their original 120-second behavior and contain no fixture hook.

Native procedure after a separately coordinated guarded flash/full readback:

1. Keep the current image as rollback; do not flash until the designated SD is freshly identified. Leave eMMC/recovery media untouched. Boot with existing HDMI/touch/keyboard and normal power, Ethernet/OTG disconnected.
2. Acknowledge the warning and select **PSBT → PSBT Editor → Upload .psbt File**.
3. In the file picker, use **Ctrl+L**, enter `/opt/rockos-session/public.psbt`, and open it. This is a short filesystem path, not PSBT transcription. Do not select a file from external storage. Physical picker interaction is still an operator acceptance gate.
4. Confirm one input/one output, **42,000-sat claimed input**, **40,000-sat output** and **2,000-sat claimed fee**. Incomplete/unverified warnings are expected; stop if the values differ.
5. In the output diagram's sats box, use select-all to replace `40000` with `39000`; expect **3,000 sats** fee. Restore `40000`; expect **2,000 sats**. Perform five pairs, recording the completed count and any lag/error.
6. Let the diagnostic finish automatically rather than choosing End Session. Photograph the compact resource report; photograph transaction values too if practical. An interrupted or incomplete workload is not a completed measurement. Do not infer whole-appliance security or power-loss reliability from a PASS.

Construction and host smoke evidence:

- Built unprivileged from normal image `bb29e13a44670f33c403aaf3ad2a4f5fc272d3d82a06e01d2671964c08338786` using `TMPDIR=/dev/shm scripts/build-sd-qualification --public-psbt`; source/derived filesystem checks and unchanged-prefix/rootfs/kernel/DTB/boot-script checks passed.
- Candidate: `/dev/shm/rockos-m1s-qualification-20261104-public-psbt.img`, 2,298,478,592 bytes, SHA-256 `5c816238006a81bf75ee21c9c2d0e73c984a83611a0a244233dfdc6669101f8c`. Adjacent `.json` pins helper, drop-in, fixture, image and observer identities. This image resides in host RAM: do not reboot the build host before the handoff; a later rebuild requires its newly emitted hash, not an assumed old identity.
- The helper's binary fixture equals the existing upstream fixture byte-for-byte; ordinary workstation execution was refused. Reusing the output image path was refused before writing.
- Default-mode initramfs regenerated byte-identically to accepted console diagnostic initrd `34b53bca6268f799922bdab3d361b94a2a6e8d7c7590b363a11bf57e485bfe5d`, with no PSBT hook. Public-mode regeneration matched the built image's initrd and retained the 345-second bound.
- Workstation Chromium selected the actual binary file through its file-chooser API into unchanged pinned HTML, with offline emulation and a 1024×600 viewport. Rendered amounts/warnings matched the independently decoded values; five edit/restore pairs matched expected bytes. Additional Ctrl+A/keyboard entry of `39000` rendered the expected 3,000-sat fee. This does not qualify native GTK picker navigation, physical input or ARM64 resource usage.
- Two-boot ARM64 qualification **PASS**: `artifacts/qualification-vm-public-psbt-20261104/verdict.json`. Actual Chromium namespace checks verified exact fixture bytes, root:root 0444 mode, the existing read-only tmpfs payload bind, denied write-open and unchanged bytes. Checks passed initially, after normal cleanup/restart, after forced-crash cleanup/restart and on a cold guest restart. The payload/fixture disappeared after cleanup; existing host/inner confinement, disconnected networking, public-canary and no-auto-restart checks passed. Both boots have no missing required records; source image remained unchanged. This VM run uses no browser-debugging override and makes no UI-import or native resource claim.
- Separate ARM64 **UI import/edit PASS**: `artifacts/qualification-vm-public-psbt-ui-20261104-enter/verdict.json`, with `imported-40000.png` and `edited-39000.png` visually inspected at1024×600. The actual editor file chooser selected `/opt/rockos-session/public.psbt`; import reproduced the fixture hash. Normal UI keyboard events completed five40000→39000→40000 pairs; each rebuilt PSBT matched all expected bytes and displayed the corresponding2000/3000-sat claimed fee. The unverified/incomplete warnings remained. Physical GTK picker navigation, native timing and the five-minute board workload remain unaccepted.
- This UI-only VM added transient CDP FIFOs and a debugging-pipe launcher flag to its RAM payload solely for DOM inspection, keyboard input, file-chooser selection and screenshots. No app functions were called to bypass parsing; the HTML and source image remained unchanged. These overrides are **absent from the native image and the passing two-boot policy VM**. Initial UI-harness runs failed due to pipe inheritance, incorrect accessible-label selection, ambiguous coordinate/button targeting and incomplete Enter events; those reports are retained as failed harness evidence, not accepted workload runs. Correcting the harness required no native candidate or application change. The throwaway host script and its VM kernel/initramfs copies were removed after the successful smoke.
- Candidate provenance is also retained on disk at `artifacts/rockos-m1s-qualification-20261104-public-psbt.img.json`; the image itself remains at the RAM path above. No physical SD/eMMC writes, board changes or upstream application edits occurred. Next gate: freshly identify the designated SD, coordinate guarded flash/full readback, then exercise the physical file picker and five-pair workload. Preserve accepted normal/console images, backup and recovery media. Five-minute CPU totals are not directly comparable with the earlier approximately123-second idle/UI totals.

### Native PSBT acceptance and practical minimization priority — 2026-11-07

Operator reported the guarded flash/full readback passed, then confirmed the staged PSBT loaded without problems and all five edit/restore pairs completed with no issues. Photo `/home/agent/.herdr-web-ui/paste-20261107-142904-24438685.jpg` shows QUALIFICATION PASS/END,35 checks/zero failures,303510ms including cleanup,477 samples,597577728 bytes sampled maximum session memory (569.89MiB),943718400-byte limit (900MiB),98621302 CPU microseconds (98.621302 CPU-seconds), and1681096704 bytes minimum sampled system available memory (1603.22MiB). Kernel peak is unavailable;1808ms process observation is not UI startup latency. This accepts the bounded staged-public-file import/edit trial, not signing or external-storage transfer.

Operator explicitly accepts imperfect comparison parameters and requests earlier kernel minimization rather than exhaustive measurement. Preserve this working baseline and move to a separately named conservative kernel experiment. Approximate power-on-to-warning timing, working display/touch/keyboard, the same small public workload and existing automated confinement/cleanup checks suffice for an experimental go/no-go. Native crash/reboot/power-loss and production gates remain open but do not block this reversible experiment. No new board writes or reruns are implied by recording this decision.

#### First conservative kernel experiment (P44-K01)

`config/kernel-trim1.config` disables WLAN/wireless, Bluetooth/rfkill, sound, network filesystems, Btrfs, RAID/device mapper and debug information. Debug-info removal primarily reduces build artifacts; disabling unloaded modules need not improve boot time. It does not remove networking namespaces, BPF, cgroups, seccomp, MMC/ext4, HDMI video, USB HID/touch, UVC, thermal or frequency controls. Kconfig comparison against the earlier normalized vendor configuration retained those families except the expected audio-dependent HDMI I2S and Prodikeys MIDI support. Module-valued symbols decreased from2132 to1977; this is a configuration count, not a size or performance measurement.

Inputs: retained Hardkernel source archive `linux-72b282f7564db3b9436944b307b340fc2333a88e.tar.gz`, SHA-256 `0527757f831e1c8b25946b5e1385f08d89166ba609572fafda83e7765704dc1d`; captured config `f0b3632385e5898a2503fd70cf5fcae243f6480e8d64cee548ddb29156c7835f`; fragment `f81bcb2892ccdfcdfce4338ae56a720342c5f1aec6aa30c58b14f45705d5b824`; resolved config `affe22072431b7477a1ccfc5c1a24d8c4b00ea5ad9db6211510b00a6505e5e8d`. Retained Buildroot GCC15.3.0; `olddefconfig` and `kernelrelease` succeeded, producing `5.10.198-rockos-trim1`. This is a vendor-source candidate, not proof of exact original-kernel reconstruction.

Reproduction from the repository directory (use a new output path, not the accepted image):

```sh
BASE="$PWD"
SRC="$BASE/artifacts/kernel-reconstruction/linux-72b282f7564db3b9436944b307b340fc2333a88e"
OUT=/dev/shm/rockos-kernel-trim1-20261107
HOST=/home/agent/doggyballs/RockOS-Pi/buildroot-m1s-lite/output/host
export PATH="$BASE/artifacts/kernel-reconstruction/tools/bin:$PATH"
export ARCH=arm64 CROSS_COMPILE="$HOST/bin/aarch64-buildroot-linux-gnu-"
export PKG_CONFIG_LIBDIR="$HOST/lib/pkgconfig"
export PKG_CONFIG_SYSROOT_DIR=/
mkdir "$OUT"
# Apply once to a fresh extraction of the pinned archive:
patch -d "$SRC" -p1 < "$BASE/config/kernel-trim1-source.patch"
bash "$SRC/scripts/kconfig/merge_config.sh" -m -O "$OUT" \
  "$BASE/artifacts/kernel-reconstruction/boot/config-5.10.0-odroid-arm64" \
  "$BASE/config/kernel-trim1.config"
make -C "$SRC" O="$OUT" olddefconfig
make -C "$SRC" O="$OUT" HOSTLDFLAGS="-Wl,-rpath,$HOST/lib64" -j2 Image modules
```

The first compile stopped at missing host OpenSSL headers in `scripts/extract-cert.c`. The retained Buildroot host already supplies those headers/libraries: its pkg-config metadata and runtime library path resolve this prerequisite without changing the kernel's trust/signature configuration or installing host packages.

GCC15 then exposed a real vendor-source declaration/definition mismatch in `rkcif_do_start_stream` and `rkcif_do_stop_stream`: the header declares `enum rkcif_stream_mode`, while definitions used `unsigned int`. `config/kernel-trim1-source.patch` makes the two definitions match their existing public declarations. No warning suppression or camera-driver removal is used to bypass this error; callers retain the same API.

`scripts/build-sd-image` now reads the kernel release from the pinned input manifest, rather than hardcoding it. The default manifest still selects the accepted vendor kernel. `--manifest` permits a separate experimental manifest with a hash-pinned coherent kernel/module bundle; the builder rejects another module-release directory or modules already embedded in the runtime archive. The initramfs uses the selected kernel's rebuilt HID modules. Keep the firmware/runtime pins and captured board DTB unchanged for this experiment; never pair a new Image with old modules. Native boot/performance remains unaccepted until a complete candidate is flashed and observed.

Baseline builder smoke with the original pinned inputs passed: both filesystems passed `e2fsck -fn`; output size2298478592 bytes, SHA-256 `c7b11ccbda6596b6f4d072d8e04494c217daa8b7f787d8523c1769ea51157816`, release `5.10.0-odroid-arm64`. The newly generated smoke image/manifest were removed afterward; accepted images were untouched. This proves the original assembly path still runs, not candidate-kernel boot. The vendor config lacks PL011 and virtio transports required by the existing QEMU-virt fixture; do not claim a Debian-kernel VM pass verifies this native kernel.

Compile and bundle completed with GCC15.3 and warnings-as-errors retained. Patch reproduction against the pinned archive passed. Installed2098 rebuilt modules; every module's vermagic identifies `5.10.198-rockos-trim1`. Bundle `artifacts/kernel-trim1-inputs-20261107/kernel-trim1-bundle.tgz` SHA-256 `07ff8807f1b71dcd031850a259b6368fd1e3d75b5f9ec8429df658830609f510`; companion `sd-inputs.json` and `build-evidence.json` retain pins/evidence. Compiled output was archived in `artifacts/kernel-trim1-build-20261107.tar.gz`, gzip integrity passed, and only the newly created RAM build/staging directories were removed to make image-assembly room.

Measured artifact sizes: captured Image23386120 bytes versus candidate20332552; captured2256 modules/79254744 bytes versus candidate2098 modules/56830768 bytes. Source reconstruction/compiler differences confound attribution; these are not RAM or boot-time measurements. Candidate Image SHA-256 `c54a5f0aa00fe34fa437f477aa5d167294311364154eebae30e9aba9419333bd`; exact captured DTB retained, SHA-256 `869094bdb00ffb13278d2788a9c0e4c2d8493be575eaf10c9c48e393a64451e4`.

Actual alternative-manifest assembly passed both filesystem checks, producing `/dev/shm/rockos-m1s-kernel-trim1-20261107.img` (2298478592 bytes), SHA-256 `e0007962c623e14b9471aa2d2a9861c7aa1a54b92e7c800bcaec41a51907a867`. A separate real-command smoke supplied a mismatched module-release manifest: builder refused it without publishing an image or sidecar. Existing runtime/firmware input pins were unchanged. No native boot or performance result is claimed.

```sh
fakeroot scripts/build-sd-image \
  --manifest artifacts/kernel-trim1-inputs-20261107/sd-inputs.json \
  --inputs artifacts/kernel-trim1-inputs-20261107 \
  --output /dev/shm/rockos-m1s-kernel-trim1-20261107.img
```

Native trial image: `/dev/shm/rockos-m1s-kernel-trim1-psbt-20261107.img`, SHA-256 `30f7b83cac0291cdf0b809a15ad9fc4d4c5907f27df926505ae8b67870318dca`. Existing `--public-psbt` builder passed source/derived boot and root filesystem checks; root/prefix/kernel/DTB/boot scripts stayed byte-identical to the new normal candidate. Only diagnostic initrd/allocation metadata changed. Same187-byte fixture,300-second observation and345-second fail-safe as the accepted prior trial. Both image sidecars are retained under `artifacts/`.

Next is one lean physical trial, not another qualification campaign: freshly identify the designated SD in the reader, guarded flash/full readback, then measure approximate power-on-to-visible-warning time, confirm touch/keyboard and import the same public fixture; one39000/40000 edit/restore pair is sufficient to detect an obvious regression. Let the observer finish and record PASS/FAIL plus any obvious lag and available resource numbers. No need to repeat five pairs or perfect timing measurements. Preserve rollback/eMMC/recovery; native crash/reboot/power-loss and production gates remain deferred. At handoff, read-only `lsblk` showed no removable card; no device writes occurred.

The complete native-trial image is also durable at `artifacts/rockos-m1s-kernel-trim1-psbt-20261107.img.xz`, SHA-256 `5bc36579ee705c1f34cb541c5b3adf112c94a210bdfa92e07d427146fbdaa036`. XZ integrity passed; streaming decompression hashed to the exact trial-image SHA-256 above. It survives workstation reboot; if necessary restore it to RAM (not the nearly full root disk) and copy its retained adjacent image manifest from `artifacts/`. The uncompressed trial image is currently available at its `/dev/shm/` path. No accepted image, card or eMMC was overwritten.

#### First trimmed-kernel native acceptance — 2026-11-07

Operator reported guarded flash/full readback passed for trial image `30f7b83cac0291cdf0b809a15ad9fc4d4c5907f27df926505ae8b67870318dca`, then approximate warning-screen time23seconds, normal public PSBT edit/restore behavior and no new lag. Photo `/home/agent/.herdr-web-ui/paste-20261107-155323-a3a854f6.jpg` shows QUALIFICATION PASS and END,35 checks/zero failures:

- Elapsed303204ms (303.204seconds),474 samples.
- Sampled maximum session memory601944064 bytes (574.06MiB); limit943718400 bytes (900MiB).
- Accumulated session CPU65217163 microseconds (65.217163 CPU-seconds).
- Minimum sampled system available memory1680490496 bytes (1602.64MiB).
- Kernel memory peak unavailable. Observed browser-process1775ms is not UI-ready latency.

This accepts the bounded native boot/public-workload/confinement-cleanup trial for the first trimmed kernel. Approximate visible warning improved from the earlier~27seconds to~23seconds; this is an operator observation, not a controlled benchmark. Sampled session maximum is4.16MiB above the previous five-pair run (569.89MiB), not a demonstrated RAM reduction. The new one-pair procedure differs from the previous five-pair workload; lower accumulated CPU does not establish an efficiency gain.

Keep the current SD as the working trimmed-kernel development baseline and retain the older rollback images. No repeat run or immediate reflash is needed. Final minimization, native forced-crash/reboot persistence, power-loss and production/offline certification remain open.

#### Second targeted kernel reduction (P44-K02) — 2026-11-07

`config/kernel-trim2.config` is layered after the captured configuration and `config/kernel-trim1.config`. It removes broadcast TV/DVB/radio/SDR, infrared remote controls, virtual media devices, non-UVC USB capture families, CAN, auxiliary character LCDs, external Ethernet switch drivers and selected server NIC families. The application/runtime, firmware, captured board DTB and the existing two-signature source compatibility patch are unchanged.

Dependency review deliberately retained SCSI core (USB storage needs it), IIO/ADCs, Rockchip CSI/ISP/RGA, HDMI/CEC, USB host/input/UVC, PCI/NVMe, USB Ethernet, the onboard STMMAC/DWMAC/Realtek PHY stack, and namespace/seccomp/BPF/cgroup support. No new camera or storage access is added.

Actual `olddefconfig` resolution exposed reverse selects from six vendor-specific iSCSI/FCoE/RDMA offload drivers: they would re-enable the requested Broadcom/Chelsio/Emulex NIC families. The fragment disables those offload drivers too, rather than claiming an ineffective parent-only trim. Generic SCSI/RDMA infrastructure remains. Removed derived helpers are NXP switch `PCS_LYNX`, the server-NIC `MDIO` helper (not the retained `MDIO_BUS`/PHYLIB/PHYLINK board bus), DVB media-controller support and the infrared-only BPF hook; the board's `PCS_XPCS` and general BPF support remain unchanged.

Resolved configuration checks passed: every requested fragment setting held, UVC/USB-storage remain modules, DRM_ROCKCHIP/HID-multitouch/onboard Ethernet/storage and confinement selections retain their prior values outside the documented removals. Module-valued config symbols decreased1977→1716; this is not yet a module-file count or performance result. Full config delta and hashes: `artifacts/kernel-trim2-config-evidence.json`.

Reproduction uses the first-pass build recipe and the same source/toolchain, with both fragments supplied to `merge_config.sh` in order:

```sh
bash "$SRC/scripts/kconfig/merge_config.sh" -m -O "$OUT" \
  "$BASE/artifacts/kernel-reconstruction/boot/config-5.10.0-odroid-arm64" \
  "$BASE/config/kernel-trim1.config" "$BASE/config/kernel-trim2.config"
make -C "$SRC" O="$OUT" olddefconfig
make -C "$SRC" O="$OUT" HOSTLDFLAGS="-Wl,-rpath,$HOST/lib64" -j2 Image modules
```

For this build, the preserved first-pass build archive was restored to its original `/dev/shm/rockos-kernel-trim1-20261107` workspace for incremental reuse; the new release is separately named `5.10.198-rockos-trim2`. Both first-pass normal and diagnostic images are preserved as XZ archives under `artifacts/`, with their manifests. Their uncompressed RAM copies were removed to make build room; the accepted SD was not touched. This supersedes the earlier statement that the trim1 images remain available uncompressed in RAM.

Second-pass Image/modules compiled successfully with GCC15.3 and warnings-as-errors retained. The installed bundle contains1709 modules/47338592 bytes, versus trim1's2098/56830768:389 fewer modules and9492176 fewer module bytes. The kernel Image is20195336 bytes versus20332552 (137216 fewer bytes). This primarily reduces driver payload; no native speedup is inferred.

Every installed module's vermagic matches `5.10.198-rockos-trim2`; `depmod -e -F System.map` succeeded with empty stderr. Packaging checked the ARM64 Image header, exact captured DTB hash and unchanged runtime/BusyBox/firmware input hashes. Bundle `artifacts/kernel-trim2-inputs-20261107/kernel-trim2-bundle.tgz`: SHA-256 `6106b6c10d78edad9d59bb06f68286327035cef0f1cf540e567bab54cc5ca682`; Image `974382af1e3bb861d9587373344069186699da27d3ddb3245fcd07d26bc3be08`; resolved config `77fc3b5973e73067f0b9a7504e0466688456eeb665d1fe02c1f2b7d9ab2e5d97`. The companion `sd-inputs.json` and `build-evidence.json` retain the selected release and identities. Physical boot, performance and camera operation remain untested for this candidate.

Normal SD assembly passed both filesystem checks: `/dev/shm/rockos-m1s-kernel-trim2-20261107.img`,2298478592 bytes, SHA-256 `b58ea245a94de96d3a60a68af7f0cf20c049b16e6af07ecba4299d21c524bdae`. The existing public-PSBT diagnostic builder then produced `/dev/shm/rockos-m1s-kernel-trim2-psbt-20261107.img`, SHA-256 `62b13e7a73e6f24b85126d32e3ec95d1190eda2b72c52bd56620e7bb49ae343c`. Source/derived boot and root filesystem checks passed; root, prefix, kernel, exact captured DTB and boot scripts remain unchanged from the new normal candidate. Same300-second window/345-second fail-safe and public fixture; no UI/runtime policy changes. Both generated image manifests are retained under `artifacts/`.

The second build workspace was archived as `artifacts/kernel-trim2-build-20261107.tar.gz` and passed gzip integrity checking before its RAM copy was removed. Newly created module staging and the throwaway packaging helper were removed after successful packaging; no source or accepted-image archive was deleted.

Next hardware step is a freshly identified SD and guarded flash/full readback of the trim2 public-PSBT image. Reuse the lean trim1 procedure: approximate warning time, touch/keyboard, one public PSBT39000/40000 edit/restore pair, and final diagnostic summary. No repeat five-pair workload or controlled benchmarking requested. Until that trial passes, trim1 remains the accepted native baseline; camera operation, forced-crash/reboot persistence, power-loss and production certification remain separate gates. No SD/eMMC writes occurred in this preparation.

Both trim2 variants are durable under `artifacts/`, with XZ integrity and decompressed-image SHA-256 round trips passed:

- `rockos-m1s-kernel-trim2-20261107.img.xz`: compressed SHA-256 `5f026b1cb0a7c4a66b32c0da12da2ea52715fc5693f0499cafc6f3bb86b92de0`; decompresses to the normal-image hash above.
- `rockos-m1s-kernel-trim2-psbt-20261107.img.xz`: compressed SHA-256 `e23a15cf33ecde2c1dabe02269b866e57ea6d0bd418ffb7b63fcee9a1a6119ca`; decompresses to the trial-image hash above.

Both uncompressed trim2 images currently remain in `/dev/shm/`; after workstation reboot, restore to RAM rather than the nearly full root disk and restore the corresponding retained manifest. Disk-image length remains2298478592 bytes because partition sizes are unchanged; the measured reduction is kernel/module payload, not a smaller partition layout.

#### Second trimmed-kernel native diagnostic — 2026-11-08

Operator reported guarded flash/full readback passed for the trim2 trial, then supplied `/home/agent/.herdr-web-ui/paste-20261108-005737-ebda986f.jpg`. Photo shows QUALIFICATION PASS and END,35 checks/zero failures,303470ms elapsed,475 samples,592244736-byte sampled maximum session memory (564.81MiB),943718400-byte limit (900MiB),55461569 CPU microseconds (55.461569 CPU-seconds), and1692454912-byte minimum sampled available memory (1614.05MiB). Kernel peak unavailable;1784ms browser-process presence is not UI-ready latency.

Operator says warning time was about the same as trim1 (~23seconds); no startup improvement is observed. Sampled session maximum is9.25MiB lower than the prior trim1 trial, but one run does not isolate the effect of kernel trimming. Lower CPU total likewise does not prove improved efficiency, particularly while completion of the requested PSBT pair and input/lag observations remain unconfirmed. This records the native diagnostic pass, not yet full workload acceptance. Ask for the missing observations only; no rerun or reflash is needed to reconfirm the photographed PASS. Keep trim1 rollback and the current SD; production/crash/persistence/power-loss gates remain open.

#### Trim2 public-workload acceptance — 2026-11-08

Operator subsequently explicitly confirmed “Yes psbt worked properly.” Combined with the photographed35-check/zero-failure diagnostic and unchanged approximate warning time, this closes the bounded trim2 native boot/PSBT/diagnostic trial. It does not add a separate physical touch/keyboard or no-lag observation beyond the reported working PSBT workflow. Trim2 is an accepted development baseline, not production certification; retain trim1 rollback. Operator reports the SD is back in the reader. No repeat run or further flash is required merely to record this acceptance, and no device writes occurred in this update.

#### Bounded startup attribution (P15-BOOT-TIME) — 2026-11-08

Trim2 remains the accepted baseline; its second driver reduction did not noticeably improve the approximately23-second warning time. This diagnostic adds observation, not a startup optimization. `build-sd-qualification` inserts two shell-builtin `/proc/uptime` samples into the diagnostic initramfs, immediately after mounting `/run` and after root checks/before diagnostic staging. The exact two-line marker is root-owned0600 beneath root-owned0700 `/run/rockos-qualification`; normal `config/sd/init` is unchanged.

The observer validates the bounded marker and queries fixed numeric systemd manager/service properties once while the session runs, before cleanup. The compact final page reports initrd uptime, systemd userspace, preparation main start/exit, seat/session main starts, observer start, first observed Chromium and final-summary uptime. Browser presence retains the old observer-relative measurement as well. `/proc/uptime` and monotonic are distinct clocks; no suspend during the trial. Service-main start is not compositor readiness; Chromium presence is not warning readiness. Missing/untrusted/malformed timing or unavailable systemd properties produce explicit unavailable values, not fabricated intervals or additional confinement PASS/FAIL checks.

Native handoff uses the default120-second idle diagnostic, no staged PSBT and no repeated transaction exercise. On one cold boot, note approximate power-on-to-warning and, if practical, power-on-to-final-summary times with the same stopwatch; leave the warning visible until the final page appears and photograph it. The external final-summary elapsed time minus reported final kernel uptime is only an approximate pre-kernel estimate with observation/console-render error, not a firmware measurement. No real secrets, journal collection, browser instrumentation, runtime policy changes or automatic hardware writes.

Built `/dev/shm/rockos-m1s-trim2-startup-timing-20261108.img`,2298478592 bytes, SHA-256 `4d4e417c0144dac374d8edbff4302df0116536dae64111f6ee66683fa354eede`, from normal trim2 SHA-256 `b58ea245a94de96d3a60a68af7f0cf20c049b16e6af07ecba4299d21c524bdae`. Builder verified source/derived boot and root filesystems, byte-identical rootfs/firmware prefix and unchanged kernel/DTB/boot scripts; only diagnostic initrd and boot allocation metadata changed. Default120-second observation,345-second independent fail-safe and900MiB session limit remain unchanged.

Throwaway boundary smoke passed for valid and malformed/reversed/oversized/non-ASCII marker data, missing/non-root-owned marker files, absent/zero/invalid systemd properties, query timeout and pre-identity query refusal. Optional timing failures preserve explicit unavailable status without changing qualification checks. The archived trim2 PSBT image remains rollback; its redundant uncompressed RAM copy was removed to make construction room, superseding the earlier statement that both trim2 image variants remain uncompressed in RAM.

Native-format console smoke ran the actual observer inside an ARM64 VM with only its `/dev/tty1` output redirected to the VM serial console and the harness selecting native formatting. It passed35 checks/zero failures and rendered23 lines, maximum58 columns, including all numeric timing fields, resource figures, limits and QUALIFICATION END. Evidence: `artifacts/startup-timing-native-console-vm-20261108/verdict.json`. This verifies the emitted console page, not physical1024×600 HDMI rendering or native timings; the disposable runner was removed afterward.

The timing trial is durable at `artifacts/rockos-m1s-trim2-startup-timing-20261108.img.xz` with adjacent `.img.json`. Compressed SHA-256 `6b7bfd12ecd77f3f1933cc4aeb81f6c4d46f85e9a9c1f8eca529e0abfd5af31a`; XZ integrity and decompression to the exact uncompressed image hash above passed. The uncompressed image currently remains in `/dev/shm/`; restore from this archive after workstation reboot. Accepted trim2/trim1 rollback archives are untouched.

Fresh read-only media inventory identified `/dev/sdb`,15931539456 bytes, USB reader serial000000002961, both partitions unmounted. `flash-sd --check` passed target metadata and timing-image hash checks; no writes occurred. Reader serial is not unique card identity; the write path still requires root, exclusive access and exact operator confirmation without a card swap.

Integrated `qualify-sd-vm` two-boot ARM64 run passed lifecycle and cold-restart phases,35 observer checks per boot, with source image unchanged. Each boot supplied all timing values with explicit availability, positive numeric values and ordered milestones within each separate clock domain. Existing normal cleanup, forced-crash cleanup/no automatic restart and fresh-session/cold-canary checks passed. Evidence: `artifacts/startup-timing-vm-20261108/verdict.json`. These use the retained Debian VM kernel and synthetic VM init boundaries, not the native trim2 kernel or physical-board timings. The built native trial remains unflashed/unmeasured; no startup improvement is claimed.

#### Native startup timing result — 2026-11-08

Operator reported flash/full-readback PASS, then approximately25 seconds power-on to warning and2m18s (138seconds) power-on to final summary. Photo `/home/agent/.herdr-web-ui/paste-20261108-022859-b33b6f5d.jpg` shows QUALIFICATION PASS/END,35 checks and zero failures. Native final page is readable; no repeat run is needed to accept this observation.

Photographed timestamps (milliseconds): observer elapsed123541; initrd run-mounted uptime1870; root-ready uptime2280; final-summary uptime135410; systemd userspace monotonic2642; preparation main start5217/exit11007; seat main start11016; session main start11509; observer start11872; browser observed13318; browser observed after observer1446. Resource figures: sampled session maximum587915264 bytes (560.68MiB), kernel peak unavailable,943718400-byte limit,25628694 CPU microseconds,190 samples,1693814784-byte minimum sampled available system memory (1615.35MiB). The idle window is not comparable to the previous300-second PSBT CPU totals.

Direct same-clock intervals: initrd run-mounted to root-ready0.410s; preparation main lifetime5.790s; preparation exit to seat main start0.009s; seat to session main start0.493s. [INFERENCE] External138s minus final kernel uptime135.410s gives roughly2.59s before kernel time, including stopwatch/console presentation error. Assuming no suspend and approximate alignment of uptime/monotonic origins, browser observation maps to about15.91s after power-on, leaving roughly9.09s until the reported warning. That residual is not a measured render duration or proof of an application bottleneck; browser observation is sampled process presence, not executable start or page readiness.

The evidence points to preparation (5.79s directly measured) and the browser-observed-to-warning interval (~9s inferred) as better investigation targets than another broad driver trim. No specific preparation operation or browser/render cause is established yet. The25s warning versus prior~23s is not a controlled regression measurement. Kernel/application/runtime policy remained unchanged for this diagnostic; preserve current SD and rollback images, with no repeat PSBT acceptance run or immediate reflash required.

#### Final focused driver trim (P44-K03) — 2026-11-08

Operator requested preferably one more broad kernel trim and accepted reversible candidate boot risk. `config/kernel-trim3.config` is layered after trim1 and trim2, with release `5.10.198-rockos-trim3`. It removes RDMA/InfiniBand, remote NVMe host transports and NVMe targets, the SCSI_LOWLEVEL discrete-controller/iSCSI/UFS family, SoC V4L capture/CSI/ISP pipelines, external RK628 capture bridges, joystick interfaces/drivers and the input-event debug logger. This is the final planned broad driver pass, not a production-minimal kernel or a promised startup optimization.

Dependency boundaries: `drivers/scsi/Kconfig` places discrete controllers behind SCSI_LOWLEVEL, while `drivers/usb/storage/Kconfig` depends directly on SCSI (and USB_STORAGE for UAS). The SCSI core/disk driver, MMC, USB storage/UAS and local PCI/NVMe remain unchanged. V4L_PLATFORM_DRIVERS wraps the SoC capture menu; USB UVC and DRM display are separate, and the V4L_MEM2MEM/RGA path is retained. `VIDEO_RK628_CSI` initially selected VIDEO_ROCKCHIP_HDMIRX_CLASS across the disabled platform menu; explicitly removing the unused external capture bridge resolved that warning. This is HDMI input capture, not board HDMI display output.

IIO/ADCs, input-misc/power keys, USB host/gadget/recovery, DRM/HDMI/CEC, UVC, thermal/cpufreq/regulators, onboard Ethernet/PHY and confinement/crypto settings deliberately remain unchanged. Do not infer that every unused sensor driver is gone. Final olddefconfig completed with empty stderr and every requested setting resolved. Module-valued config symbols decreased1716→1593; full normalized delta and protected-family checks are retained in `artifacts/kernel-trim3-config-evidence.json`. Resolved config SHA-256 `3e8a539b845b046c2eedaa6804f7b124ce1ff4f4db1730d379d03e78d1a77237`.

Reproduction uses the retained source/toolchain and first-pass recipe above, supplying captured config then `config/kernel-trim1.config`, `config/kernel-trim2.config`, `config/kernel-trim3.config` to `merge_config.sh`, followed by olddefconfig and `make ... -j2 Image modules`. The trim2 build archive was restored to its original `/dev/shm/rockos-kernel-trim1-20261107` path for incremental reuse. Kernel/modules compiled successfully with GCC15.3 and the existing source compatibility patch; no warning suppression or source changes were introduced. Native boot remains untested until the candidate is physically exercised.

Verified archived trim2 normal and startup-timing images remain durable under `artifacts/`; their redundant uncompressed RAM copies were removed to make build room. This supersedes earlier claims that those copies remain in `/dev/shm/`. Existing SD, eMMC and rollback archives were untouched.

Installed bundle checks passed:1575 modules/34171904 bytes versus trim2's1709/47338592, a reduction of134 module files and13166688 bytes (~27.8% of module payload). Kernel Image20193288 bytes versus20195336, only2048 bytes smaller; no meaningful kernel-load speedup is inferred. Every installed module's vermagic matches `5.10.198-rockos-trim3`; `depmod -e -F System.map` passed with empty stderr. ARM64 Image header and exact captured DTB hash passed, and runtime/BusyBox/firmware input hashes remain pinned unchanged.

Inputs: `artifacts/kernel-trim3-inputs-20261108/`, with `sd-inputs.json` and `build-evidence.json`. Kernel bundle SHA-256 `62031ec47cdf2fe70918b91b81a5739fe3af2bf86757606e5811e4d79fcc02fa`; Image SHA-256 `eb2e5afe9ddc20df67ac68506af6b342c799f3508eb1020721e986c7aca8f902`. The matching HID modules are supplied by this bundle, never reused from trim2.

Complete normal SD assembly passed both filesystem checks: `/dev/shm/rockos-m1s-kernel-trim3-20261108.img`,2298478592 bytes, SHA-256 `dfeeb2953fe65ff11a906fbbbb3853e1ecb35f36eed31a8527edf2fcc4e6a526`. Public-PSBT trial: `/dev/shm/rockos-m1s-kernel-trim3-psbt-20261108.img`, same disk length, SHA-256 `1436bb5cfe30827202e321dd6c079770ddef489299ef9981f5f1602d937ae014`. Diagnostic builder verified source/derived boot and root filesystems, byte-identical root/prefix relative to the new trim3 normal image, and unchanged kernel/DTB/boot scripts between those two trim3 variants. The root module tree necessarily differs from trim2; the pinned userspace/application inputs do not.

Trial retains the existing187-byte public fixture,300-second observation,345-second fail-safe,900MiB session limit and compact startup timeline. One native cold boot, approximate warning time, working HDMI/touch/keyboard, one39000→40000 PSBT edit/restore pair and final diagnostic photo suffice; no five-pair workload or controlled timing campaign requested. This trial is to detect regressions from the final driver trim, not requalify the unchanged application.

Incremental build archive `artifacts/kernel-trim3-build-20261108.tar.gz` passed gzip integrity before its RAM build/staging directories and disposable packaging helper were removed. No Debian-kernel VM rerun is claimed to verify trim3: the native vendor kernel lacks the existing QEMU-virt fixture's PL011/virtio configuration. Physical boot, camera and performance remain untested for this candidate.

Fresh inventory found `/dev/sdb`,15931539456 bytes, USB reader serial000000002961, both partitions unmounted. `flash-sd --check` passed the new trial hash and target metadata without writes. The reader serial is not unique card identity; guarded write still requires exclusive device access and exact operator confirmation without swapping media. No SD/eMMC writes occurred during preparation.

Both trim3 images and adjacent manifests are durable under `artifacts/`. XZ integrity and streaming decompression to the exact normal/trial hashes above passed. Compressed normal-image SHA-256 `2ad3f04f211078fa5aed5a345869ea304e93d8753f6df5dbb490769e0d0ef399`; compressed public-PSBT image SHA-256 `ebbd86eb28c962568f1d41175acd2968b92f940d5fd135e9bfb3ec62b26cd83a`. Both uncompressed trim3 variants currently remain in `/dev/shm/`; after workstation reboot restore the desired archive to RAM and copy its retained manifest rather than filling the root disk. Trim2 and trim1 archives remain untouched.

#### Final trim native acceptance — 2026-11-08

Operator reported guarded flash/full-readback PASS, then “psbt test passed, startup about25 secs.” Photo `/home/agent/.herdr-web-ui/paste-20261108-134310-5dac18ed.jpg` shows QUALIFICATION PASS/END with35 checks and zero failures. This accepts trim3 for the bounded native boot/public-PSBT/diagnostic trial. No separate physical touch/keyboard/no-lag observation is added beyond the reported successful PSBT workflow. Keep trim3 as development baseline and trim2 as rollback; no repeat test or reflash is needed.

Photographed values: elapsed303513ms; initrd run-mounted uptime1860ms/root-ready2220ms; final-summary uptime315800ms; monotonic systemd userspace2614ms, preparation start5244ms/exit11052ms, seat main start11459ms, session main start11948ms, observer start12297ms, browser observed14223ms (1926ms after observer). Sampled session maximum596062208 bytes (568.45MiB), kernel peak unavailable,943718400-byte limit,81309253 CPU microseconds (81.309253 CPU-seconds),475 samples and1689047040-byte minimum sampled available memory (1610.80MiB).

Preparation again took about5.8 seconds (5.808s versus prior timing trial5.790s). Approximate warning time stayed25 seconds: the final trim reduced driver payload but produced no observed startup improvement. These are not controlled CPU/RAM or per-stage performance comparisons, and no power-on-to-final-summary stopwatch measurement was supplied for this run. Do not infer firmware time or visible-page readiness from its browser-process timestamp.

This closes the final planned broad driver pass, not production kernel/security qualification. Next performance work should investigate the measured preparation stage and browser-to-warning interval without weakening integrity or confinement. Native forced-crash cleanup, persistence/reboot canaries, coordinated power-loss testing, camera operation and production/offline gates remain separate. No hardware writes occurred while recording this acceptance.

#### Prototype Linux-stage splash (P56) — 2026-11-08

Operator deferred further boot-time optimization to the next version: approximately25s startup is acceptable for the prototype. Requested the existing EntropyLab logo somewhere in the boot sequence and removal of Linux penguins. Accepted trim3/trim2 rollback archives and eMMC remain untouched; redundant uncompressed trim3 normal/PSBT RAM copies were removed for build headroom, superseding the earlier RAM-copy statement.

Implementation: `scripts/build-sd-image` embeds `scripts/rockos-splash`, the fixed P6 pixel asset and two service files from `config/splash/` in its initramfs. `config/sd/init` stages these into root-owned RAM paths only after existing SD identity/read-only-root checks, publishing the preparation drop-in last. Failed cosmetic staging removes its partial integration; it does not bypass root checks. The unchanged upstream application and packaged root runtime are not edited.

The source asset is the existing `/home/agent/doggyballs/entropylab/src/assets/logo-dark.svg`, copied byte-for-byte to `config/splash/logo.svg`, SHA-256 `9125034467a970bc8fbac4d735f42d00410fdb4fa81a0b28c80dae17f4fbb745`. Its paths were rasterized on a black1024×600 canvas with `translate(392 120) scale(0.35294117647058826)` using host-only resvg, then RGB P6 encoding. `logo.ppm` SHA-256 `62b52377a6c45f556f24b75647ed6f054efb23f621b88cfa4239e53ac8efc04f`. No rasterizer or external rendering dependency is added to the appliance.

The bounded renderer validates fixed resolution, supported true-color channel layouts, stride, virtual offsets and mapped bounds before claiming tty1. It only owns a VT initially in KD_TEXT, records ownership before KD_GRAPHICS, and restores on termination. ExecStopPost recovers ownership after SIGKILL. Preparation synchronously stops it before seatd/Cage and on preparation failure; no late splash restore is allowed to race the compositor. The service has a30s runtime deadline and10s stop-phase bound. Unsupported/unavailable framebuffer or bad asset fails cosmetically. The boot command adds only `logo.nologo=1`; both HDMI and serial consoles remain, with no `quiet` flag. The earlier Hardkernel firmware logo is unchanged; this is not a promise of uninterrupted branding from power-on through the warning.

Verification exposed and corrected two issues: a Python-per-pixel32-bit renderer exceeded the emulated runtime deadline, replaced with byte-aligned channel slice copies; the initial2s stop bound killed recovery before it completed under emulation, increased to10s. Initial VM setup also required modern virtio-mmio transport to expose its GPU. These unsuccessful attempts are not native-board failures.

Passing real ARM64 VM evidence: `artifacts/prototype-splash-vm-20261108-f/verdict.json`, `protocol.log` and `frame.png`. All9 splash checks passed: initial text mode, normal stop, SIGKILL recovery, malformed asset, preparation failure, restoration before session, existing observer, cleanup text mode and deadline recovery. The actual virtio framebuffer scanout matched all614400 intended RGB pixels and was visually inspected. Actual packaged preparation, Cage/Chromium and the existing observer ran; all35 confinement/cleanup checks passed, with unchanged application hash. Throwaway host checks separately covered RGB565/BGR565/XRGB8888/XBGR8888/ARGB8888 pixel values, offsets, padded-stride guards, and rejection of unsupported dimensions/depth/channel overlap/reversal/short buffers. No native startup-performance claim follows from these results.

VM limits: Debian6.12.113/QEMU virt replaces vendor kernel/firmware/DTB and native initramfs startup; the smoke stages the exact splash bytes into RAM. Existing VM display-discovery and headless-Cage overrides remain. The real VT and framebuffer are exercised, but Rockchip framebuffer behavior, native initramfs staging, physical HDMI output, disappearance of native penguins and the visible compositor handoff require the operator's final-image boot. The slow emulated preparation can outlast the splash deadline; the explicit normal-stop test separately exercises deliberate release.

Final candidate `/dev/shm/rockos-m1s-prototype-splash-20261108.img`:2298478592 bytes, SHA-256 `f9ba4ffd70a0736c2a1c846515158a69a38f093ba8612373db707957c85bce68`, adjacent `.img.json`. Construction passed both filesystem checks. Extracted final boot command/initramfs contain the exact VM-passed renderer, pixel asset, service and preparation drop-in, plus penguin suppression and both consoles. Accepted trim3 input pins and kernel/DTB hashes match; new filesystem UUIDs remain intentional. This is a normal development image, not a timed diagnostic/public-PSBT trial. It is unflashed and not natively accepted.

The final image's durable archive and adjacent manifest are `artifacts/rockos-m1s-prototype-splash-20261108.img.xz` and `.img.json`; XZ integrity and streaming decompression to the exact final SHA-256 passed. The uncompressed image remains in RAM; restore the archive and copy its manifest after workstation reboot. Disposable smoke scaffolding was removed after retaining protocol, verdict and screenshot evidence. Final `flash-sd --check` passed for `/dev/sdb`,15931539456 bytes, USB reader serial000000002961, with no writes. Reader serial is not unique card identity; write mode still requires exclusive access and exact operator confirmation without a media swap. Next: guarded SD flash/full readback, one cold-boot video through the application warning to inspect logo/penguins/handoff, then basic input and End Session. No repeated PSBT campaign or timed diagnostic is required for this cosmetic change.

#### Splash title and application version — 2026-11-08

Operator subsequently reported flash/full-readback “pass”, then “Looks great” and explicitly declined a video check. Record original splash appearance acceptance for image `f9ba4ffd70a0736c2a1c846515158a69a38f093ba8612373db707957c85bce68`; do not invent separate input, End Session or per-stage observations. Requested and approved a clean EntropyLab title above the logo and smaller release/edge/commit label below, omitting a web address.

`scripts/splash.py` composes the existing logo with DejaVu Sans Bold42 title and regular22 version lettering on the build host. Current image says `v1.0.0`. Edge/explicit-commit formatting requires an explicit channel plus full40-hex source commit and displays12 hex characters; these are format cases, not evidence of an installed edge application. The existing acquisition/runtime policy remains release-only until its separate edge pipeline is implemented. Short splash IDs are not verification badges.

`build-sd-image` takes identity from its hash-pinned runtime archive, requires matching packaged release metadata, and hashes the actual packaged HTML against both recorded digests before composing. It never labels the image using the working tree's release pin. The image manifest retains full identity, generated pixel digest, font digests, Pillow version and composer digest. No application bytes, renderer/service lifecycle, kernel, DTB or firmware were changed.

Real image build passed both filesystem checks. Final image `/dev/shm/rockos-m1s-versioned-splash-20261108.img`,2298478592 bytes, SHA-256 `6c3a41d5bd842f52c970066d26fdc302fc71b594bf2cc56ba3e15f615ff25e73`, adjacent manifest. The initial attempt exhausted RAM staging; its temporary files were automatically removed. The previous splash's redundant raw RAM image was removed after its verified durable archive was retained; accepted rollback archive remains under `artifacts/`.

Verification: release/edge/commit previews rendered and invalid channel/moving-reference cases rejected; actual builder rejected a deliberately mismatched packaged HTML before publishing an image. The final initramfs pixel asset matched its recorded digest and expected release rendering. The actual unchanged framebuffer paint function rendered those extracted bytes into a host32-bit buffer, matching every RGB pixel. Viewed `artifacts/versioned-splash-20261108/final-image-render.png`; evidence summary `verification.json`. Runtime/kernel/DTB input pins match the accepted splash. This is host/extracted-image visual evidence, not a new real framebuffer VM run or physical HDMI boot; prior lifecycle evidence remains scoped to its original run. No hardware writes occurred.

Installer readiness: sufficient baseline to begin the companion CLI, not to ship a production appliance. Reuse the release verifier and guarded media-writing primitives where in scope; preserve explicit target confirmation, full readback, independent trust reporting and rollback. Release selection should be the default. Establish an attributable immutable upstream artifact route before enabling edge installation. Appliance-side offline import/activation/interruption recovery, source/licensing, verified boot and production qualification remain open. The requested CLI changes the proposed frontend, not these safety boundaries.

Durable `artifacts/rockos-m1s-versioned-splash-20261108.img.xz` and adjacent `.img.json` are retained. XZ integrity and decompression to SHA-256 `6c3a41d5bd842f52c970066d26fdc302fc71b594bf2cc56ba3e15f615ff25e73` passed. The new uncompressed image remains in RAM. No flash was performed or native acceptance claimed for the lettering revision.

#### Ethernet development management (P04-AUTO) — 2026-11-08

Operator deferred the installer CLI, prioritized Ethernet-assisted hardening and
placed the SD in its reader. No device writes, board reboot, native connection or
eMMC changes were performed during this implementation.

Implemented `prepare-management-payload`, `rockos-management`,
`build-sd-management`, `qualify-management-vm` and `config/management/`.
The payload uses the existing pinned Debian snapshot/keyring: APT verifies signed
InRelease metadata and package checksums; selected ARM64 ELF dependencies,
package/source records and license notices are retained. Only the existing
development Ed25519 public key is packaged. Server keys are generated in guest
RAM, with public key/fingerprint/address reported to the trusted console on each
service start. Network discovery is not host authentication.

The controller moves down `eth0` into its own network namespace before enabling
IPv4 DHCP and SSH. It ignores DHCP DNS/default-route options, privately overlays
the root account for key authentication, and executes staged binaries on its own
tmpfs mount; PID1 retains its original accounts, read-only root, noexec `/run`
and no physical network interface while management is active. The browser's
existing network/sandbox policy is unchanged. Exact forced commands are
`status`, `qualify`, `restart`, `stop`, `crash`; they enter PID1 mount/network
namespaces before the unchanged observer or kiosk-only service actions.
Concurrent actions are refused. Qualification stops the kiosk; restart is
explicit. Normal management shutdown downs Ethernet and removes the RAM host key.
Production images do not gain this payload or service.

Final candidate `/dev/shm/rockos-m1s-management-20261108.img` is 2298478592 bytes,
SHA-256 `00f74c91771f3f93ff26e97f235c5d933809908ffd9e4f3b15e93b43abc32592`.
Source is the versioned-splash image
`6c3a41d5bd842f52c970066d26fdc302fc71b594bf2cc56ba3e15f615ff25e73`.
Payload manifest SHA-256
`a56c96480e9e01f9c74fd709cb81c18e8a57638e5993e1ede7716197a59e3cac`.
The builder checked both filesystems and byte-identical root/firmware regions,
kernel, DTB and boot scripts; only initramfs and ext2 allocation metadata changed.
The title/version splash is retained, not newly accepted on physical HDMI.

Actual ARM64 QEMU SSH/lifecycle run passed:
`artifacts/management-vm-20261108-serialized/verdict.json`.
All 34 transport/lifecycle checks and all 35 unchanged observer checks passed.
SSH authenticated with a generated test client key and a host key pinned from
the independent trusted serial pipe. Wrong client keys, passwords, wrong host
keys, shell/arbitrary/injected commands, reboot, SCP/SFTP, PTY allocation and
direct/remote forwarding were denied. Remote qualification proved browser
confinement/network-socket denial, original PID1 namespaces, read-only root/write
denial, volatile storage, canary cleanup and stopped session/process/path cleanup.
Subsequent explicit restart, normal stop, restart, forced kiosk crash, restart
and final stop passed. An independent serial watchdog continuously checked root
network isolation and private executable mount separation. The source image
remained unchanged. Ephemeral VM client private keys were removed automatically.

Failures found before acceptance: the VM fixture initially retained a public-key
comment unlike the normalized packaged key; trusted serial parsing did not
recognize journal+console framing; Dropbear's per-connection re-exec lost the
loader CLI library path. The runtime now supplies its private dependency path
in the daemon environment and clears it before entering PID1 mounts. PTY/remote
forwarding denial probes also launched `status` while the client exited early,
leaving its action lock briefly held: a subsequent `qualify` correctly refused
overlap. Those denial probes now request a refused command, so they cannot race
the intentionally serialized lifecycle sequence. Failed qualification protocol
records are retained before checking the remote exit code. No observer check or
application confinement policy was relaxed to obtain PASS.

Final guarded `flash-sd --check` passed for `/dev/sdb`,15931539456 bytes, USB reader
serial000000002961, with partitions unmounted and no writes. Reader serial is
not unique card identity; actual flashing still requires exclusive access,
fresh identity checks and exact operator confirmation without exchanging media.
Preserve the accepted prototype-splash/trim3 rollback and eMMC.

Limits: this is connected development, **not whole-device offline certification**.
The VM uses its Debian kernel, virtual Ethernet and headless display overrides;
it does not prove the vendor driver's native namespace behavior, physical boot,
HDMI/touch, secure RAM erasure, power-loss recovery or production readiness.
The next board boot must verify the displayed host fingerprint through a trusted
local path before SSH, confirm the title/version splash, and establish native
management access. Installer CLI remains deferred; native hardening gates remain
open.

Durable final archive and manifest:
`artifacts/rockos-m1s-management-20261108.img.xz` and `.img.json`.
XZ integrity, streaming decompression to the final image SHA-256, filesystem
sync and byte-identical archive copy passed. The raw flash candidate and its
manifest remain in `/dev/shm`; after a workstation reboot, decompress the
durable archive there and copy its adjacent manifest before re-identifying media.
The superseded, never-natively-accepted lettering-only compressed image was
retired to make archive space; its metadata and visual evidence remain.
Accepted prototype-splash and trim3 compressed rollback images remain untouched.
Disposable diagnostic scripts and payload staging copies were removed.

Native follow-through: operator reported flash/full-readback PASS and boot,
then independently confirmed the console host fingerprint. Strict host-key
checking and the dedicated development key established native management access.
Initial status reported all three kiosk units active, management namespace
isolated and root links down. No passwords or unverified host keys were used.

With the operator explicitly ready and idle, remote `qualify` completed with
all 35 checks PASS. Requested observation was30 seconds; total observer elapsed
was48469ms including setup/cleanup, with47 samples. Actual HTML SHA-256 matched
`bdf048ebbf9286a3b18998f28e1cccef1f9f9a0284a880c1864875f903adeb8d`.
Sampled session-memory maximum was563281920 bytes; minimum sampled system
available memory was1703403520 bytes. Browser confinement/network denial,
original PID1 namespaces, root write denial, volatile storage, public canaries
and normal session/process/path cleanup passed. Kernel memory-peak and memory
pressure metrics were unavailable; native initramfs timing markers were absent.
These unavailable measurements are not claimed as measured results.

The qualification stopped the kiosk as designed. An explicit remote `restart`
succeeded in5.10s wall time, reporting preparation, seat and session active,
management namespace isolated and root links down. This is service-state
evidence, not independently observed HDMI readiness. Native forced-crash,
reboot/power-loss persistence, secure RAM erasure and whole-device offline
qualification remain open; this run used connected-development management.

Operator confirmed EntropyLab returned on-screen after that restart, then
authorized continued automated checks without per-step confirmation.
Native forced `crash` returned refusal/unavailable after16.20s, not PASS.
Subsequent status showed prepare=failed, seat=inactive, session=failed while
management isolation/root-links-down remained true. Explicit restart recovered
all three units. Post-recovery qualification passed all35 existing checks,
48 samples,48881ms total and272289792-byte sampled session-memory maximum.
The final restart succeeded in5.22s and restored all three active service states.
No additional physical screen observation is claimed for this final restart.

Crash acceptance remains failed/open. The current observer checks stopped state
and removed paths, not successful preparation-unit Result; its35-check PASS does
not waive this failure. The fixed SSH command interface exposes no journal or
unit Result metadata. Local investigation is checking the native splash drop-in,
which the management VM fixture omitted, before selecting a correction. No
deadline was increased and no board policy changed during these checks.

#### Splash shutdown ordering correction — 2026-11-08

Reproduced the native failure locally by staging the shipped splash renderer,
asset, unit and preparation drop-in in the real management SSH VM fixture.
Before correction, preparation repeatedly changed from deactivating to
`Result=timeout`, `ExecMainStatus=0`, `ActiveState=failed`; the forced-crash
sequence failed. Evidence: `artifacts/management-stop-order-before-20261108/`.
This exposes a coverage gap in the earlier headless management fixture, which
omitted the native splash integration.

Cause: preparation's synchronous `ExecStopPost=systemctl stop rockos-splash.service`
waited on a unit ordered Before preparation. Shutdown reverses that ordering,
so the stop job waited for the very preparation stop hook awaiting its completion.
Removed only the reciprocal Before/After relationship. Wants still starts the
cosmetic splash, and synchronous ExecStartPost still releases/restores it before
the seat/compositor starts. Synchronous failure cleanup remains; no timeout was
raised, no asynchronous stop introduced, and no renderer or application changed.

`build-sd-management` now installs current splash unit/drop-in policy even when
deriving from an older verified normal image, records their hashes, and retains
the original renderer/pixels. The permanent management VM runner stages actual
packaged splash files and independently rejects any non-success preparation
Result; stopped state/path removal alone no longer hides this failure in that
runner. Headless VM splash-device unavailability remains cosmetic, not physical
framebuffer/display evidence.

Corrected image `/dev/shm/rockos-m1s-management-stopfix-20261108.img`,
SHA-256 `33f72fe6655c82b8cfc25f78fb99f8acb915d895097965f14fd4fef597412644`,
passed construction/filesystem verification. Recorded immutable root/firmware
region hashes, non-initramfs boot-file hashes and management payload identity
match the deployed image. The new actual SSH VM run passed all34 lifecycle/
transport checks and35 unchanged observer checks, including forced crash and
restart, with preparation Result continuously required to remain successful:
`artifacts/management-stop-order-fixed-20261108/verdict.json`.

The board remains on the earlier image, recovered with all kiosk units active.
No live policy patch or remote update was attempted: the bounded SSH API
intentionally has no arbitrary shell/upload/update command. Applying this fix
requires the operator to power off and return the removable SD to the reader,
followed by fresh target identification, guarded flash/readback and native
verification. Native crash acceptance remains open until that corrected boot.

Corrected durable archive and manifest are
`artifacts/rockos-m1s-management-stopfix-20261108.img.xz` and `.img.json`.
XZ integrity and decompression to the corrected SHA-256 passed; the durable
copy was synced and compared byte-for-byte. Host space was insufficient to
retain both management archives, so the superseded archive with the reproduced
shutdown defect was retired; its manifest and evidence remain. Accepted normal
prototype-splash/trim3 rollback archives remain untouched. Final read-only native
status still reported all three kiosk units active, isolated management and
root links down. No card-reader identity or flash preflight is claimed while
the SD remains in the running board.

#### Trusted local management page — 2026-11-09

The operator reported flash/readback PASS for the stop-order-corrected image.
Its new boot was not authenticated: a photographed SSH host-key prompt is a
network-originated identity claim, not independent local verification. The
operator approved a persistent development-only HDMI page after End Session,
instead of a startup delay or changes to EntropyLab.

The management derivative now installs a RAM-only preparation drop-in. After
normal kiosk cleanup and splash release, a local-only controller operation
restores tty1 text mode and displays the current DHCP IPv4 address, full
SHA256 host-key fingerprint and connected-development/public-test-data warning.
It stays until the next session or boot. Before rendering, the controller
checks stopped session/seat state and removed runtime paths; it does not take
the VT from an active kiosk. Restart clears the page without interrupting an
active graphics VT. No new SSH command, shell or upload capability is exposed.

Identity comes from bounded root-owned records and the live management
service: PID, process start ticks, controller command and isolated namespaces
must match. The displayed address follows the current lease. Missing/stale/
invalid identity renders `UNAVAILABLE - DO NOT CONNECT` without a fingerprint.
Management shutdown invalidates the ready record and refreshes an already
visible page. Host keys remain per-boot/service-start RAM-only; never trust
an earlier boot's key or a network prompt alone.

The first expanded display run exposed a separate command-wait mismatch:
`crash` returned unavailable after its 15-second wait, but the immediately
following real SSH status reported preparation/seat inactive and session
failed, as expected after SIGKILL. The ordered units have 10/10/15-second
stop limits. The command now waits up to35 seconds for crash teardown and
up to40 seconds for synchronous stop; service limits are unchanged. Failed
preparation/seat cleanup is explicitly rejected, not accepted as a stopped
state. Initial failure and diagnosis remain in
`artifacts/management-console-vm-20261109/` and
`artifacts/management-console-crash-probe-20261109/`.

Final image `/dev/shm/rockos-m1s-management-console-20261109.img`,
SHA-256 `0b9c71c47bd79fd64f2b91eb580ec21859cf61ca257c10bcd72b436a3fb6c57c`,
passed construction and filesystem checks. Root filesystem and firmware
prefix remain byte-identical; kernel, DTB, boot scripts and application are
unchanged. Payload manifest SHA-256 is
`5a9852e9940bf37df024e12bb4de2c9cef64708470f166da140a0f0c9bd7bf7a`.

The actual ARM64 SSH/VT VM run passed **79 management/display checks and35
unchanged observer checks**. Stop, persistence, restart, forced crash and
restart-after-crash passed; failed preparation Result remained independently
monitored. Missing/stale identity supplied no fingerprint. Local console
operations did not steal an active VT, and all remote console requests were
denied. Evidence:
`artifacts/management-console-final-vm-20261109/verdict.json`.
Actual1024x600 framebuffer captures matched across stopped/persistent/final
states; the final image was visually inspected in `stopped-final.png`.
Cage remains headless in this fixture: these are real Linux VT/framebuffer
checks, not native HDMI/touch or application-rendering acceptance.

The corrected local-page image is not yet flashed. Native page legibility,
trusted fingerprint matching and corrected native crash/restart acceptance
require the operator to power off and return the removable SD for fresh
target identification and guarded flash/readback. No eMMC write, live policy
patch, arbitrary SSH API or unverified SSH login was performed.

Durable archive and manifest:
`artifacts/rockos-m1s-management-console-20261109.img.xz` and `.img.json`.
XZ integrity and decompression to the final image SHA-256 passed; the copied
archive/manifest were synced and compared byte-for-byte. Available disk space
could not hold both development management archives. Only after verification
of the replacement archive, the superseded stopfix archive was retired; its
manifest and evidence remain. Accepted normal prototype-splash/trim3 rollback
archives and eMMC remain untouched.

#### Native local trust and crash recovery — 2026-11-09

Fresh reader identification and the guarded image/target preflight passed.
Privileged writing required operator-local sudo authentication; no automatic
write was performed. The operator then supplied physical HDMI photo
`paste-20261109-040740-8d0af77e.jpg`, showing the stopped management page,
readable current address, full fingerprint and development warning. Flash
readback output was not supplied: this proves the new local page booted, not
independent byte-for-byte identity of the installed image.

The complete photographed local fingerprint matched the SHA256 fingerprint
computed from the scanned Ed25519 public key before authentication. A dedicated
RAM known-hosts file pinned that key; SSH used strict checking, the dedicated
client identity and no fallback host database. Initial native status reported
all kiosk units inactive, management isolated and root links down.

Authenticated restart, unchanged30-second qualification, restart, forced crash
and restart-after-crash all succeeded. Qualification passed35 checks over
33.807s/47 samples: sampled session maximum283254784 bytes, CPU19239246
microseconds and minimum system available memory1653010432 bytes. Kernel
memory peak and initrd timing markers were unavailable, not inferred.
Public canary lifecycle, removed paths/processes, read-only root and application
network confinement all passed.

Crash returned successfully with preparation/seat inactive and session failed,
the expected SIGKILL result; independent subsequent status agreed. Restart
restored all three services active, and final authenticated status confirmed
that state with management isolated and root links down. The kiosk was left
running. Logs and verdict: `artifacts/management-console-native-20261109/`.
The operator subsequently explicitly confirmed that the guarded flashing command
reported `PASS` and EntropyLab was visible after restart. This closes flash/
readback acceptance (operator-reported) and final native HDMI return. No repeat
flash or qualification was needed. These results do not certify physical power
loss, secure RAM erasure, whole-device offline operation or production readiness.

#### Instrumented forced-crash persistence candidate — 2026-11-09

P41-CRASH addresses a gap in the accepted native sequence: the short `crash`
command proved service teardown and recovery, but did not track public canaries
or observed browser processes across that forced crash. The shared observer now
supports `--termination crash` (default remains `stop`), exposed only as the
exact bounded development command `qualify-crash`, without arbitrary arguments.

Before SIGKILL of the observed session main, it freshly verifies live browser/
PID-start identities and round-trips fixed public canaries in both the session
runtime and preparation-owned payload. It then passively waits for dependency
teardown, verifies the same service invocation's signal/9 result, tracked
process disappearance and path/canary removal. Normal and crash modes both
require successful inactive preparation/seat units, not merely absent paths.
A failed-only rescue stop is disclosed after recording failure and cannot
change that failure to PASS. EntropyLab bytes and native service stop limits
are unchanged.

Final real ARM64 management VM run:
`artifacts/management-crash-final-vm-20261109/verdict.json`.
All95 management/display checks passed, with38 normal observer checks and43
forced-crash observer checks passing. Stop/restart, short crash, instrumented
crash, host/client authentication denials, argument/injection denials and actual
local VT/framebuffer coverage passed; final framebuffer was visually inspected.

The final negative fixture replaced only the VM preparation cleanup hook with
a successful no-op. Real SSH `qualify-crash` returned exit1 and FAIL, with
`payload_canary_removed`, `session_paths_gone` and `crash_dependency_cleanup`
failing. All other40 observer checks passed, including dependency service
results: successful units alone could not hide retained state. The trusted
serial fixture independently read the retained public canary, restored packaged
cleanup, verified paths absent and continued its independent root/network
monitor. The expected observer failure is recorded separately; it is not
reported as an observer PASS.

The first expanded run completed the functional and rejection checks but lost
its final monitor heartbeat. The shared fixture used a one-shot service with
a900-second startup deadline; deadline expiry is the inferred cause, not a
captured service Result. The management-only fixture now uses Type=exec with
a1800-second runtime bound, leaving disconnected/native units unchanged.
The full rerun passed in1033.97 seconds. Initial evidence remains in
`artifacts/management-crash-vm-20261109/`.

Candidate `/dev/shm/rockos-m1s-management-crash-20261109.img`,
SHA-256 `884e441da15d0e9227622980e69008529b680ccf40380c61a9f3f238f74e2018`,
is2298478592 bytes. Construction/filesystem checks passed, immutable root and
firmware prefix are byte-identical, and kernel/DTB/boot scripts are unchanged.
Payload manifest SHA-256:
`e0917e23cd80818ceb48df2a5aab074083e916ffd2882d98248ec78682703b15`.
The image manifest is preserved at
`artifacts/rockos-m1s-management-crash-20261109.img.json`.

The new full candidate is RAM-staged, not durably archived. Host root had about
219MiB free, less than the accepted management archive's246MiB; the accepted
management and normal rollback archives were retained rather than retired.
Only the redundant raw RAM copy of the accepted management image was removed
for build space. Do not reboot the workstation before flashing or preserving
the new candidate.

The running accepted board was untouched. Native instrumented-crash acceptance
requires a coordinated SD replacement, guarded flash/readback and a fresh local
HDMI fingerprint match before SSH. The VM evidence does not close native
instrumented-crash, reboot/power-loss persistence, secure-erasure or production
offline gates. No eMMC write or arbitrary remote update API was introduced.

#### Native instrumented crash qualification — 2026-11-09

Operator reported guarded flash/readback `PASS` for the instrumented-crash
candidate above. Physical HDMI photo `paste-20261109-131636-65104706.jpg`
provided this boot's complete public fingerprint. It matched the scanned
Ed25519 public key before strict known-host pinning and authenticated SSH.
Initial native status showed all kiosk services inactive after End Session.

Restart followed by native `qualify-crash` passed all43 checks. The observer
verified live browser/process identities and both public canary roundtrips,
sent SIGKILL to the session main, confirmed the signal result, and passively
verified successful dependency cleanup, absent tracked processes/runtime paths
and removal of both runtime and preparation-owned payload canaries. No rescue
stop was needed. Subsequent status independently showed preparation/seat
inactive and session failed, the expected intentional SIGKILL outcome.

Crash qualification observed48 samples over34954ms, sampled session maximum
284741632 bytes, CPU19616775 microseconds and minimum available system memory
1653456896 bytes. After explicit restart, normal native qualification passed
all38 checks over33834ms/47 samples; sampled maximum282091520 bytes,
CPU19422128 microseconds and minimum available memory1654505472 bytes.
Kernel memory peak, memory-pressure metrics and initrd timing markers remained
unavailable; these are not cold-boot/UI latency measurements.

Final restart and authenticated status reported all three kiosk services active,
isolated management and root links down. EntropyLab's measured HTML hash remained
the existing pin. The kiosk was left running, and the operator subsequently
confirmed EntropyLab visible on HDMI. Bounded native instrumented-crash and
restart acceptance is complete; no repeat run was needed. Logs/verdict:
`artifacts/management-crash-native-20261109/`.
Physical power loss, reboot persistence, secure RAM erasure and production
offline certification remain open. eMMC and application bytes were not changed.

#### Accepted archive and controlled power-loss pretrial — 2026-11-09

The natively accepted instrumented-crash image is now durably preserved as
`artifacts/rockos-m1s-management-crash-20261109.img.xz`, with its existing
`.img.json` manifest. XZ integrity passed; decompression produced SHA-256
`884e441da15d0e9227622980e69008529b680ccf40380c61a9f3f238f74e2018`.
The durable archive/manifest were synced and compared byte-for-byte with their
RAM originals. Disk space could not retain both management archives. Only
after replacement verification, the superseded console-management archive was
retired; its manifest/evidence and accepted normal rollback images remain.
The latest accepted image no longer depends on host RAM for preservation.

P45-POWER-01 is a bounded power-loss recovery and image-integrity trial, not
complete P45 acceptance. A fresh strictly authenticated pretrial status showed
all three kiosk services active, isolated management and root links down.
Baseline/limits: `artifacts/power-loss-integrity-20261109/pretrial.json`.

Coordinated sequence:

1. With only public test data and the kiosk running, the operator removes
   ODROID power without End Session. Wait until fully unpowered before moving
   its SD to the workstation reader; leave the ODROID off.
2. Freshly identify the removable target and run the existing guarded
   `flash-sd --check` against the accepted image/hash. Do not use `--write`,
   mount filesystems or run repairs. Keep the identified card connected.
3. Privileged `/usr/bin/cmp --bytes 2298478592 -- IMAGE TARGET` compares the
   complete flashed image extent read-only. A mismatch stops the trial for
   diagnosis; do not reflash over the evidence.
4. Only after comparison PASS, return the card to the powered-off board,
   boot, observe HDMI recovery and verify the new full local fingerprint
   before SSH. Record this as one physical cycle, not a reliability campaign.

The installed comparison command was exercised with regular public test files:
matching prefix accepted, differing byte and truncated target rejected, inputs
unchanged. That is command-semantic evidence, not an actual post-cut SD result.
No power cut or post-cut comparison has occurred yet. The comparison excludes
the unused card tail and eMMC. Earlier public canaries were removed before
this trial; it does not test a live canary at the instant of power loss or
prove secure RAM erasure, complete reboot persistence or offline production
security. No new image or reflash is needed for this bounded trial.

#### P45-POWER-01 image integrity and recovered boot — 2026-11-09

Following the coordinated power-cut/card-reader handoff, fresh removable-target
identification and guarded source-image/metadata checks passed. Raw-device read
permission required operator-local sudo; the operator explicitly reported
`PASS` from the read-only comparison of the complete2298478592-byte flashed
image extent with the accepted image. This is operator-reported comparison
evidence, not an agent-captured device read. No reflash, mount or repair occurred.

The operator returned the card to the board and supplied physical HDMI photo
`paste-20261109-230713-89160778.jpg` of the recovered local management page.
Its entire new fingerprint matched the scanned public key before dedicated
strict host-key pinning and SSH authentication. Initial native status showed
the kiosk stopped after End Session, isolated management and root links down.

Explicit restart and normal post-boot qualification passed38/38 checks over
33975ms/47 samples. Sampled session maximum was284033024 bytes, CPU19423804
microseconds and minimum available system memory1653293056 bytes. Read-only
root, application confinement, both public canary lifecycles, process/path
cleanup and successful dependency results passed. Kernel memory peak,
memory-pressure metrics and initrd timing markers remained unavailable.
No further forced crash was injected.

Final restart/status reported all three kiosk services active; the kiosk was
left running. Final visible EntropyLab return still awaits operator confirmation.
Evidence: `artifacts/power-loss-integrity-20261109/recovery/`.
This is one coordinated physical cycle with image-integrity and automated
recovery evidence, not a reliability campaign. Unused card tail, eMMC and a
live canary at the instant of power loss were not tested; full reboot
persistence, secure RAM erasure and production offline gates remain open.

2026-11-10 operator confirmation: EntropyLab is visibly restored after the final
recovery check. P45-POWER-01 is accepted within the single-cycle image-integrity
and recovery scope above. No repeat crash test, card swap or reflash is needed
for that acceptance; broader persistence and production limitations remain.

#### P25-AUDIT-01 accepted-build provenance inventory — 2026-11-10

Host-only investigation of accepted image
`884e441da15d0e9227622980e69008529b680ccf40380c61a9f3f238f74e2018`;
no board, application, SD or eMMC changes.
Evidence: `artifacts/provenance-audit-20261110/`.

- The pinned runtime tar matched SHA-256
  `11a0405ccc8c1e555cb6fb7a1eab77ced0f1d63a4c39041769e636b29315e6a2`.
  Its 297 package records map to194 direct source-package versions.
  All297 package copyright notices were present, with23 common-license files;
  no `.dsc` source packages were present in the runtime tar.
- The pinned management manifest's29 files verified, including notices for
  its10 package records. Its BusyBox binary matches the initramfs input.
- Including management, `Built-Using` and `Static-Built-Using` requirements
  yields262 distinct source-package/version pairs. A real isolated APT
  acquisition against snapshot `20261029T000000Z` resolved262/262, with no
  missing versions. Decoded Sources SHA-256 values matched signed InRelease
  metadata using the pinned Debian archive keyring. Historical expiry checking
  was disabled; archive authentication is not independent signer authentication.
- `source-resolution.json` retains exact source records, paths and checksums:
  838 unique source files, totaling1,872,141,036 download bytes.
  This is metadata resolution, not downloaded source, successful rebuilding,
  complete corresponding-source fulfillment or redistribution clearance.
- Kernel bundle, BusyBox and captured firmware-prefix input hashes verified.
  The decompressed kernel matched the accepted Image hash; the bundle contains
  1575 module files. Recorded attribution names Hardkernel72b282f, the retained
  source compatibility patch, GCC15.3 and trim1/2/3 configuration fragments.
  That attribution is not a fresh reproducibility result.
- The copied firmware region's hash verified at offset32768, length3112960.
  Firmware remains captured vendor input, not source-reproduced or
  redistribution-qualified. Captured DTB attribution and complete
  kernel/firmware source and license closure remain separate release gates.

Storage blocked durable full-index retention: the host filesystem reported
9,539,584 available bytes before publishing the source-resolution report.
Compressed authenticated indexes and their InRelease files are RAM-only at
`/dev/shm/rockos-source-indexes-20261110`; the audit JSON records that boundary.
The host-side `authenticated-source-indexes/` directory contains only a
keyring from the interrupted retention attempt, not the complete indexes.
No accepted or rollback archive was deleted to make room.

Next prerequisite: additional durable artifact capacity, sufficient for the
1.87GB source download plus indexes, extraction and build headroom. Then
preserve authenticated indexes, retrieve and verify the exact source files,
and complete component-specific corresponding-source/license review,
including kernel, captured firmware/DTB and the separately pinned application.
Notices alone do not close the release gate. No new hardware cycle is required
for this host-side work.

#### Verified redundant-image cleanup — 2026-11-10

Operator requested cleanup before expanding the VM. Removed only two redundant
raw images after successful complete comparisons:

- `/home/agent/ubuntu-22.04-gnome-desktop-odroidm1s-20260417-bsp.img`:
  `xz -dc` of its retained `.img.xz` archive matched the full raw file using
  `cmp`, with pipeline failure propagation enabled.
- `/home/agent/Armbian_community_26.11.0-trunk.108_Odroidm1s_trixie_current_6.18.57_minimal.img`:
  `cmp` verified equality with the retained same-named file under
  `/home/agent/odroid-m1s-armbian.svkDmaGd/`.

No accessible open handles were reported by `fuser` for either removed path.
The PHY-modified Armbian image, accepted RockOS image, rollback archives,
eMMC backup, pinned inputs and board were untouched.
Filesystem free space rose from6.4MiB to approximately6.2GiB.
After source-index preservation, available space measured6,574,559,232 bytes.

Both authenticated Sources indexes and InRelease files were copied from RAM
to `artifacts/provenance-audit-20261110/authenticated-source-indexes/`,
synced and byte-compared. Decoded Sources, InRelease and retained keyring
hashes matched the audit report. `source-resolution.json` now records durable
host retention, superseding the RAM-only status above. The immediate
source-download storage blocker is cleared without resizing the VM.
Source extraction and rebuild capacity are not yet established.

#### Exact Debian source retention — 2026-11-10

Executed `artifacts/provenance-audit-20261110/acquire-sources.py` against
the retained authenticated Sources indexes. The acquisition checks index,
InRelease and keyring hashes, matches each requested file's path/size/SHA-256
to its source record, and downloads only pinned snapshot URLs. Four bounded
workers stream files, reject excess size or digest mismatch, sync verified
files and publish them under content-hash directories. Existing retained
files are verified before reuse; no source extraction or code execution.

Result: all838 unique files for262 exact source-package versions retained,
totaling1,872,141,036 bytes. Every file passed expected size and SHA-256.
`source-acquisition.json` records per-file identities, paths and outcomes;
source archives reside under the audit directory's `sources/`.

A separate source-descriptor coverage check passed for all262 versions:
the `.dsc` hash, Source and Version match the authenticated record, and every
Checksums-Sha256 reference maps to a verified retained file of the expected
size. Evidence: `source-coverage.json`. Available filesystem space then
measured4,696,133,632 bytes.

This supersedes the source-not-downloaded limitation above. It closes exact
Debian source acquisition, including recorded static dependencies, not
source-to-binary reproduction, complete corresponding-source compliance,
independent DSC signer authentication or redistribution clearance.
Component-specific review remains for kernel source/build inputs, captured
firmware/DTB and the separately pinned application. No production approval,
board changes, extraction/build run or new physical test is implied.

#### Non-Debian component attribution and signer revocation — 2026-11-10

Host-only component audit retained `kernel-source-audit.json`,
`firmware-source-audit.json` and `application-source-audit.json` under
`artifacts/provenance-audit-20261110/`. No image, board, application or
trust-policy changes.

Kernel: the Hardkernel source archive matches recorded
`0527757f831e1c8b25946b5e1385f08d89166ba609572fafda83e7765704dc1d`.
Archive/tree license texts match. All24 recursively resolved board-DTS
dependencies match the archive; the board file is GPL-2.0+ OR MIT, but included
headers have mixed licenses, so the complete source is not labelled blanket
MIT. Captured, historically rebuilt and trim3-bundled DTBs all match
`869094bdb00ffb13278d2788a9c0e4c2d8493be575eaf10c9c48e393a64451e4`.
Compatibility-patch application in memory reproduces retained `capture.c`;
all50 effective trim-fragment requests are consistent with resolved config.
Bundle/Image/config identities and1575 modules match recorded build evidence.
No clean kernel/module rebuild was performed; full toolchain closure and
independent reproducibility remain open. Original vendor Image attribution is
distinct from the retained trim3 source/build chain.

Firmware: fresh prefix/region hashes and embedded banners match prior evidence.
The banner revision resolves to [Hardkernel U-Boot
`1e8c8a69135d6ab08976e7bb77bf1dff6c174f2b`](https://github.com/hardkernel/u-boot/commit/1e8c8a69135d6ab08976e7bb77bf1dff6c174f2b),
whose GitHub metadata reports an unsigned commit. Its pinned rkbin submodule is
`edbc96a14ce239144af4cff2d8f483e1a12c3f8d`.
[U-Boot license policy](https://github.com/hardkernel/u-boot/blob/1e8c8a69135d6ab08976e7bb77bf1dff6c174f2b/Licenses/README)
specifies GPLv2 with per-file exceptions;
[that rkbin revision's license](https://github.com/hardkernel/rk3568_rkbin/blob/edbc96a14ce239144af4cff2d8f483e1a12c3f8d/LICENSE)
explicitly grants use/copy/distribution subject to its terms. License text is
now retained, but exact captured DDR/ATF/OP-TEE-to-input mapping and applicable
component-specific source/notice obligations remain unverified. A banner and
repository grant do not clear the entire captured firmware image.

Application: retained HTML still matches its pin, retained manifest and current
upstream asset digest. Tag metadata targets the pinned source commit.
Three retained Sigstore bundles contain matching artifact/commit/CI-run fields;
payload decoding is not cryptographic attestation verification. Pinned custom
source license and observed embedded MIT/BSD component notices are retained;
complete transitive JavaScript/WASM license accounting remains open.

**New release trust blocker:** [upstream's signing-key advisory](https://github.com/OogaBoogaX/entropylab/blob/rock/SECURITY.md#release-signing-keys)
announces MrHodlX primary key
`64434EE48A96C38E78B7875F4E7E416EE17D237C` revoked2026-10-30 after signer-computer
compromise, explicitly distrusting its v1.0.0 signature. Exact compromise time
is unstated; the certificate date2026-09-29 reflects generation with the key,
not demonstrated compromise timing. This is not evidence of HTML tampering.
Fresh isolated verification with public revocation yields three good signatures
plus `REVKEYSIG`/`KEYREVOKED`, even though GnuPG exits0. A separate smoke of the
actual fetcher's `verify_signatures` function correctly rejected that set.
Evidence: `application-verifier-revocation-smoke.json` and retained GPG outputs.
Do not silently weaken the four-signer contract or treat stale keys/digest-only
checks as a workaround. Independent acceptable-key authentication and an
explicit revocation-aware trust-policy decision precede production acceptance.
The development appliance remains public-test-only.

#### Cryptographic application attestation verification — 2026-11-10

The installed GitHub CLI2.45.0 lacks attestation support. Staged official
CLI2.103.3 only under the ignored audit directory; no host installation changed.
The Linux AMD64 archive matched its published checksum and release API digest:
`4c806978ffce1cec70853302a56d70ac6da4f19bae7adca4e1a8ab00633dd91d`.
This verifier acquisition relies on official GitHub HTTPS metadata, not
independent signer authentication or a reproduced verifier binary.

Executed `gh attestation verify` against the retained unchanged HTML and each
retained bundle, with isolated HOME/config/cache and no account token supplied.
The pinned-source run enforced:

- Repository `OogaBoogaX/entropylab`;
- Exact certificate identity
  `https://github.com/OogaBoogaX/entropylab/.github/workflows/ci-cd.yml@refs/heads/rock`;
- OIDC issuer `https://token.actions.githubusercontent.com`;
- Source digest `c1037ba3a20d0c6db1b3265a7385b2944ce827e6` and ref `refs/heads/rock`;
- SLSA provenance/v1 predicate and rejection of self-hosted runners.

Bundle2 passed cryptographic verification for the pinned HTML digest.
Verified certificate fields also match source/signer commit and numeric
repository/owner identities1346225302/321613496 from retained upstream
metadata. The output reports a verified Rekor transparency-log timestamp
2026-10-10T15:49:15Z and CI invocation38064442511/attempts/1.
CLI default GitHub/Sigstore trust roots were used;12 cached TUF/trusted-root
files are retained with hashes.

Four negative runs rejected: altered HTML bytes, wrong certificate identity,
wrong source digest and wrong OIDC issuer. Temporary altered HTML was removed;
the original application was never modified or executed.
Bundles0/1 also cryptographically verify under their own source digests,
`289975672a7355a9376313a1a593252e67e1dcef` and
`f6ead89f28630cd4c82bc10505b4e1e9237a6881`; they are not admitted as evidence
for the separately pinned source commit despite sharing the artifact digest.

Evidence: `artifacts/provenance-audit-20261110/attestation-verification/`,
including exact command/policy, verifier release metadata, bundles, full
verification results, negative-run outputs and `trust-root-files.json`.
This supersedes the decoded-only attestation limitation above. It verifies
the signed workflow provenance claim, not an independent application rebuild,
trustworthiness of workflow-controlled predicate claims, present ownership of
repository names, code safety or release-signing-key identity. PGP revocation,
independent acceptable-key authentication and explicit release trust policy
remain separate blockers. No board or production-policy changes.

#### Firmware payload mapping and full application reproduction — 2026-11-10

Host-only follow-through retained in `artifacts/provenance-audit-20261110/`:

- `firmware-component-map.json`: the pinned M1S configuration selects
  `RK3568-ODROIDM1S.ini` and `RK3568TRUST.ini`. Captured DDR exactly matches
  `rk3566_ddr_1056MHz_v1.18.bin`; all six ATF payloads match the nonempty
  `PT_LOAD` segments of `rk3568_bl31_v1.44.elf`, including load addresses;
  OP-TEE matches the complete `rk3568_bl32_v2.11.bin`. This accounts for
  769,999 bytes against pinned rkbin inputs. All nine FIT payload hashes,
  RKNS header and both IDB image hashes validate. The only remaining
  nonzero unassigned region is a CRC-valid 128KiB mutable U-Boot environment;
  its values were not emitted. Remaining regions are zero fill.
- SPL, U-Boot and the FIT DTB still lack source-build correspondence.
  `firmware-compiler-string-evidence.json` identifies the captured U-Boot's
  GCC11.3.1 dated20220604/revision
  `591c0f4b92548e3ae2e8173f4f93984b1c7f62bb` and
  Linaro Binutils2022.06/ld2.37.20220122. Compiler strings do not establish
  the exact toolchain archive, historical configuration, local patches or
  packing invocation. The pinned binary matches do not establish the
  DDR/ATF/OP-TEE source builds or component-specific redistribution clearance.
- `application-dependency-audit.json`: pinned complete source archive and
  73 verified dependency archives: ten platform-applicable npm inputs plus
  63 Cargo-lock crates. Full Git history supplies the upstream build-footer
  identity; an archive alone is insufficient for this upstream recipe.
- `application-html-rebuild.json` first reproduced the pinned HTML using
  committed WASM. Then the original upstream WASM build script rebuilt all
  three modules offline with Rust1.95.0 and authenticated Ubuntu-snapshot
  clang18.1.3. Every WASM binary and generated JS module matched its committed
  counterpart. A subsequent HTML build from those rebuilt modules matched
  the complete 6,910,148-byte release:
  `bdf048ebbf9286a3b18998f28e1cccef1f9f9a0284a880c1864875f903adeb8d`.
  Evidence: `application-full-source-rebuild.json` and
  `wasm-toolchain-preflight.json`. This is an independent source-to-artifact
  reproduction, not a compiler bootstrap, canonical OCI filesystem
  reproduction, browser qualification, code-safety assessment or signer
  trust decision. Upstream application bytes were not patched.
- `application-notice-coverage.json` and `application-notice-integrity.json`:
  six shipped npm packages, four development/build npm packages and all
  63 Rust crates accounted for in external notice evidence; 907 retained
  file entries passed size/hash checks. The author-specific `hex_lit 0.1.1`
  notice remains unavailable; the LifeHash reference does not prove the
  original adaptation base; root-license/package-metadata disagreement and
  production notice packaging remain unresolved. No missing year or
  copyright grant was invented; this is not legal clearance.

The source rebuild supersedes the earlier unverified-reproduction limitation,
and exact payload mapping supersedes the earlier unmapped DDR/ATF/OP-TEE
limitation. Neither changes the PGP revocation blocker or production status.
The running board, accepted image, SD, eMMC and application are unchanged.

#### Clean trim3 kernel rebuild and historical metadata — 2026-11-10

Extracted the pinned Hardkernel source into a new workspace, applied the
existing compatibility patch, merged the captured configuration plus all
three trim fragments, and built `Image modules` with the retained GCC15.3.0
toolchain. The resolved configuration matches SHA-256
`3e8a539b845b046c2eedaa6804f7b124ce1ff4f4db1730d379d03e78d1a77237`.
An initial host-tool failure exposed Buildroot pkg-config applying its target
sysroot to host YAML paths; explicitly setting `PKG_CONFIG_SYSROOT_DIR=/`
fixes host dependency resolution without changing target configuration or
installing packages. The failed build log is retained.

The fresh build produced all1,575 modules byte-identical to their historical
build-tree counterparts. Its20,193,288-byte Image initially differed:
`fea6b0d32979d9f0b76aa7891abb21f49689ee027d28e17d02468f6173321bbd`.
Comparison found6,248 matching objects and only four differing target objects
before the combined link object: two Mali metadata consumers, MPP service
version metadata and default initramfs data. Additional differing host-tool
objects are not part of the target Image.

The historical incremental build retained several independent metadata clocks:

- Kernel identity: version3, `Sun Nov 8 05:06:38 UTC 2026`, user `agent`,
  host `agent-vm`.
- Mali generated build information: `Sat Nov  7 02:46:59 PM UTC 2026`.
  Passed the exact observed historical `VERSION_STRINGS` through the existing
  Kbuild variable and regenerated its C source.
- Mali C `__DATE__`/`__TIME__`:2026-11-08 04:53:54 UTC, pinned through
  `SOURCE_DATE_EPOCH` while recompiling its source.
- Default embedded initramfs: epoch1794062281. Reran the original
  `usr/gen_initramfs.sh` with that `KBUILD_BUILD_TIMESTAMP`; complete generated
  CPIO bytes match. No historical CPIO or object was copied into the build.
- MPP: the historical missing-VCS fallback. `GIT_CEILING_DIRECTORIES` isolates
  the extracted source/output from the enclosing RockOS repository; otherwise
  its vendor Makefile sees a successful empty path-specific Git log instead
  of the missing-VCS string.

After those explicit metadata pins, source recompilation and relinking produced
the exact accepted Image:
`eb2e5afe9ddc20df67ac68506af6b342c799f3508eb1020721e986c7aca8f902`.
All1,575 modules remained unchanged and matching. This is fresh-source
reproduction with recorded historical metadata, not a claim that the original
recipe is reproducible without those inputs. No historical compiled objects
were reused; no image installation, boot or compiler bootstrap was performed.

Evidence under `artifacts/provenance-audit-20261110/`:
`kernel-clean-rebuild.json`, `kernel-historical-output-hashes.json`,
`kernel-object-comparison.json`, vendor/initramfs metadata comparisons,
`kernel-metadata-controlled-rebuild.json`, build logs and the two
`rebuild-kernel*.py` reproduction commands. This closes the trim3
source-to-kernel/module reproduction gap, not reconstruction of the original
vendor kernel, captured DTB/firmware source correspondence or release approval.

Workspace was funded by losslessly compressing three historical raw images.
Each archive passed complete decompression, expected size/SHA-256 and
byte-for-byte comparison, then was synced before its redundant raw copy was
removed. All three versions remain as `.img.xz`; net logical space reclaimed
6,015,385,104 bytes. `historical-image-retention.json` records exact identities.
The accepted crash archive, eMMC backup and all other rollback versions were
untouched.

#### Kernel DTB and clean-checkout image reproduction — 2026-11-10

The original unmodified `rk3566-odroid-m1s.dts` from pinned Hardkernel commit
`72b282f7564db3b9436944b307b340fc2333a88e` compiled to the exact accepted
163,677-byte kernel DTB:
`869094bdb00ffb13278d2788a9c0e4c2d8493be575eaf10c9c48e393a64451e4`.
The actual compiler command and all24 source dependencies/hashes are retained
in `kernel-dtb-compiler-command.txt` and `kernel-dtb-source-inputs.json`;
result/log: `kernel-dtb-rebuild.json`, `kernel-dtb-build.log`.
This closes captured **kernel** DTB source correspondence. The separate
14,500-byte U-Boot FIT DTB was still open at this stage; its subsequent
reproduction is recorded below. No blanket redistribution approval is implied.

Created an independent clean checkout at
`46f46c43ed5f6b7ef1ed899d4708bbe053b7d444`, with a fresh output directory.
The unchanged `build-sd-management` consumed the retained pinned versioned
splash image and exact management payload. The initial successful result
already matched all five boot files, generated initramfs, immutable rootfs
and prefix, but the whole-image hash differed:
`dcbfc35d55eef019c128f283c1c21d55d657badd4868b5d0cd4e1fc709a3c41c`.
Only15 bytes differed in the128MiB ext2 boot filesystem: its write timestamp
and the initramfs inode's access/change/modification/creation timestamps.

Repeated the unchanged builder with `E2FSPROGS_FAKE_TIME=1794201385`, the
observed historical timestamp. The complete2,298,478,592-byte image matched
the accepted SHA-256
`884e441da15d0e9227622980e69008529b680ccf40380c61a9f3f238f74e2018`.
A subsequent complete decompressed-archive byte comparison also passed.
Source/derived filesystem checks, source identities and immutable-region
checks passed through the actual builder. No accepted file was rewritten.

Initial disk-backed construction timed out without publishing an image;
a concurrent DTB compiler probe was observed waiting in `rq_qos_wait`.
Retained those failures rather than claiming success. Verified the durable
accepted archive against its redundant RAM raw/compressed copies before
removing only those duplicates, then used bounded fresh RAM staging.
The DTB retry completed in2.05s, and image builds in13.04s and11.32s.
This recovery changed host workspace storage, not source/configuration or
appliance policy.

Evidence under `artifacts/provenance-audit-20261110/`:
`image-rebuild-verification.json`, exact input/environment records, initial
and final image manifests, timestamp comparison and build logs;
`verified-ram-image-reclamation.json` records preserved archive identity.
This proves the final accepted management-image derivation from retained
pinned inputs, not a fresh Debian bootstrap or rebuilding distro binaries
from source. It does not resolve revoked-signing-key trust, firmware
source/licensing gaps, production policy or untested hardware scenarios.
No board access, reflash, application change or new native acceptance claim.

#### Historical bootloader FIT DTB reproduction — 2026-11-11

Pinned Hardkernel U-Boot `1e8c8a69135d6ab08976e7bb77bf1dff6c174f2b`
was acquired as an official source archive; all 13,784 Git blobs, including
symlink target bytes, matched the retained complete Git tree.
The archive SHA-256 is
`d296d6b9efa542ff58a5c8c94cb0ef5327e8763dc30136bbb40dbe598d675faf`.
The original `odroid_rk3566_defconfig`, vendor DTC and `fdtgrep` rules produced
the captured **bootloader** FIT DTB exactly: 14,500 bytes, SHA-256
`11938f6df3597f928f4aeb9fd0e78590bb20068732d3d4162ef93bab2e330e15`.
The result was compared byte-for-byte, not merely by decompiled text.

The top-level `dtbs` target also builds U-Boot and failed on old `cmd/bcb.c`
with GCC15. No source patch or warning suppression was used. Invoking the
original device-tree and filtering rules directly, including the top-level
Makefile's source `VPATH`, succeeded. This uses the retained Buildroot compiler
for preprocessing and native tools built from the pinned vendor source;
it does not reproduce SPL/U-Boot executable code with a substitute compiler.

Captured SPL/U-Boot identify GCC11.3.1 20220604, revision
`591c0f4b92548e3ae2e8173f4f93984b1c7f62bb`, and
`GNU ld (Linaro_Binutils-2022.06) 2.37.20220122`.
The checked vendor/wiki routes returned403, Linaro archive URLs redirected
to HTML, a checked mirror returned404, and an archive-index request timed out.
These checks do not establish universal unavailability. Exact compiler inputs,
authenticated checksums and historical build/configuration metadata remain
missing; SPL/U-Boot reproduction is **not** claimed. The vendor request also
asks for corresponding-source/licensing terms for the pinned DDR/ATF/OP-TEE
binaries. It is retained **unsent**, not represented as vendor engagement.

Evidence: `artifacts/provenance-followthrough-20261111/bootloader/`,
including `source-tree-integrity.json`, build/input logs,
`dtb-comparison.json`, `summary.json`, retrieval probes and
`VENDOR-REQUEST-DRAFT.txt`. No firmware execution, board contact, flash,
eMMC change or accepted-image modification.

#### Live-canary power-loss preparation — 2026-11-11

P45-POWER-02 is **preparation, not physical acceptance**. P45-POWER-01's
accepted single interruption/recovery cycle remains unchanged and is not
being repeated as if it observed live canaries. On that older image, canary
CHECK lines appear after cleanup; BEGIN and the HTML hash are not live-canary
proof. Its serialized API cannot supply the required positive handshake.

A distinct development candidate adds fixed `qualify-power` and public boot/
residue status, without changing the application, rootfs, kernel, DTB or
firmware. Candidate SHA-256:
`6484640d58e64d52e5774ab8da35afb963739fa5294f52e97176d8a0f8daba4d`,
2,298,478,592 bytes. Payload manifest:
`bfe4914036fd6c2e438431a5947914688bb02615c09b782b6ca4f90721d091e5`.
Builder immutable-region and filesystem checks passed. Evidence lives in
`artifacts/provenance-followthrough-20261111/power/`.

The initial candidate failed the real VM's first `status` action: the
controller's bounded reader returns bytes, while its UUID regex requires
text. Explicit ASCII decoding fixes the contract; the failed manifest and
`vm-final/verdict.json` are retained, not presented as acceptance.
An additional closed-output fault injection reproduced revocation output
bypassing cleanup. Output loss now latches failure/interruption without
bypassing cleanup, and SIGHUP uses the bounded interruption path.
The host parser/control-flow smoke passed12 checks, including wrong boot,
out-of-order/nondecreasing deadline, malformed/truncated protocol,
LIVE-after-revocation, fabricated PASS and stale-gate rejection. This
throwaway fake-SSH exercise is not real transport or physical evidence.
Final-image VM and durable-archive outcomes are recorded separately below.

**Protocol and limits.** The observer uses only the fixed public bytes
`RockOS qualification PUBLIC CANARY v1\n` at
`rockos-qualification-public-canary-v1` in `/run`, `/tmp`, `/var/tmp`, `/home`,
`/dev/shm`, `/run/rockos-chromium` and `/run/rockos-chromium-payload`.
Each LIVE record follows passing accumulated policy checks, a live tracked
Chromium process, active/running session, observed confinement report and
fresh reads of all seven canaries. Fields are boot UUID, consecutive sequence
and remaining milliseconds. The fixed300-second hold cannot renew itself;
REVOKED precedes normal cleanup, and completion always fails the
`power_cut_not_observed` check. No power switch or arbitrary command was added.

The host recorder pins SSH, fsyncs bounded public JSONL before presenting its
gate, and requires three ordered frames for the expected boot, at most
three seconds of conservative sample age and at least120 seconds remaining.
The age bound uses invocation time and remote remaining time, not receipt
time alone; slow startup may conservatively prevent the gate. Do not loosen
it during a trial. SSH loss, a recorder exit or a new host key is never proof
of physical power interruption. There is no electrical-edge recorder:
even a successful trial establishes fresh observation immediately before an
operator-attested cut, not byte-level simultaneity at the electrical edge.

**Coordinated native procedure — not authorization to execute now:**

1. Agree one new-candidate deployment/interruption/reader/recovery session,
   an immediate STOP cue and a communication path independent of board SSH.
   Preserve the accepted archive/recovery media and Ubuntu eMMC. Public data
   only; no transfer medium, wallet secrets, private-key contents, journals
   or browser-profile dumps in evidence. Identify the actual power supply
   and exclude USB/data/display/peripheral back-power paths before arming.
2. Identify the currently authorized spare whole SD and reader afresh. Use
   the established guarded flash/readback workflow for this exact candidate.
   Do not infer a target from an old `/dev/sdX` name. Authenticate the boot's
   entire RAM-host-key fingerprint through trusted local HDMI/serial, then
   independently match a scan before creating a dedicated known-hosts file.
   If HDMI End Session is needed, do it **before** arming; preserve recovery
   fingerprints separately. Never disable strict host-key checking.
3. Through strict SSH, record `status`, explicitly `restart`, then record
   `status` again. Require native environment, isolated management, root
   links down, all three kiosk services active, valid `boot_id` and all seven
   `public_canary_present` values false. Record candidate identity separately:
   status does not attest the full image hash. Obtain visible public-data
   application/ready confirmation. Preexisting canaries mean STOP, not cleanup.
4. On the powered host, use the actual local key path, verified known-hosts
   file, expected boot UUID and a new ignored output path:

   ```sh
   scripts/capture-power --host "$HOST" --identity "$KEY" \
     --known-hosts "$KNOWN" --boot-id "$BOOT_ID" \
     --output "$EVIDENCE/precut-power.jsonl"
   ```

   Wait for the fsynced LIVE coordination gate, never an estimated sleep,
   BEGIN, HTML hash or final PASS. Only under the separately agreed physical
   authorization, give an immediate cue while the gate is fresh. Operator
   removes actual board power without End Session, reset, stop or SD removal,
   and attests action/time and complete loss of power. Cancel on stale/
   unavailable gate, FAIL/REVOKED, wrong identity or insufficient readiness.
   Never use a delayed chat message as the immediate cue.
5. Optional terminal input `CUT` records an already-performed human
   attestation, not permission or independent proof. If EOF arrives first,
   retain a separate contemporaneous event record. The last positive frame
   and action must establish the at-most-three-second bound; otherwise the
   live-at-cut result is inconclusive. Preserve transport failures/partial
   evidence; no automatic retry. Normal expiry cleans up and is not a cut.
6. With the board completely OFF, move only the system SD into the host
   reader; prevent automount. No mount/fsck/repair/reflash/trim. Re-identify
   the reader, whole-device capacity and authorization. With `IMAGE` naming
   the verified **raw new candidate**, use the established read-only checks:

   ```sh
   scripts/flash-sd --check --image "$IMAGE" --sha256 "$SHA256" \
     --device "$TARGET" --expected-size "$TARGET_BYTES" \
     --expected-serial "$READER_SERIAL"
   sudo /usr/bin/cmp --bytes "$IMAGE_BYTES" -- "$IMAGE" "$TARGET"
   ```

   `cmp` exit0 proves equality of the image extent; exit1 is mismatch and
   other nonzero exits are errors/inconclusive. Record identities and whether
   observed directly or operator-reported. Never enter a sudo password into
   chat/logs. Preserve mismatches untouched; do not reflash over evidence.
   Only after PASS, return SD to the powered-off board and restore power.
7. Authenticate the recovered RAM host key again through trusted local
   HDMI/serial; address continuity is not identity. FIRST authenticated action
   is `status`, before any qualification/restart/stop. Require a different
   boot UUID, native/isolation policy and all seven fixed paths absent.
   If HDMI End Session was necessary for authentication, explicitly record
   that the two session/payload paths were already cleaned: their absence
   is post-cleanup evidence only. The five host tmpfs paths retain their
   narrower prequalification residue scope. Do not invent serial access.
8. Preserve that residue evidence, then explicitly `restart`, run one normal
   `qualify`, and `restart`/`status` again. Obtain visible EntropyLab return.
   Do not rerun historical crash43/43 solely to reconfirm it. Link the new
   image, pre-cut UUID/frames/action timing, physical attestation, read-only
   comparison, authenticated recovery UUID, residue scope and normal result
   in one outcome record. Report failed/inconclusive components separately.

Excluded: secure RAM erasure/remanence, browser-internal wallet copies,
DRAM/register forensics, hidden flash/FTL state, unused SD tail, eMMC, transfer
media, electrical voltage tracing, repeated-cycle reliability, complete
application workflows, verified boot/anti-rollback and production/offline
approval. D14 remains enforced. No board access or physical action occurred
during this host preparation.

Durable candidate retention passed complete decompression, size/SHA-256 and
byte-for-byte comparison against the raw candidate; archive and manifest
were fsynced. Archive:
`artifacts/rockos-m1s-management-power-20261111.img.xz`,
285,758,132 bytes, SHA-256
`294102f285548e2b265675db02d3a09dbdd166b2dc6b5abc365b4b6aeba64bd5`.
The adjacent raw-image manifest and archive checksum are retained;
`candidate-preservation.json` records the observed result and5,102,252,032
free host bytes afterward. The accepted crash/recovery archive was not changed.

Final candidate VM (`vm-final-v2/verdict.json`) passed **117 management/
display/protocol checks**, with normal observer38/38 and forced-crash43/43
PASS. The real strict-SSH path rejected action arguments, wrong known-host
key and wrong boot identity; both a disconnected stream and locally
interrupted recorder still reached cleanup. Paused SSH was not fresh.
The full300-second hold preserved99 LIVE frames, then REVOKED, FAIL and
remote exit1, with all seven fixed paths absent afterward and the same boot
UUID. No cut attestation was fabricated; source-image nonmutation passed.
The complete run took1,819.09 seconds. Host parser/control-flow evidence
separately passed12 checks; it is not counted as real SSH or native evidence.

**Native freshness is still unverified.** The VM's conservative age bound
was at least13.0556 seconds, so the three-second coordination gate correctly
never opened. The host parser's fast synthetic stream exercised opening and
stale revocation, but cannot establish native timing. Do not relax the gate
to manufacture a usable VM/native cue. The next physical session must first
deploy/authenticate this candidate and establish an actual fresh native gate;
if it cannot, stop without a cut. `integration-verification.json` links the
bounded results and explicitly records no board access, physical interruption,
accepted-image change or production approval.

#### Supplied historical compiler closes SPL/U-Boot reproduction — 2026-11-11

The operator supplied
`/home/agent/gcc-linaro-11.3.1-2022.06-x86_64_aarch64-linux-gnu.tar.xz`,
165,174,348 bytes, SHA-256
`c717b84be0cc518871902d67948cddfbf28035556fe82297397a76b580583eff`.
Safe archive extraction retained the original and rejected unsafe archive
members through Python's data filter. The extracted compiler and linker
reported exactly the captured GCC11.3.1 20220604/revision
`591c0f4b92548e3ae2e8173f4f93984b1c7f62bb` and Linaro Binutils2022.06
2.37.20220122 identities. The operator subsequently confirmed downloading
the supplied archive from the [ODROID vendor URL](https://dn.odroid.com/toolchains/gcc-linaro-11.3.1-2022.06-x86_64_aarch64-linux-gnu.tar.xz).
This records operator-reported acquisition provenance; the earlier agent
HTTP403 remains a historical access failure, not evidence that the URL is
invalid. No separately authenticated vendor checksum/signature has been
verified; version agreement and our computed digest do not supply one.

A clean in-tree build used unmodified pinned source
`1e8c8a69135d6ab08976e7bb77bf1dff6c174f2b` and the original
`odroid_rk3566_defconfig`. Resolved `.config` SHA-256:
`a18b267518a41ed5865773d4493f00691dfc133e2600797621c11c69528e1187`.
Observed version metadata was supplied through `UBOOTRELEASE`, with the
escaped hash used by the vendor's `scripts/setlocalversion`. A retained
build-only `date` wrapper pins epoch1743994214 with `TZ=Asia/Seoul`, producing
the captured April7,2025 11:50:14 +0900 timestamp without editing source.
The original `SOURCE_DATE_EPOCH` rule forces UTC and would not preserve that
captured timezone. No compiler-warning suppression or source patch was used.

The actual `make -j2 u-boot-nodtb.bin spl/u-boot-spl.bin dtbs` completed
successfully in45.15 seconds:

| Component | Compared bytes | SHA-256 | Result |
| --- | ---: | --- | --- |
| U-Boot executable payload | 1,275,344 | `efaf4cf011a87bfee53b548b6a67f5eada8e35b0d61d6ad212a1222f3c8b4a3a` | Full byte equality |
| SPL captured sector extent | 253,952 | `57394fa8c290d515bf171deab92817a54ecd42783fc5c54eefd71019a500d3cb` | Full byte equality after explicit sector padding |
| Bootloader FIT DTB | 14,500 | `11938f6df3597f928f4aeb9fd0e78590bb20068732d3d4162ef93bab2e330e15` | Full byte equality |

The rebuilt SPL itself is253,732 bytes, SHA-256
`8a8b12fa0bd37328ea327574e1a19b4888abeb26fdaf2b7e96ba4c4996cfd4aa`.
All bytes match the captured prefix; the remaining220 captured bytes are
zero and exactly complete its512-byte sector alignment. Padding is explicit,
not a claim that raw SPL and its larger captured extent have equal lengths.
All13,784 original archive source entries, including symlink targets, were
checked unchanged after compilation.

Initial failures remain visible: an unescaped hash in the command-line
banner broke the vendor's shell generation rule; using its existing escaping
fixed this. The first successful out-of-tree build embedded33 absolute source
paths in U-Boot and8 in SPL, changing string/data layout and hashes. A fresh
in-tree build removed that difference without patching source or postprocessing
executable bytes. The failed/mismatching logs, commands and comparison records
are retained alongside the successful reconstruction.

Evidence under `artifacts/provenance-followthrough-20261111/bootloader/`:
`supplied-toolchain-verification.json`, `historical-in-tree-inputs.json`,
`historical-in-tree-build.log`, `historical-in-tree-result.json` and
`historical-firmware-reproduction.json`, plus the source/build outputs and
clock wrapper. This supersedes the earlier missing-compiler/executable-
reproduction blocker. It does not reproduce complete IDB/FIT containers,
bootstrap/authenticate the compiler, rebuild DDR/ATF/OP-TEE from source,
resolve redistribution terms or approve production. The vendor request is
narrowed accordingly and remains unsent for the operator to handle.
No firmware execution, board access, flashing or accepted-image change;
the additional physical power-loss test remains explicitly deferred.

### Manual/standalone cleanup ownership and startup refusal — 2026-11-11

Reproduced a launcher ownership defect in an isolated ARM64 systemd VM:
with a real standalone Cage/Chromium session running, the actual packaged
manual `rockos-chromium stop` failed the ownership-preservation assertion.
The manual command checked only its own differently named units before
removing payload/seat directories also used by standalone sessions. This is
a legitimate root-operated command collision, not an unprivileged exploit.

`scripts/rockos-chromium` now uses the standalone `/run/rockos-kiosk.lock`
with nonblocking exclusive acquisition and refuses commands when
`/run/rockos-kiosk-owned` exists. It checks ownership before locking to avoid
unnecessarily contending with standalone teardown, then again under the
shared lock to close the preparation race. No application bytes, browser
confinement, standalone service policy or signing requirements changed.

The existing `scripts/qualify-sd-vm` now exercises actual manual-command
refusal while Chromium is live, busy-lock refusal with public files preserved,
and successful stale manual-state cleanup after releasing the lock.
A separate RAM-only fault replaces seatd's readiness post-command with
`sleep 60`, retaining the real broker and its packaged ten-second startup
timeout. The VM observed the actual socket, timeout result, no new session
execution, empty service cgroups, removed owned paths and no automatic
restart. Subsequent normal startup and forced-Cage-crash recovery passed.

After-fix smoke: **two cold VM boots PASS**, 559.54 seconds total command
time. Normal cleanup, crash cleanup, restart freshness, cold-canary absence
and the shared confinement observer also passed. Both reproduction and
after-fix runs verified the source image remained byte-identical:
`6c3a41d5bd842f52c970066d26fdc302fc71b594bf2cc56ba3e15f615ff25e73`.

The after-fix run explicitly read-only bound the current launcher from RAM
over the installed launcher; launcher SHA-256
`603449703eb86dcacb939cfeeb97ec6ee6996437d09b9d8170c82babb9748a11`.
This is source-code runtime verification, **not qualification of a newly
packaged image**. The normal qualifier still tests installed code without
silently injecting repository sources. Evidence is retained under
`artifacts/kiosk-hardening-20261111/`: before/after verdicts, serial protocol
logs, initramfs inputs, the source-overlay manifest and scope record.
The temporary host drivers were removed after verification.

No board access, flashing, physical display/touch or power-cut test occurred.
Accepted images, application bytes, installer deferral and D14 remain
unchanged. Deploying this fix requires a separately built and qualified
image; previously archived images intentionally retain their original bytes.

### USB camera diagnostic candidate — 2026-11-11

Operator supplied the packaging photograph for **Waveshare OV5640 5MP USB
Camera (B), SKU21635**, then reported connecting it to the ODROID. A read-only
SSH `status` using the retained pinned host key succeeded: native connected
development, active preparation/broker/session, isolated management namespace,
and root links down. That installed controller cannot enumerate USB/video
devices. The operator selected preparing a separate diagnostic candidate,
not rebooting, flashing or opening browser camera access.

The exact retained trim3 configuration SHA-256
`3e8a539b845b046c2eedaa6804f7b124ce1ff4f4db1730d379d03e78d1a77237`
includes `CONFIG_USB_VIDEO_CLASS=m`, `CONFIG_VIDEO_V4L2=m` and their media/
videobuf2 dependencies. Existing module reproduction evidence includes
`uvcvideo.ko`, `videodev.ko` and the videobuf2 modules. This establishes
configured/built support, not a currently bound driver or working camera.

`scripts/rockos-management` adds only the exact remote action `camera`.
It retains command serialization and original PID1 namespace checks, reports
bounded USB VID/PID and printable product/manufacturer descriptors, and queries
only USB-backed V4L2 capture nodes. Fixed enumerated device paths are opened
read-only/nonblocking/nofollow and checked against sysfs character-device
identity. Only QUERYCAP, ENUM_FMT, ENUM_FRAMESIZES and ENUM_FRAMEINTERVALS are
issued. No serial attribute, image, stream, format-setting, module-loading or
browser-device operation is included. Range interval results are explicitly
labelled endpoint samples rather than exhaustive mode lists.

Limits:32 USB records,8 video candidate opens,8 entries per enumeration,
256 scanned entries per class and64KiB final output. Device work runs in a
private five-second worker, with bounded reap and a separate nonblocking lock
so an uninterruptible ioctl cannot accumulate more device workers. Partial
results, errors and truncation remain visible; absence is not fabricated
success. Existing kiosk/lifecycle actions and browser confinement are unchanged.

Candidate raw image: `/dev/shm/rockos-m1s-camera-diagnostic-20261111.img`,
2,298,478,592 bytes, SHA-256
`210234fe4943cc0d4455be65d6135465fb293631298e912f21f4198e9d949150`.
Durable archive: `artifacts/rockos-m1s-camera-diagnostic-20261111.img.xz`,
303,193,332 bytes, SHA-256
`3754659b31b159b05a3f657070889e0ac620665ab749266d9189ad5bfee582b8`.
Adjacent image manifest and archive checksum are retained. Complete
decompression/byte comparison passed; archive, manifest, checksum and parent
directory were fsynced. Only the boot initramfs/allocation metadata changed;
source/root/firmware/kernel/DTB/boot-script identities and filesystem checks
passed. The frozen root intentionally does **not** package the separate
`b35f9d3` manual-launcher fix; this is a camera diagnostic derivative, not a
general updated runtime release.

Host smoke:10 checks PASS covering Linux-header ioctl constants/layout,
enumeration limit boundaries, labelled range endpoints, unsupported/error/
invalid interval handling, real worker-lock contention, actual subprocess
timeout with partial USB preservation, and actual output overflow. Descriptor
responses are synthetic; worker processes/flock and header compilation are real.

Final-image ARM64 QEMU smoke: **130 management checks PASS**, plus38 normal
and43 forced-crash observer checks, in1890.22 seconds. Real authenticated SSH
accepted `camera` while the same live Chromium PID/start-time identity and
kiosk state persisted. No-camera inventory was empty with no errors or
truncation; argument and shell-injection variants were refused. Existing
authentication, forwarding denial, confinement, cleanup, console, retained-
cleanup fault and power-protocol failure cases passed. Source image unchanged.
No physical power cut occurred; the VM freshness gate did not open.

Early VM failures were in the new observer: duplicate cgroup enumeration and
an invalid command-line-based assumption that exactly one Chromium process
would match (actual count8). The final observer uses executable/confinement
evidence consistent with the existing qualifier, tracking the oldest live
Chromium PID/start-time before and after the command. Candidate bytes did not
change during these fixture corrections. An interrupted initial compression
left no published archive; its partial was removed before the verified retry.
Failures and bounded diagnoses remain recorded rather than rewritten as passes.

Evidence: `artifacts/camera-diagnostic-20261111/inputs.json`,
`edge-smoke.json`, `initial-failures.json`, `preservation.json` and
`final-vm-v3/verdict.json`. Temporary host drivers were removed.
Native USB detection, actual supported modes, frame capture and QR scanning
remain **unverified**. Next gate is coordinated RockOS SD deployment after
fresh reader/card identification, followed by trusted local authentication of
the new boot's SSH host key and the fixed `camera` command. Preserve eMMC,
the accepted rollback archive and recovery card; no deployment or reboot was
performed during this work. Application bytes and D14 remain unchanged.

### Native USB camera detection and advertised modes — 2026-11-12

The fresh read-only SD guard identified the expected unmounted15,931,539,456-
byte removable card and matching RockOS partition UUIDs, and verified candidate
SHA-256 `210234fe4943cc0d4455be65d6135465fb293631298e912f21f4198e9d949150`.
Privileged writing required the operator's local sudo interaction. The operator
reported the guarded full write/readback **PASS**; this was accepted as reported,
not rerun. The subsequent local HDMI photograph shows the new boot's stopped
kiosk management page. The scanned public SSH key's entire SHA256 fingerprint
matched that photograph before authentication; a separate per-boot known-hosts
file and strict host-key checking were used.

The actual native fixed `camera` command completed in1.50 seconds:

- USB device `1bcf:c001`, bus path `2-1`, descriptors `USB`/`USB`.
- Capture node `/dev/video0`, driver `uvcvideo`, card label `USB: USB`.
- Advertised formats: Motion-JPEG (`MJPG`) and raw YUYV4:2:2 (`YUYV`).
- MJPEG advertises2592x1944 at up to15fps, and1920x1080 and1280x720 at up
  to30fps. At1280x720, the returned YUYV intervals advertise up to10fps.
- No inventory errors. `truncated=true`: enumeration is bounded to eight
  entries per list, so returned modes are a subset, not an exhaustive list.
- `capture_started=false`; no frames were acquired or camera settings changed.

These are kernel/driver-advertised modes, **not measured capture throughput**.
A subsequent authenticated `status` confirmed the same boot, inactive
preparation/broker/session, isolated management namespace, root links down and
no fixed public-canary residue. The kiosk was left stopped. No new module
loading, browser device exposure, application changes or additional deployment
was performed by the diagnostic commands.

Complete bounded response and local-photo authentication reference are retained
in `artifacts/camera-diagnostic-20261111/native-camera-20261112.json`; card/image
preflight is in `sd-preflight.json`. This closes native USB/UVC detection and
bounded mode enumeration only. Live capture, focus, actual frame rate and
public-fixture QR decoding remain unverified. MJPEG1280x720 at30fps is an
advertised candidate for a later bounded capture test, not an accepted operating
mode or production camera configuration.

### Integrated camera/QR trial — 2026-11-12 (not accepted)

The separate development trial pins unchanged upstream HTML at commit
`5edc4398bc421b762c7de73c2a9a232abba4b62c`, SHA-256
`f186a4de354d8ee1c67e21b587890267bee2657fe4e4bddebb3f5f3240767499`.
See `config/entropylab-camera-trial.json`: this unsigned edge artifact is
public-data-only, not signer approval or a reproduced source-to-artifact build.

Integrated candidate `/dev/shm/rockos-m1s-camera-trial-v3-20261112.img`
is 2,298,478,592 bytes, SHA-256
`4d5a4d117188d5d0aa4fb6b7b3bb2e7be594829e883887ad4871e0835807f581`.
Read-only `flash-sd --check` passed its hash and the currently attached removable
card's metadata. This is not write/readback or native boot acceptance. No media
was written during this preparation; preserve the accepted rollback and eMMC.

`artifacts/camera-trial-20261112/vm-23-loopback/verdict.json` records
**CAPTURE_ONLY**, not a QR pass. The ARM64 VM uses a separately pinned
v4l2loopback module, real V4L2 capture, and ordinary UI permission selection;
it does not inject application code or auto-grant camera permission. The
fixture checks discrete capture and exact public-frame readback. Capability
validation permits the V4L2 core's EXT_PIX_FORMAT metadata bit while still
requiring the expected capture/output, streaming and read/write capabilities.

Observed: Chromium's permission bubble displayed the moving fixture and then
the public QR; the kernel observer counted 3,003 Chromium capture dequeues.
The native selector refused the non-USB fixture. Boundary, shared-observer,
packaged-cleanup and source-image-unchanged checks passed. Screenshot
`permission.png` records the real permission request. The `preview` role's
descriptor/dequeue checks alone do not establish an application-level preview:
the permission bubble itself captures frames.

Unresolved: initial navigation displayed a blank page until an ordinary reload.
An uninterrupted scan after granting access displayed “The scan failed.
Nothing was loaded.” No decoded transaction was observed. Normal-window
diagnosis is separate from kiosk acceptance; do not promote this candidate
based on camera enumeration or the permission preview. Physical USB capture,
focus, optical QR decoding and native performance remain unverified.

The qualifier now additionally requires visible “Stop camera”/“Close”
application controls and rejects the camera-permission bubble for a preview
role. Offline replay through its actual screenshot/OCR action rejected both
retained v23 non-application preview frames. This regression check uses recorded
screenshots and serial samples, not a new live-capture acceptance run.

The unaccepted v3 candidate is durably preserved at
`artifacts/camera-trial-20261112/rockos-m1s-camera-trial-v3-20261112.img.xz`,
archive SHA-256
`27ac1be8bc7c625f9908ae1d5b389c8c44eb8ad925489d7bb8e2c00c400f4e80`.
Full decompression matched the raw-image pin; persistent/RAM archive byte
comparison and `sync -f` passed. The adjacent build manifest and
`preservation.json` retain provenance. Preservation is not deployment approval.

Normal-window diagnostic `vm-27-exit-diagnostic` identified the first caught
scanner failure as **Error: TIMEOUT**, paused on promise rejection, rather than
a camera-permission refusal. Screenshot `decoder-exception-settled.png` retains
the debugger surface. The unchanged pinned HTML itself sets the QR worker
`timeoutMs` default to `4e3` and rejects the outstanding decode with `TIMEOUT`
from that timer. No earlier exception pause occurred in this attempt. This
identifies the watchdog path, not whether worker startup or decoding consumed
the deadline, and does not prove native-board timing. The diagnostic resumed
and passed packaged cleanup, shared-observer, boundary and unchanged-image
checks. Neither the application nor its deadline was modified.

Native opt-in is `config/camera-trial.json`: USB VID/PID `1bcf:c001`, driver
`uvcvideo`, `standalone-development` only. Missing or explicitly disabled policy
keeps camera access off; an enabled policy requires exactly one eligible
matching capture node. It does not grant microphone access or authorize a
production profile. VM loopback selection remains separate from native USB
selection.

VM29 also exposed a process-exit race in the observer: globbing
`/proc/PID/root/dev` can silently return no entries after a Chromium process
exits. The observer now pins the device directory with an open descriptor
before enumerating and checking the exact video node. A Linux process-lifetime
smoke reproduced the old empty-glob behavior and verified that the pinned
directory retains its entries after exit. The exact-device and no-audio checks
remain enforced. Live ARM64 VM30 subsequently passed observed boundaries,
shared-observer, packaged cleanup and unchanged-image checks with the fix.
VM30 was startup diagnosis only, not a camera/QR acceptance run. Its kernel
probe captured the startup kernel-origin SIGKILL but no `audit_seccomp`
decision; this does not establish seccomp as the cause of that signal.

VM31 and VM32 did not reach browser readiness because the disposable diagnostic
wrappers generated incorrectly indented guest cleanup code. These attempts
provide no signal-origin evidence and are not product startup regressions.
The kill-origin wrapper was corrected and its generated guest compiled before
the next VM attempt. The v3 image remained unchanged in the failed attempts.

The latest removable-SD preflight again passed for `/dev/sdb`, size
15,931,539,456 bytes, reader serial `000000002961`, against the pinned v3 image.
This was `scripts/flash-sd --check`: image hash and metadata only, no media
writes, readback verification or deployment approval. The reader serial does
not uniquely identify the card.

VM34 retained bounded exit-origin records (VM33's oversized trace record had
been discarded by the existing 4096-byte serial limit; the diagnostic now
emits eight records per message). The observed sequence was:
`chromium-365 do_group_exit(code=0)` at156.648279,
`zap_other_threads` at156.648345, then sibling-thread exit handling and
`PerfettoTrace-367 SIGKILL/code=128` at156.851287. This supports process-exit
cleanup, not the earlier interpretation of that SIGKILL as proof of a fatal
seccomp decision. Why the initial child exited and navigation stayed blank is
still unresolved. No confinement was relaxed.

VM34 passed boundary, shared-observer, packaged-cleanup and unchanged-image
checks; its verdict remains DIAGNOSTIC_ONLY, not camera/QR acceptance.
The remaining hardware prerequisite is a coordinated public-data native trial
to compare cold startup and the unchanged four-second QR deadline on the
ODROID. Emulated capture, debugger observations and SD preflight do not replace
that test or authorize flashing. The accepted rollback and eMMC are untouched.

### Native camera/QR trial pass (P43-CAMERA-02) — 2026-11-13 to 2026-11-21

The operator flashed the experimental v3 camera-trial SD image
(`4d5a4d117188d5d0aa4fb6b7b3bb2e7be594829e883887ad4871e0835807f581`, pinned
unchanged upstream EntropyLab edge commit
`5edc4398bc421b762c7de73c2a9a232abba4b62c`, `config/entropylab-camera-trial.json`,
USB camera policy `1bcf:c001`/`uvcvideo`) to the removable SD card and booted it
natively on the ODROID-M1S Lite 2GB with the Waveshare 7inch HDMI LCD (C).

Observed native results (operator-confirmed, public data only):

1. **Startup without camera attached (2026-11-13):** Booting with the USB
   keyboard and touchscreen occupying both USB ports (camera unplugged) caused
   `rockos-kiosk-prepare.service` to exit with status `1`, preventing seat and
   browser startup. In this trial build, `scripts/rockos-camera` requires an
   enabled camera policy to resolve exactly one matching USB capture node at
   kiosk preparation time rather than degrading gracefully or supporting later
   hotplug.
2. **Direct boot, camera capture, and PSBT v1 QR scan (2026-11-13 & 2026-11-21):**
   Powering on with the USB camera and Waveshare touchscreen connected opened
   EntropyLab **directly after boot with no reload required** (confirmed
   2026-11-21). Live camera capture worked, and scanning a **public PSBT v1 QR
   example** populated the PSBT Inspector and displayed the transaction's inputs
   and outputs (confirmed 2026-11-13). Neither the QEMU VM's initial blank page
   nor its four-second QR decoder `TIMEOUT` reproduced on the board.

Bounds and remaining items:

- This is an operator-confirmed native **boot → USB camera capture → public PSBT
  v1 QR inspection** pass on a development-only, pinned-edge image.
- It does not establish transaction signing, animated/multi-part UR or PSBT v2
  QR decoding, camera hotplug, graceful startup when the camera is absent, or
  production security acceptance.
- Follow-up: allow kiosk startup to proceed cleanly when no USB camera is
  attached (instead of failing `rockos-kiosk-prepare.service`), and test
  multi-part QR formats and post-scan cleanup on hardware.

### Native M1/M2/M4 dev-shell loop, M5 OSK + QR fixes, and M3 SD|MMC initramfs reboot — 2026-11-29

- **M1 & M4 native SD flash + Ethernet dev loop PASS:** Operator flashed
  `artifacts/dev-shell-20261128/rockos-m1s-dev-shell-20261128.img`
  (`bc1e11a63e2cdd757c4570d0b36676f38b991df487fb483143df9365225c4585`) via
  `scripts/rockos-install` and cold-booted natively on ODROID-M1S Lite
  (`192.168.1.252`). Persistent Dropbear Ed25519 host key
  `SHA256:0xeuY2t4KHsYwY3u6N7TDeqQfrS9acU8hZ9BPE7CT8s` matched byte-for-byte;
  kernel `5.10.198-rockos-trim3`, `ROOT_MOUNT=ro,relatime`, `NET_INTERFACES=lo`
  in PID 1, `WIFI_BT_MODULES=NONE`, USB camera `/dev/video0` (`optional: true`)
  granted, and `prepare`/`seat`/`session` all `active`.
- **Live Ethernet sync (`scripts/rockos-dev-sync`):** Pushed updated
  `rockos-chromium` (`?osk=1`) and multiple rebuilt `EntropyLab v1.1.1-dev`
  HTML images directly over Ethernet (`remount,rw` → tar → `remount,ro` →
  kiosk restart) with zero SD card swaps.
- **Native camera/QR & touchscreen OSK hardware passes:**
  - Unplugging/replugging the USB camera mid-session was not picked up by the
    running `bwrap` sandbox (expected until kiosk restart/reboot); rebooting
    with the camera attached authorized `/dev/video0`.
  - Isolated an upstream bug in EntropyLab `src/js/qr-text-scan.js`: Chromium's
    camera-permission prompt blurred the page and triggered `hodl:conceal`
    (`reason: "blur"`), immediately stopping the stream (*"The camera is off."*).
    Implemented the `awaitingCamera` + visible-blur guard (mirroring
    `qr-psbt-scan.js`) on `doggyballs/entropylab` branch
    `fix/text-scan-permission-blur` (`ee8db1c2`, 27/27 tests PASS). Operator
    confirmed the camera bug is fixed on hardware and scanned both **PSBT QR
    and Seed QR** successfully.
  - Refined `doggyballs/entropylab` branch `feat/kiosk-osk` (`081b2a2f`, 6/6
    unit tests PASS) so `#beta-disclaimer-proof` never auto-opens the keypad on
    `focusin` (preventing the keypad from obscuring the Step 2 prompt digit),
    opening only on explicit tap/click. Operator confirmed the touchscreen
    keyboard behaved properly on the Waveshare 1024×600 panel.
- **M3 `SD|MMC` initramfs native ODROID cold-reboot PASS:** Patched
  `/dev/mmcblk1p1/initrd.img` on the live ODROID SD over Ethernet with our new
  `SD|MMC` card-type check (`c40d293a…`), backed up the previous initrd, and
  rebooted cleanly over SSH (`boot_id` rotated `c41e4221…` → `a4ef4cfa…`;
  `prepare`/`seat`/`session` all `active`). No eMMC bytes were written yet.
  Built complete `SD|MMC` dev-shell image
  `artifacts/m3-sdmmc-dev-20261129/rockos-m1s-dev-sdmmc-20261129.img`
  (`c21068ab63f5c73a248bce7a3e33e2f86f69438549a7c8f5a8a772942d11be6a`).
- **M6 clean air-gapped production-candidate image:** Built
  `artifacts/m6-production-20261129/rockos-m1s-production-v1-rc1-20261129.img`
  (`5ff5bf69cdceba0d92a750deec9ccbc67f5d6f96893e375660f1253de0899b89`), verified
  `build-sd-management` refuses to attach dev SSH to it, verified manifest &
  sidecar via `scripts/rockos-install verify --advanced`, and audited static +
  ARM64 QEMU runtime air-gap invariants via `scripts/verify-production-image`.

### Native M3 eMMC installation and cold-boot verification — 2026-11-29

- **Upstream PRs submitted under `doggyballs`:** Rebased both EntropyLab
  branches cleanly onto `OogaBoogaX/entropylab:rock` and opened PR `#1564`
  (`feat/kiosk-osk`, `b3bd3ebe`, addressed CodeRabbit default-URL test comment)
  and PR `#1565` (`fix/text-scan-permission-blur`, `1965418b`).
- **Streamed eMMC write + readback PASS:** Upgraded `scripts/rockos-install-emmc`
  to stream gzip-compressed images over stdin (`--image - --gzip --size`) with
  `O_EXCL` + `flock`, `fsync` + `BLKFLSBUF`, full byte-for-byte SHA-256
  readback, and `[32KiB..3MiB)` SPL/U-Boot prefix SHA-256 verification. With
  operator authorization, streamed
  `artifacts/m3-sdmmc-dev-20261129/rockos-m1s-dev-sdmmc-20261129.img`
  (`2,298,478,592` bytes,
  `c21068ab63f5c73a248bce7a3e33e2f86f69438549a7c8f5a8a772942d11be6a`) to
  `/dev/mmcblk0` while booted from SD (`/dev/mmcblk1p2`). Full readback matched
  byte-for-byte (`c21068ab…`) and `[32KiB..3MiB)` SPL/U-Boot prefix readback
  matched `7a5c1cd0f556a26097f4fc737529e84e1b38c3806152aa6a5a2626941b790263`.
- **Native eMMC cold-boot PASS (no SD card inserted):** Operator powered off
  the ODROID, removed the SD card, and powered back on. Verified directly over
  Ethernet SSH (`192.168.1.252`, persistent Ed25519 host key matched with no
  prompt):
  - `boot_id`: `0a8d46e8-756b-4bc5-9b8c-b7c153a522ad`
  - Kernel: `5.10.198-rockos-trim3`, `WIFI_BT_MODULES=NONE`
  - Root: `/dev/mmcblk0p2` (`ext4 ro,relatime`), `mmcblk0` `type=MMC`
    (`31,293,702,144` bytes), `/etc/rockos/boot-root-uuid`
    `20217a8a-d3ab-4bdd-b6d0-b9338fadbf5b`; no `/dev/mmcblk1` (SD) present
  - PID 1 network interfaces: `lo` only
  - Units: `rockos-splash.service` exited `0/SUCCESS` (`15.772s`),
    `rockos-kiosk-prepare`, `rockos-kiosk-seat`, and `rockos-kiosk-session` all
    `active`; Chromium launched `file:///opt/rockos-session/entropylab.html?osk=1`;
    USB camera `/dev/video0` enumerated cleanly.
- **Native absent-camera eMMC reboot PASS (closes M2):** Operator unplugged
  the USB camera; triggered reboot over SSH from eMMC. Confirmed `boot_id`
  rotated `0a8d46e8…` → `b5026d53-40f1-440a-b4f5-a9b018d9856a`, root
  `/dev/mmcblk0p2` (`ext4 ro,relatime`), `NO_VIDEO_DEVICES`, and
  `rockos-kiosk-prepare`, `rockos-kiosk-seat`, and `rockos-kiosk-session` all
  `active` with Chromium serving
  `file:///opt/rockos-session/entropylab.html?osk=1`.
- **Next step:** Proceed to Step 3 (boot dev SD card, stream clean air-gapped
  M6 production candidate `rockos-m1s-production-v1-rc1-20261129.img` to
  `/dev/mmcblk0`, remove SD, and complete native air-gapped M6 sign-off).

### Native M6 (`v1-rc1`) air-gapped eMMC production sign-off — 2026-11-29

- **SD escape-hatch override PASS:** Operator powered off, re-inserted the
  dev-shell SD card, and powered on. Verified over SSH that the ODROID booted
  cleanly from `/dev/mmcblk1p2` (`SD`, `boot_id = c716ff46-2341-4813-a479-6e4aec1b38fc`,
  UUID `38c6b93f-aff6-4c68-b8d8-40c590469b9e`) overriding RockOS on eMMC, with
  `/dev/mmcblk0` unmounted.
- **Streamed M6 `v1-rc1` eMMC write + readback PASS:** Verified local SHA-256
  (`5ff5bf69cdceba0d92a750deec9ccbc67f5d6f96893e375660f1253de0899b89`) and
  `[32KiB..3MiB)` SPL/U-Boot prefix (`7a5c1cd0f556a26097f4fc737529e84e1b38c3806152aa6a5a2626941b790263`),
  streamed `artifacts/m6-production-20261129/rockos-m1s-production-v1-rc1-20261129.img`
  (`2,298,478,592` bytes) to `/dev/mmcblk0` via `scripts/rockos-install-emmc`,
  and verified full byte-for-byte readback + SPL/U-Boot prefix readback after
  `fsync` + `BLKFLSBUF`.
- **Native air-gapped eMMC cold-boot sign-off PASS:** Operator removed the SD
  card (leaving USB camera unplugged and USB keyboard attached) and cold-booted
  directly from onboard eMMC:
  - **LAN dark check (observed from workstation):** ICMP ping to `192.168.1.252`
    returned 100% packet loss (`3 transmitted, 0 received`), SSH port 22 timed
    out, and `ip neigh show 192.168.1.252` transitioned `DELAY` → `PROBE` →
    `FAILED` (no Layer 2 ARP response).
  - **Operator hardware verification:** Clean EntropyLab boot splash (no Linux
    penguins), booted directly into EntropyLab with no camera attached, touch +
    USB keyboard + public test vector worked with no issues, and power-cycling
    returned to a completely fresh warning screen with zero leftover state.
- **Remaining V1 closure:** Wait for upstream EntropyLab PRs `#1564` (OSK) and
  `#1565` (QR text-scan blur fix) to merge and a new signed release (resolving
  `D14`) to be published, update `config/entropylab-release.json`, rebuild the
  final V1 production image, re-verify via `verify-production-image` and
  `rockos-install verify --advanced`, and publish final V1 release artifacts.
