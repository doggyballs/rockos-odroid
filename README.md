# RockOS ODROID

Air-gapped EntropyLab appliance for **ODROID-M1S Lite 2GB (RK3566, 32GB eMMC)** with the **Waveshare 7inch HDMI LCD (C)** (1024×600 HDMI + USB capacitive touch).

**Status (2026-11-28):** Independent RockOS SD boot is working natively on the ODROID-M1S Lite with the minimal `5.10.198-rockos-trim3` kernel (no Wi-Fi/BT code), pinned Debian trixie ARM64 rootfs, sandboxed Chromium kiosk, Waveshare HDMI + reboot-stable USB touch, USB keyboard hotplug, EntropyLab boot splash, forced-crash cleanup, single-cycle power-loss recovery, and native USB UVC camera capture + public PSBT v1 QR inspection. Current focus is shipping **V1** via the [V1 Shipping Roadmap](PLAN.md#v1-shipping-roadmap--fast-dev-workflow-2026-11-28): fast Ethernet/SSH + PiKVM dev loop, graceful camera-absent startup, eMMC installation alongside SD boot, the [companion installation CLI](docs/installer-cli.md), and the upstream EntropyLab touchscreen keyboard PR (`osk-v1-durable`). Vu8S and hardware-backed eMMC verified boot are deferred to Post-V1. Never use real wallet secrets on development builds.

## Start here

- [Development plan and V1 roadmap](PLAN.md): active V1 milestones (`M1`–`M6`), decision register, and task ledger.
- [Agent contract](AGENTS.md): home-LAN fast dev workflow, dev vs. production separation, and safety rules.
- [Companion installation CLI spec](docs/installer-cli.md): V1 `rockos-install` design for verified SD/eMMC installation (normal + advanced hash/signature inspection).
- [eMMC installation & recovery](docs/emmc-install.md): single-image SD/eMMC boot architecture, UMS/on-board install steps, and escape hatches.
- [Application provenance contract](docs/application-provenance.md): unchanged-upstream EntropyLab rule and verification boundaries.
- [Release verification](docs/release-verification.md): pinned EntropyLab artifact fetch and signature verification workflow.
- [HDMI display baseline](docs/hdmi-display.md): Waveshare 7inch HDMI LCD (C) hardware, WS170120 touch driver fix, persistence, and rollback.
- [Native runtime evidence](docs/vendor-runtime-smoke.md): observed hardware trials, camera/QR pass, kernel trims, and remaining V1 checks.
- [Development launcher & standalone startup](docs/development-launcher.md): vendor-Ubuntu `rockos-dev` launcher and standalone Debian PID-1 kiosk architecture.

The acquisition script verifies and stages the upstream self-contained HTML on the workstation. This command does not install a browser, change board startup, or flash storage:

```sh
python3 scripts/fetch_entropylab.py --gpg required
```

Requirements: Python 3 and GnuPG; internet access for the initial fetch. Downloads stay in ignored artifacts/. Signatures checked against keys obtained from the same release do not independently authenticate the publishers. See verification documentation for trust limits.

## Companion installation CLI (`rockos-install`)

Use [scripts/rockos-install](scripts/rockos-install) (see [docs/installer-cli.md](docs/installer-cli.md)) to inspect configured EntropyLab pins and local images, verify hashes and detached GPG signatures (normal or `--advanced` view with copyable standalone `sha256sum`/`gpg` commands), list candidate removable USB targets, and perform guarded SD/UMS flashing with byte-for-byte readback via `scripts/flash-sd`:

```sh
scripts/rockos-install list
scripts/rockos-install verify --image artifacts/dev-shell-20261128/rockos-m1s-dev-shell-20261128.img --advanced
scripts/rockos-install devices
sudo scripts/rockos-install flash --image <image.img> --device /dev/sdX --write
```

## Fast home-LAN development (`--dev-shell` + `rockos-dev-sync`)

For rapid development on a trusted home LAN without repeated SD card swaps, build a development image with `scripts/prepare-management-payload --dev-shell --host-key artifacts/dev-ssh-hostkey.dropbear` (never present in production images). Once booted, push updated scripts, camera policy, or test EntropyLab HTML directly over Ethernet:

```sh
scripts/rockos-dev-sync --host 192.168.1.252 --scripts --camera-policy config/camera-trial.json --restart
```

## Build the Debian runtime

The default `runtime` profile produces a runtime tar for qualification under
the existing `rockos-chromium` host launcher. The explicit standalone profiles
add PID-1 startup and filesystem policy. **None is a complete bootable disk
image or a production-qualified OS.** Building never installs anything on
the board, enables its services, or flashes storage.

Build-host prerequisites: Python 3.11+, mmdebstrap, arch-test, QEMU ARM64
binfmt emulation, uidmap/subordinate UID support, and Debian archive keys.
The qualified host is Ubuntu 24.04 with mmdebstrap 1.4.3. The builder checks
the exact bootstrap version and archive-keyring digest in
`config/debian-runtime.json`; changes require an explicit reviewed pin update.
Keep the Buildroot cross-compiler separate: it is not used for this
binary-package-based runtime build.

```sh
scripts/build-debian-runtime build \
  --html artifacts/entropylab/v1.0.0/entropylab.html \
  --output artifacts/debian-runtime/rockos-trixie-arm64-20261029.tar
```

Default mode is rootless `unshare`; `--mode root` is available for a separately
authorized privileged build. The fixed Debian and Debian-security snapshot
URLs retain APT signature/hash verification. Only historical repository
expiry checking is disabled. No Recommends are installed. The original HTML
is verified before staging, inside the build hook, and again in the output.
Existing output is never overwritten; failed builds do not publish a tar.

The tar includes `usr/share/rockos/runtime-manifest.json` with binary/source
package versions, build-input hashes, tool versions and ARM64 execution
results. Third-party documentation/licenses are retained. This manifest is
not a complete SBOM/corresponding-source release, and no byte-reproducibility
claim follows from one build. Bounded native display, chooser, sandbox and
lifecycle smoke and the exact-stack physical input checklist passed.
Full workflow and sustained resource/latency acceptance remain open.
See [native runtime evidence](docs/vendor-runtime-smoke.md) for measured
versions, hashes and remaining gates.

### Standalone userspace candidates

```sh
scripts/build-debian-runtime build \
  --profile standalone-development \
  --html artifacts/entropylab/v1.0.0/entropylab.html \
  --output artifacts/standalone-development-20261031-browser-bind.tar
scripts/build-debian-runtime build \
  --profile standalone-production \
  --html artifacts/entropylab/v1.0.0/entropylab.html \
  --output artifacts/standalone-production-20261031-browser-bind.tar
```

Both profiles package a locked kiosk account, static startup/broker/session
units, explicit init/udev/module/display/BPF dependencies, read-only-root
preflight and bounded volatile mounts. The root-owned `/opt/rockos-session`
bind destination is created at build time, not on the read-only booted root.
Failure status reports sanitized manager result/exit codes without journal or
browser contents. Development retains a RAM-only journal;
production disables journal storage. Neither provides a login, SSH service,
host networking setup or removable-media interface. Profile names do not
certify production safety.

The manifest records installed policy hashes, masked/enabled units and the
external boot inputs still required: coherent kernel/modules, DTB/firmware,
bootloader, image-specific initramfs and fresh filesystem identifiers.
See [standalone startup](docs/development-launcher.md#standalone-debian-startup)
for policy and native acceptance gates. Do not extract these over the working
Ubuntu installation or flash the tar as a disk image.

### Complete experimental SD image

`scripts/build-sd-image` now assembles a **complete, native-boot-unqualified
development disk image**, not just a userspace tar. It never opens a block
device. Run through fakeroot, not sudo:

```sh
fakeroot -- python3 scripts/build-sd-image \
  --inputs artifacts/sd-vendor-inputs \
  --output artifacts/rockos-m1s-development-sd-20261031-browser-bind.img
```

The input directory must contain the exact files/hashes in
`config/sd-inputs.json`: standalone-development userspace, public working-board
kernel/modules/DTB capture, static ARM64 BusyBox and the historical eMMC prefix.
Captured inputs are local qualification material, not a published firmware
release or a full recovery backup. Existing output is refused. Each build gets
fresh filesystem UUIDs and a new MBR disk ID; byte reproducibility is not claimed.

For a separate kernel experiment, `--manifest PATH` selects an alternative
input manifest with an explicit `kernel_release` and hash-pinned kernel/module
bundle. The bundle must contain that release only, including matching HID
modules; the userspace tar must not embed another module tree. Keep the default
manifest and accepted image as rollback. The conservative first-pass fragment
and build recipe are recorded under
[P44-K01](docs/vendor-runtime-smoke.md#first-conservative-kernel-experiment-p44-k01).
The [second-pass driver reduction](docs/vendor-runtime-smoke.md#second-targeted-kernel-reduction-p44-k02--2026-11-07)
layers `config/kernel-trim2.config` after the first fragment and uses its own
release/module bundle; the accepted first-pass image remains rollback.
The [final broad driver trim](docs/vendor-runtime-smoke.md#final-focused-driver-trim-p44-k03--2026-11-08)
adds `config/kernel-trim3.config` after both earlier fragments. It removes unused
RDMA/remote-NVMe, discrete storage-controller, SoC capture and joystick families;
USB storage/UAS, local NVMe, UVC, HDMI/input, IIO/ADCs and confinement remain.
Trim3 passed the bounded native boot/PSBT/diagnostic trial; trim2 remains rollback.
Broad driver trimming is complete for now, not production qualification.

Prototype SD builds now include a Linux-stage EntropyLab splash
(`scripts/rockos-splash`, `config/splash/`), staged only in RAM by the initramfs.
The existing logo is centered on black at 1024×600, with “EntropyLab” above
and a smaller application-version label below. `scripts/splash.py` composes the
lettering at image-build time using host-only Pillow and DejaVu Sans
(`python3-pil`, `fonts-dejavu-core` on Debian/Ubuntu); neither fonts nor Pillow
are installed on the appliance for this feature. The renderer accepts
validated RGB565/BGR565 or byte-aligned 32-bit true-color framebuffers; unavailable
or unsupported displays retain the console instead. Preparation stops the splash
and restores its VT before seatd/Cage starts. A 30-second runtime deadline and
bounded stop recovery prevent an indefinitely owned display. No application,
kernel, DTB or vendor-bootloader changes are required.
`logo.nologo=1` removes Linux penguins while retaining both boot consoles;
the earlier Hardkernel logo is unchanged. The operator accepted the original
logo-only splash appearance; the lettering revision has host-rendered visual
evidence, not a new physical HDMI acceptance. Boot-time optimization is deferred
to the next version.

Splash identity comes from the hash-pinned runtime archive, not the checkout's
current release configuration. The builder matches its application manifest,
packaged release metadata and measured HTML hash before drawing the label.
Release labels are `v1.0.0`; explicit `channel: edge` or `channel: commit`
metadata uses `source_commit` (a full pinned 40-hex Git ID), displayed as
`edge · c1037ba3a20d` or `commit · c1037ba3a20d`. Unknown channels and unpinned
commit names are rejected. This formatting does not implement edge acquisition
or establish source-to-artifact reproduction. The image manifest records the
full application identity, pixel digest, composer digest, font hashes and
Pillow version. Source URLs and full hashes belong in provenance details,
not the splash; short labels are identification, not authentication.

The image has a 128-MiB ext2 boot partition at 16 MiB and a 2-GiB ext4 root.
Only the inspected vendor firmware range from 32 KiB to 3 MiB is retained;
the old MBR, boot filesystem and eMMC root UUID are not copied. The initramfs
accepts only its new UUID on MMC partition 2 with card type `SD` (not eMMC),
mounts it `ro,noload`, loads the matching touchscreen modules/quirk and starts
the packaged PID 1.
There is no initramfs shell, network setup, filesystem repair or alternate root.
Vendor firmware fallback **before** our boot script remains unconstrained.

The completed image is 2,298,478,592 bytes (2.14 GiB), SHA-256
`bb29e13a44670f33c403aaf3ad2a4f5fc272d3d82a06e01d2671964c08338786`.
Its adjacent `.img.json` records layout, input hashes, boot-file hashes and
qualification limits. See [SD assembly evidence](docs/vendor-runtime-smoke.md#complete-development-sd-image--2026-10-30).

### Ethernet-assisted development image

`scripts/prepare-management-payload` stages ARM64 Dropbear and BusyBox from the
same authenticated Debian snapshot as the runtime. It accepts an explicit
Ed25519 **public** key, records package hashes/source metadata/licenses and
checks ELF dependency closure; it does not install host packages.
`scripts/build-sd-management` derives a separate development image by replacing
only the boot initramfs and its ext2 allocation metadata. It verifies that the
root filesystem, firmware prefix, kernel, DTB and boot scripts remain unchanged.
The source image's versioned splash remains included.

The RAM-only controller moves the sole, initially-down `eth0` into a private
network namespace. DHCP and key-only SSH run there, with private account-file
overlays and a private executable tmpfs; PID1's accounts, root read-only policy
and `/run` noexec policy are unchanged. DHCP DNS and default-route options are
ignored: use a client on the same IPv4 subnet. EntropyLab retains its existing
sandbox and network prohibition. This is **connected development with public
vectors only**, never whole-device offline certification or a production image.

Only exact SSH commands `status`, `camera`, `qualify`, `qualify-crash`, `qualify-power`,
`restart`, `stop` and `crash` are accepted. There is no shell, PTY, file-transfer, port-forwarding
or reboot API; command arguments are refused. Commands enter PID1's original
mount/network namespaces before invoking the shared observer or kiosk service
operations. Concurrent commands are refused, not queued; do not overlap them.
`qualify` observes for 30 seconds and **stops the kiosk** normally.
`qualify-crash` observes for 30 seconds, verifies live browser/process identities
and public runtime/payload canaries, then SIGKILLs the observed session main.
It passively checks dependency cleanup, signal result, process disappearance
and canary/path removal; failed service cleanup is an error even if files
disappeared. A rescue stop after a failed assessment cannot turn it into PASS.
All qualification commands leave the kiosk stopped; `restart` explicitly
starts a new session. The shorter `crash` command remains a service-lifecycle
probe, not the instrumented canary/process qualification. Neither crashes the
board or management service.

`camera` returns a bounded USB/V4L2 inventory without stopping the kiosk.
It reports USB VID/PID and printable manufacturer/product descriptors, plus
advertised formats, frame sizes and intervals for USB-backed capture nodes.
It does not read USB serial numbers, capture frames, select formats, load
drivers or grant the browser access. USB presence alone is not working-camera
evidence. Empty video lists, errors and truncation are reported explicitly;
continuous/stepwise size ranges include only labelled endpoint interval samples.
Limits are 32 USB devices, 8 video-node opens, 8 entries per enumeration and
a 64-KiB response. Device work has a five-second worker deadline; a stuck
kernel ioctl can outlive termination, so a separate worker lock prevents
additional device workers from accumulating. This command requires a newly
built diagnostic image; older installed management images do not gain it.

`qualify-power` is a **fixed 300-second public-canary hold**, not a power-cut
command. It streams boot identity, ordered sequence and remaining time only
after observing the live confined browser and all seven fixed public canaries.
Normal expiry, interruption or policy failure revokes the observation and
cleans up; a completed hold is always **FAIL**, never a physical-power PASS.
Lost output is failure and must not bypass cleanup. `status` additionally
reports the kernel `boot_id` and a fixed seven-path Boolean
`public_canary_present` map, never arbitrary file contents.

The host-side `scripts/capture-power` requires an independently verified
known-hosts file, authorized identity path and expected boot UUID. It fsyncs
bounded public records before showing a coordination gate; three ordered
samples, at most three seconds of conservative age and at least 120 seconds
remaining are required. Buffered/stale, wrong-boot or malformed evidence must
not authorize a cut. It neither actuates power nor infers physical success:
exit2 is INCONCLUSIVE, exit1 aborts. Optional terminal input `CUT` records only
an already-performed operator attestation. See the bounded deployment,
power-removal/back-power, unchanged-media and recovery protocol in
[native qualification evidence](docs/vendor-runtime-smoke.md).
Do not run this trial on the older accepted image or cut power from a delayed
chat cue; it requires a separately coordinated new-candidate session.

The server generates its host key only in guest RAM. On **every boot or service
restart**, verify its full fingerprint through a trusted local path. In this
development image, tap **End Session**: after kiosk cleanup, HDMI shows the
current management IPv4 address and full `SHA256:...` fingerprint. The page
persists until the next session or boot; no startup display delay is added.
It is local-only, not a new SSH command, and never interrupts an active kiosk.
Missing, stale or invalid management identity shows **UNAVAILABLE — DO NOT
CONNECT**, without a fingerprint. The page warns that this is connected
development for public test data, not an offline-certified device.

Compare that local fingerprint with the SSH client's entire fingerprint before
accepting its key, or verify a network-scanned public key before adding it to a
dedicated known-hosts file. The trusted local serial records remain available.
A DHCP lease, network prompt or `ssh-keyscan` result alone is not authentication.
Never disable host-key checking or accept an unverified replacement key. If
the local record is unavailable, remote access remains unverified.

Build flow (unprivileged; no media writes):

```sh
scripts/prepare-management-payload \
  --authorized-key "$HOME/.ssh/rockos-odroid-dev.pub" \
  --output /dev/shm/management-payload
TMPDIR=/dev/shm scripts/build-sd-management \
  --image /path/to/verified-development.img --sha256 "$SOURCE_SHA256" \
  --management-dir /dev/shm/management-payload \
  --output /dev/shm/management.img
scripts/qualify-management-vm \
  --image /dev/shm/management.img --sha256 "$MANAGEMENT_SHA256" \
  --output-dir artifacts/management-vm
```
The derivative installs the current splash service/drop-in policy while retaining
the source image's renderer and branded pixels. Splash startup is wanted but has
no Before/After relationship with preparation: synchronous handoff/cleanup stops
must not wait on reverse shutdown ordering. The handoff still completes before
seatd/Cage starts; failures are not hidden with asynchronous stops or longer
service stop timeouts.

The fixed `camera` command is also exercised over real SSH while the same
Chromium process remains running; QEMU's absent camera is reported honestly,
and argument/shell variants are refused. This does not test a physical camera.

The VM runner uses real SSH, pins the host key from its trusted serial pipe,
checks authentication/command denials and kiosk lifecycle operations, and invokes
the shared confinement observer in normal and forced-crash modes. It also stages
the actual packaged splash files and rejects a failed preparation-unit Result
independently of the
observer's stopped-state/path checks. Actual Linux VT text and virtio framebuffer
captures verify the management page, persistence, restart clearing and rejection
of missing/stale identity. After positive coverage, a VM-only no-op preparation
cleanup hook deliberately retains a public payload canary and paths:
`qualify-crash` must reject that state despite successful service results.
The fixture confirms the retained bytes independently and restores packaged
cleanup afterward. It uses a Debian VM kernel with headless Cage; it cannot
accept native HDMI/touch, power loss, secure RAM erasure or production offline
behavior. Keep the accepted normal SD image as
rollback and leave eMMC untouched. See the
[management evidence](docs/vendor-runtime-smoke.md#ethernet-development-management-p04-auto--2026-11-08).

### Guarded removable-SD flashing

The following identity was observed for the operator-authorized spare card;
it is not a universal device name. Re-identify it after reconnecting hardware.
Reader serial is not unique card identity. Disable automounters and do not
exchange media during the operation.

```sh
python3 scripts/flash-sd \
  --image artifacts/rockos-m1s-development-sd-20261031-browser-bind.img \
  --sha256 bb29e13a44670f33c403aaf3ad2a4f5fc272d3d82a06e01d2671964c08338786 \
  --device /dev/sdb --expected-size 15931539456 \
  --expected-serial 000000002961 --check
```

Check mode is the default and performs no writes. For the separately authorized
destructive operation, run the same command with `sudo python3` and replace
`--check` with `--write` in a local terminal. Enter the sudo password locally,
then type the exact device path at the confirmation prompt. No backup is made.
The tool rejects mounted/system/held devices, partitions, changed identity,
wrong hashes, symlinks and insufficient capacity; write mode obtains exclusive
access and flushes/compares every image byte by readback. Failure or interruption
may leave an incomplete card: do not boot it. Bytes beyond the image length are
not erased; this is not secure erasure.

Native SD root handoff, preparation, broker startup and Cage/display configuration
have passed. The fifth trial verified HDMI-A-1 mode-setting at 1024×600 with
session status 0, but intentionally did not launch the application. The new
application image corrects browser namespace policy incompatibilities reproduced
under systemd 257. Its packaged-image ARM64 VM smoke starts Chromium, verifies
read-only sysfs and browser confinement, and passes volatile-state cleanup.
The operator now reports native SD application startup, warning dismissal,
touch scrolling/control interaction, End Session, repeated cold starts and USB
keyboard hotplug passed. The PSBT upload picker opens; actual file import/export
has not been exercised. The stock release does not include the experimental
fork's on-screen keyboard. Full-workflow and production qualification remain open. P05's
external-preservation route is satisfied:
offline eMMC user-area backup, full byte comparison and both read-only
filesystem checks passed, and USB recovery access was exercised. This is not
a tested destructive restore or a full hardware clone. See
[backup coverage and restore procedure](docs/vendor-runtime-smoke.md#validated-emmc-user-area-backup-and-restore-scope).
No eMMC overwrite or fuse programming is authorized.

The **normal application image** above, not a display-only probe, passed this
basic native trial. EntropyLab remains byte-for-byte unchanged; raw browser logs
remain suppressed, with no SSH/login fallback. See
[native acceptance, reproduction and next gates](docs/vendor-runtime-smoke.md#native-sd-application-and-touch-acceptance--2026-10-31).

### Standalone qualification (development only)

The normal image above remains the accepted rollback. The qualification tools
do not flash cards or modify eMMC. Use public vectors only; neither a VM pass
nor a diagnostic report is production/offline certification.

```sh
scripts/qualify-sd-vm \
  --image artifacts/rockos-m1s-development-sd-20261031-browser-bind.img \
  --sha256 bb29e13a44670f33c403aaf3ad2a4f5fc272d3d82a06e01d2671964c08338786 \
  --output-dir artifacts/qualification-vm-new

TMPDIR=/dev/shm scripts/build-sd-qualification \
  --image artifacts/rockos-m1s-development-sd-20261031-browser-bind.img \
  --sha256 bb29e13a44670f33c403aaf3ad2a4f5fc272d3d82a06e01d2671964c08338786 \
  --output artifacts/rockos-m1s-qualification-new.img
```

Run unprivileged with new output paths. The VM command requires the retained
ARM64 kernel/modules and QEMU tools under `artifacts/standalone-smoke-*`;
it records exact fixture overrides and sanitized verdicts in its output directory.
The builder requires `debugfs`/`e2fsck`, the source's adjacent manifest and
about 2.3 GB temporary space plus a complete output image. `TMPDIR` may select
RAM-backed staging when sufficient memory is available; its path must contain
only letters, digits, `/`, `_`, `-` and `.`.

The diagnostic changes only boot-initramfs contents and ext2 allocation metadata.
It stages an observer in RAM, leaves the application/root/kernel/DTB unchanged,
and stops the session after 120 seconds or normal End Session. The service has
an independent 345-second fail-safe. A compact status/resource page is replayed
after compositor shutdown. Process timing is not visible-app readiness.

Rebuilt diagnostics also show bounded startup milestones: initramfs `/run` mount
and root-ready `/proc/uptime`, systemd userspace and service-main monotonic
timestamps, observer/browser-presence monotonic timestamps, and final-summary
kernel uptime. Missing measurements say `UNAVAILABLE`, never an invented zero.
The clocks are distinct; do not suspend during the trial. Service-main starts
are not compositor readiness, and browser presence is not the visible warning.
No application content, journal or page instrumentation is collected.
For a startup-only trial, leave the warning visible and let the default
120-second observer finish. Note approximate power-on-to-warning and, if practical,
power-on-to-final-summary times on the same stopwatch; photograph the final page.
No repeated PSBT exercise is needed. The latter external time minus the displayed
final kernel uptime gives only a rough pre-kernel estimate, including observation
error; the diagnostic itself does not measure firmware or power-on time.
See [startup attribution evidence](docs/vendor-runtime-smoke.md#bounded-startup-attribution-p15-boot-time--2026-11-08).

Native display/report, sustained workload and controlled power-loss acceptance
still require an operator trial. Do not overwrite the working card until that
trial is coordinated and the target is freshly identified.

For the fixed public PSBT workload, add `--public-psbt` to both commands and use
distinct output paths. The native diagnostic then observes for **300 seconds**,
with the same 345-second fail-safe; the VM still uses 30-second observation
windows for lifecycle checks. A guarded preparation hook creates only the pinned
187-byte `public.psbt` in the existing RAM-backed, read-only browser payload.
No application/launcher changes or transfer-media access are added. The default
idle diagnostic has no staged fixture.

In **PSBT → PSBT Editor → Upload .psbt File**, select
`/opt/rockos-session/public.psbt` inside the browser. Follow the
[public file-workload procedure and evidence limits](docs/vendor-runtime-smoke.md#ram-staged-public-psbt-workload-p15-psbt-02).

See the [acceptance matrix and evidence limits](docs/vendor-runtime-smoke.md#standalone-policyresource-qualification-preparation--2026-11-01).


V1 targets an air-gapped appliance with a minimal kernel (no Wi-Fi/BT code, Ethernet optional/disabled by default in production), SD boot and eMMC installation support, Waveshare HDMI/USB-touch display (+ upstream EntropyLab touchscreen keyboard PR), optional USB keyboard and USB UVC camera QR scanning, read-only system storage, volatile RAM-only session state, and the companion installation CLI ([docs/installer-cli.md](docs/installer-cli.md)). Vu8S and hardware-backed eMMC verified boot are deferred to Post-V1. See [decisions and open questions](PLAN.md#decisions-and-open-questions) for the full decision register.

No project license has been selected yet. Third-party source and binaries retain their own licenses; redistribution review is a release prerequisite.
