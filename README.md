# RockOS ODROID

Offline EntropyLab appliance development for ODROID-M1S Lite 2GB (RK3566).

**Status:** vendor Ubuntu/eMMC baseline and dedicated SSH access work. EntropyLab v1.0.0 runs on the actual board using a development Firefox/Xorg session. The selected Waveshare HDMI/USB-touch display has physical acceptance, including persistent touch after reboot. Chromium is the preferred candidate after bounded functional, physical and confinement qualification. The pinned Debian ARM64 runtime passes QEMU checks, native HDMI/chooser/confinement/session-lifecycle smoke and the exact-stack physical input checklist. Operator noted possible slight input lag after USB hotplug; performance acceptance remains open. Independent RockOS SD boot and production OS acceptance remain open. Vu8S is deferred. This repository is not a production image. Never use real wallet secrets on the network-connected development board.

Standalone development and production-candidate userspace profiles now build
with explicit startup and filesystem policy. These remain separate from the
qualified host-launched runtime: native standalone boot, lifecycle and
whole-appliance offline/persistence acceptance are still required.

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
  --output artifacts/standalone-development-20261030-bpf.tar
scripts/build-debian-runtime build \
  --profile standalone-production \
  --html artifacts/entropylab/v1.0.0/entropylab.html \
  --output artifacts/standalone-production-20261030-bpf.tar
```

Both profiles package a locked kiosk account, static startup/broker/session
units, explicit init/udev/module/display/BPF dependencies, read-only-root
preflight and bounded volatile mounts. Development retains a RAM-only journal;
production disables journal storage. Neither provides a login, SSH service,
host networking setup or removable-media interface. Profile names do not
certify production safety.

The manifest records installed policy hashes, masked/enabled units and the
external boot inputs still required: coherent kernel/modules, DTB/firmware,
bootloader, image-specific initramfs and fresh filesystem identifiers.
See [standalone startup](docs/development-launcher.md#standalone-debian-startup)
for policy and native acceptance gates. Do not extract these over the working
Ubuntu installation or flash the tar as a disk image.


Development uses the existing eMMC Ubuntu installation as a reference. Independent SD boot remains a development/recovery deliverable; the preferred production direction is eMMC with hardware-backed verified boot, conditional on exact-board feasibility and recovery qualification. Target the selected HDMI/USB-touch display, separate system and transfer media, minimal userspace, a sandboxed local browser, read-only system storage, volatile session state, and disabled networking. Vu8S support is deferred. Kernel minimization follows working application and boot acceptance, not vice versa. See [decisions and open questions](PLAN.md#decisions-and-open-questions) for the agreed direction, unresolved choices and evidence required to close them.

No project license has been selected yet. Third-party source and binaries retain their own licenses; redistribution review is a release prerequisite.
