# Installing RockOS on ODROID-M1S Lite eMMC (M3)

RockOS uses a **single image architecture** for both SD boot and onboard eMMC:

- **U-Boot boot script (`boot.scr`):** uses Hardkernel U-Boot's `${devtype}` (`mmc`) and `${devnum}` variables, loading `/Image`, `/rk3566-odroid-m1s.dtb`, and `/initrd.img` from whichever MMC device booted.
- **Early boot (`config/sd/init`):** searches for the image's exact unique `root-uuid` on `/dev/mmcblk[0-9]p2`, validates `device/type` is `SD` or `MMC` (rejecting USB drives or unrelated partitions), checks `/newroot/etc/rockos/boot-root-uuid`, and mounts `/` read-only.
- **Pre-filesystem firmware (`32 KiB – 3 MiB`):** carries the exact proven Hardkernel M1S Lite SPL + U-Boot + ATF + OP-TEE region (`vendor-prefix.bin`), avoiding mixed or unverified boot firmware.

## Mandatory Escape Hatches (Before Any eMMC Write)

ODROID-M1S Lite BootROM searches **SD first, then eMMC**. Because a broken bootloader on eMMC can leave the board unbootable without SD recovery, keep these escape hatches ready before overwriting eMMC:

1. **Verified eMMC backup (`P05`):** `artifacts/emmc-backup/emmc-user-area.img` (SHA-256 `5c2151f70b94519c5d6d4932b7211bfcc514d6c6f838aa05111896e4d61c41c0`, 31,293,702,144 bytes).
2. **Recovery UMS SD card:** `artifacts/recovery-inputs/ODROID-M1S_EMMC2UMS.img` (previously proven to boot from SD and expose onboard eMMC as a USB mass-storage drive on the workstation, regardless of eMMC contents).
3. **Working bootable RockOS dev-shell SD card:** always test the target RockOS image on SD first before writing it to eMMC.
4. **PiKVM / Ethernet ready** for immediate boot visibility if needed.

## Method A (Recommended): Workstation Flash via USB UMS + `rockos-install`

Uses the exact same verified write + byte-for-byte readback flow as SD cards:

1. Power off the ODROID, insert the `ODROID-M1S_EMMC2UMS.img` recovery SD card, and connect the ODROID's USB-OTG port to your workstation.
2. Power on the ODROID; its 32 GB eMMC appears as a removable USB disk on the workstation.
3. Verify the target device and flash with `scripts/rockos-install`:
   ```sh
   sudo scripts/rockos-install devices
   sudo scripts/rockos-install flash \
     --image <path/to/rockos-image.img> \
     --device /dev/sdX \
     --advanced --write
   ```
4. Power off, remove the UMS SD card and USB-OTG cable, and power on to cold-boot RockOS directly from onboard eMMC.

## Method B: Direct On-Board Install When Booted From SD

When booted into RockOS from SD (`/dev/mmcblk1`), onboard eMMC is exposed as `/dev/mmcblk0`. Because the ODROID-M1S Lite has 2 GB RAM, stream the verified image directly over Ethernet SSH (`--image - --gzip --size <bytes>`) so no 2.3 GB file needs to sit in RAM:

```sh
# 1. Copy the installer to RAM tmpfs and run read-only preflight (--check)
ssh root@<odroid-ip> 'cat > /tmp/rockos-install-emmc && chmod 700 /tmp/rockos-install-emmc' < scripts/rockos-install-emmc
ssh root@<odroid-ip> \
  "python3 /tmp/rockos-install-emmc --image - --gzip --size <bytes> --sha256 <64-hex-sha256> --device /dev/mmcblk0 --check"

# 2. Stream gzip-compressed image to /dev/mmcblk0 with fsync + BLKFLSBUF + full byte-for-byte readback
gzip -1 -c <path/to/rockos-image.img> | ssh root@<odroid-ip> \
  "python3 /tmp/rockos-install-emmc --image - --gzip --size <bytes> --sha256 <64-hex-sha256> --device /dev/mmcblk0 --write --confirm-emmc-wipe"
```

`rockos-install-emmc` refuses to run unless the active `/` root is on `SD`, the target has `device/type == MMC` and zero mounted partitions, and the image SHA-256 matches both during streaming and on full readback after `BLKFLSBUF` (also reporting the `[32KiB..3MiB)` SPL/U-Boot prefix SHA-256). Local file mode (`--image /path/to/rockos-image.img`) is also supported when storage permits.

## Restoring the Ubuntu eMMC Baseline

Boot the `ODROID-M1S_EMMC2UMS.img` SD card to expose eMMC over USB, confirm the target device with `sudo scripts/rockos-install devices`, and restore `artifacts/emmc-backup/emmc-user-area.img` using `scripts/flash-sd --write` with SHA-256 `5c2151f70b94519c5d6d4932b7211bfcc514d6c6f838aa05111896e4d61c41c0`.
