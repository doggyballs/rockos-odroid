# RockOS ODROID

RockOS is a minimal Linux operating system that runs EntropyLab on an air-gapped Hardkernel ODROID-M1S Lite single-board computer. It turns fixed low-cost hardware into a dedicated offline appliance for Bitcoin entropy generation, key derivation, address inspection, and PSBT verification.

The system boots from either a microSD card or the onboard 32 GB eMMC into a locked-down Wayland display server and a sandboxed Chromium kiosk. Development is at the V1 release candidate stage on physical ODROID-M1S Lite hardware. Do not use development builds with real wallet secrets.

## Hardware target

- Hardkernel ODROID-M1S Lite with a Rockchip RK3566 processor, 2 GB LPDDR4 RAM, and 32 GB onboard eMMC storage.
- Waveshare 7inch HDMI LCD C display at 1024x600 resolution with a Waveshare WS170120 USB capacitive touch controller, USB ID `0eef:0005`.
- Optional USB keyboard for text input alongside the touchscreen keyboard.
- Optional USB UVC camera, such as the Waveshare OV5640 USB Camera B with USB ID `1bcf:c001`, for scanning QR codes.

## How it works with EntropyLab

EntropyLab distributes its application as a single self-contained `entropylab.html` file with embedded WebAssembly and JavaScript. RockOS treats that upstream file as immutable.

1. The build scripts or the `scripts/rockos-install` utility download a pinned EntropyLab release or commit and check its SHA-256 hash and detached GnuPG signature.
2. RockOS packages the unmodified `entropylab.html` file into the root filesystem alongside a separate `/etc/rockos/entropylab.sha256` manifest. RockOS never patches or modifies the application, and it never injects scripts or styles.
3. During boot, the Linux initramfs displays the EntropyLab splash screen and the packaged version or commit identifier, then mounts the ext4 root filesystem read-only.
4. Before the display session starts, `rockos-kiosk-prepare.service` hashes `/usr/share/rockos/entropylab/current/entropylab.html` and compares it to `/etc/rockos/entropylab.sha256`. If the digest does not match, startup stops and does not launch the browser.
5. When verification passes, the unprivileged `rockos` user starts the Cage Wayland compositor and opens the local `entropylab.html` file in Chromium with the `?osk=1` on-screen keyboard parameter enabled.

## Benefits of this air-gapped architecture

- **No wireless hardware or radio drivers.** The ODROID-M1S Lite board has no Wi-Fi or Bluetooth chips. The RockOS `5.10.198-rockos-trim3` kernel compiles with `CONFIG_WLAN=n`, `CONFIG_WIRELESS=n`, `CONFIG_BT=n`, and `CONFIG_RFKILL=n`, and removes unused storage, media capture, joystick, and network drivers.
- **No network access in production.** Production images disable Ethernet and ship without SSH servers, network daemons, login shells, or user credentials. The Chromium kiosk runs inside an unshared network namespace that contains only the local loopback interface.
- **Read-only system storage.** The initramfs verifies the partition UUID on the active microSD or onboard eMMC device and mounts the root filesystem with `ro,noload`. Application activity cannot modify the operating system or the packaged `entropylab.html` file.
- **RAM-only session state.** The browser profile, cache, downloads, and temporary directories live on bounded `tmpfs` mounts in RAM. Swap and core dumps are disabled, and `systemd-journald` sets `Storage=none` in production. Tapping End Session or removing power clears runtime state without writing session files to non-volatile storage.
- **Optical air-gap transfers.** The appliance reads inputs such as unsigned PSBTs by scanning QR codes through an optional USB UVC camera and exports outputs by displaying QR codes on the Waveshare display. You do not need to move USB flash drives between an online computer and the offline appliance.

## Getting started

Use `scripts/rockos-install` on a Linux workstation with Python 3.11 or newer to inspect releases, verify hashes and signatures, customize the packaged EntropyLab version, and flash media.

### 1. Inspect and verify a RockOS image

Run the interactive wizard or list configured pins and available upstream EntropyLab releases:

```sh
scripts/rockos-install
scripts/rockos-install list --remote
```

Verify a downloaded or locally built RockOS image before flashing:

```sh
scripts/rockos-install verify \
  --image artifacts/v1-rc1-20261129/rockos-m1s-production-v1-rc1-20261129.img \
  --advanced
```

The `--advanced` flag prints every expected digest, GnuPG key fingerprint, trust boundary note, and standalone `sha256sum` and `gpg` commands you can run on your own.

### 2. Prepare an image with a specific EntropyLab version

To test the latest upstream `rock` branch commit, a specific commit hash, or your own locally built `entropylab.html` file, repack an existing verified RockOS base image without rebuilding the operating system:

```sh
# Latest commit from the upstream rock branch
scripts/rockos-install prepare \
  --base-image artifacts/v1-rc1-20261129/rockos-m1s-production-v1-rc1-20261129.img \
  --edge \
  --output artifacts/rockos-m1s-edge.img

# Specific immutable commit SHA
scripts/rockos-install prepare \
  --base-image artifacts/v1-rc1-20261129/rockos-m1s-production-v1-rc1-20261129.img \
  --commit 0e8c0297 \
  --output artifacts/rockos-m1s-commit.img

# Local entropylab.html build
scripts/rockos-install prepare \
  --base-image artifacts/v1-rc1-20261129/rockos-m1s-production-v1-rc1-20261129.img \
  --html /path/to/entropylab.html \
  --output artifacts/rockos-m1s-local.img
```

The repacker leaves the bootloader, partition table, kernel, and `/boot` partition untouched. It updates only the application payload in partition 2 with `debugfs`, runs `e2fsck -fn`, and writes a `.img.json` manifest and `.img.sha256` file.

### 3. Flash a microSD card

Insert a microSD card into your workstation, list candidate removable USB block devices, run a read-only preflight check, and flash with full byte-for-byte readback verification:

```sh
scripts/rockos-install devices

# Dry-run preflight check
scripts/rockos-install flash \
  --image artifacts/v1-rc1-20261129/rockos-m1s-production-v1-rc1-20261129.img \
  --device /dev/sdX

# Destructive write with full readback check
sudo scripts/rockos-install flash \
  --image artifacts/v1-rc1-20261129/rockos-m1s-production-v1-rc1-20261129.img \
  --device /dev/sdX \
  --write
```

Insert the microSD card into the ODROID-M1S Lite. Connect the Waveshare display and the USB touch cable, then apply power. The board boots from microSD ahead of onboard eMMC.

### 4. Install to onboard eMMC

The same RockOS image boots from either microSD or onboard eMMC. You can install to the 32 GB onboard eMMC in two ways:

```sh
# Boot the ODROID-M1S Lite eMMC-to-UMS recovery microSD card and flash over USB-OTG
sudo scripts/rockos-install emmc \
  --method ums \
  --image artifacts/v1-rc1-20261129/rockos-m1s-production-v1-rc1-20261129.img \
  --device /dev/sdX \
  --write

# Stream over Ethernet while booted from a RockOS development microSD card
scripts/rockos-install emmc \
  --method ethernet \
  --image artifacts/v1-rc1-20261129/rockos-m1s-production-v1-rc1-20261129.img \
  --host 192.168.1.252 \
  --write \
  --confirm-emmc-wipe
```

After the write and readback check finish, power off the board and remove the microSD card. Power on the board to boot RockOS from onboard eMMC. See [docs/emmc-install.md](docs/emmc-install.md) for backup and recovery details.

### 5. Build an image from source

To build a RockOS image on an Ubuntu 24.04 workstation with `mmdebstrap`, `qemu-user-static`, `arch-test`, `e2fsprogs`, and `python3-pil`:

```sh
# 1. Fetch and verify the pinned upstream EntropyLab HTML artifact
python3 scripts/fetch_entropylab.py --gpg required

# 2. Build the pinned Debian trixie ARM64 userspace archive
scripts/build-debian-runtime build \
  --profile standalone-production \
  --html artifacts/entropylab/v1.0.0/entropylab.html \
  --output artifacts/standalone-production.tar

# 3. Assemble the bootable microSD and onboard eMMC disk image
fakeroot -- python3 scripts/build-sd-image \
  --manifest config/sd-inputs-production-v1.json \
  --inputs artifacts/sd-inputs-production-v1 \
  --output artifacts/rockos-m1s-production.img

# 4. Run static and ARM64 QEMU air-gap verification
scripts/verify-production-image \
  --image artifacts/rockos-m1s-production.img \
  --boot-vm
```

For local iteration over a trusted home LAN, pass `--profile standalone-development` when building the runtime and attach an authorized SSH key with `scripts/prepare-management-payload --dev-shell` and `scripts/build-sd-management`. You can then push script or HTML updates over Ethernet with `scripts/rockos-dev-sync` without swapping microSD cards.

## Documentation

- [Development plan and V1 roadmap](PLAN.md)
- [Companion installation CLI reference](docs/installer-cli.md)
- [eMMC installation and recovery guide](docs/emmc-install.md)
- [Application provenance contract](docs/application-provenance.md)
- [Release verification workflow](docs/release-verification.md)
- [Waveshare 7inch HDMI LCD C display and touch setup](docs/hdmi-display.md)
- [Standalone startup and development launcher](docs/development-launcher.md)
- [Hardware trials and qualification log](docs/vendor-runtime-smoke.md)
