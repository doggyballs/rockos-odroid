# HDMI display baseline

## Selected hardware

Use the existing **Waveshare 7inch HDMI LCD (C)**: 7-inch IPS, native **1024×600**, capacitive touch. HDMI carries video; micro-USB carries touch data and power. The connected controller identifies as **WaveShare WS170120**, USB **0eef:0005**. Exact PCB revision is not recorded; USB bcdDevice is not a PCB revision. Manufacturer lists approximately 2.5 W at 5 V; use an adequate supply and a data-capable cable.

- [Purchased product](https://www.amazon.com/dp/B015E8EDYQ)
- [Manufacturer specifications, revisions and wiring](https://www.waveshare.com/wiki/7inch_HDMI_LCD_(C))

The user selected HDMI instead of further Vu8S/DSI work. Vu8S is deferred, not required for release. Preserve its historical failure evidence; do not infer a defective panel from the failed experiments.

## Confirmed development baseline

ODROID-M1S Lite 2GB, existing Ubuntu eMMC, vendor kernel `5.10.0-odroid-arm64`. Restoring the original HDMI `/boot/config.ini` worked without additional display-mode changes. The user confirmed EntropyLab looks good, external USB keyboard input works, and touch works after the temporary driver correction below. The upstream application remains unchanged. Full scrolling, mapping and on-screen-keyboard workflow acceptance is still pending. This is network-enabled development, not production security acceptance.

The original HDMI boot configuration is preserved at `/boot/config.ini.before-vu8s-20261026`. It was restored before this touch investigation. No additional boot-overlay change is required for USB touch. Raspberry Pi `config.txt` instructions do not apply to this board.

## Vendor touch-driver conflict

The vendor `dwav_usb_mt` module claims `0eef:0005` as an ODROID VU7. The kernel also excludes that ID from ordinary HID handling. Unloading the vendor driver alone is insufficient; reconnecting USB can reload it.

The validated temporary correction unloaded `dwav_usb_mt`, loaded `hid_multitouch`, and reloaded `usbhid` with `quirks=0x0eef:0x0005:0x40000000`. The flag is `HID_QUIRK_NO_IGNORE`, scoped to this USB ID. Live sysfs confirmed `hid-multitouch` ownership; Xorg/libinput recognized the replacement device; the user confirmed physical touch works.

Sources: [vendor ignore table](https://github.com/hardkernel/linux/blob/7a59ef8485ac89147ff19e27c845fc20b6149d97/drivers/hid/hid-quirks.c), [flag definition](https://github.com/hardkernel/linux/blob/7a59ef8485ac89147ff19e27c845fc20b6149d97/include/linux/hid.h), [matching WS170120 conflict report](https://discourse.coreelec.org/t/touchscreen-waveshare-7-hdmi-sku-13857/15038).

## Persistent configuration and verification

Installed board file: `/etc/modprobe.d/rockos-waveshare-touch.conf` (root-owned, mode 0644):

```conf
# Waveshare WS170120 (0eef:0005), not the vendor ODROID VU7 protocol.
blacklist dwav_usb_mt
options usbhid quirks=0x0eef:0x0005:0x40000000
```

Existing modprobe settings were inspected: no competing HID quirk or driver-blacklist settings were found. The previous initramfs was copied and byte-compared at `/var/backups/rockos-waveshare-touch/initrd.img-5.10.0-odroid-arm64`. `update-initramfs -u -k 5.10.0-odroid-arm64` succeeded. Its vendor `flash-kernel` hook also refreshed the installed DTBs and generated a boot script, reporting a backup of `boot.scr`. No new kernel package, custom DTB or application was installed.

After reboot, verify a new boot identity, eMMC root, `usbhid` USB binding, `hid-multitouch` HID binding, and Xorg input registration. Start the existing manual development launcher with `sudo rockos-dev start`; do not enable autostart as part of this change. Have the operator confirm physical touch after reboot before claiming end-to-end reboot acceptance.

2026-10-27 verification: reboot returned over SSH with a new boot identity, the same eMMC root and kernel. `lsusb -t` showed `usbhid`; sysfs HID driver resolved to `hid-multitouch`; `/sys/module/usbhid/parameters/quirks` contained the persistent override. `sudo rockos-dev start` succeeded, and `sudo rockos-dev status` confirmed all three services running and installed/runtime HTML matching the v1.0.0 pin. Xorg selected HDMI-1 at 1024×600 and registered WS170120 through libinput as a touchscreen. The user subsequently confirmed physical touch works after reboot. Full input/workflow acceptance remains separate; no boot autostart was enabled.

## Rollback

Remove only the newly installed configuration and regenerate the same kernel's initramfs, then reboot:

```sh
sudo rm /etc/modprobe.d/rockos-waveshare-touch.conf
sudo update-initramfs -u -k 5.10.0-odroid-arm64
sudo reboot
```

If regeneration fails, restore the preserved pre-change initramfs before rebooting. This rollback restores the old driver selection (and its nonworking Waveshare touch); it does not change the working HDMI configuration. Keep SSH available during development. The modprobe blacklist is specific to the selected appliance hardware and intentionally disables the vendor VU-family USB touch driver; reassess it before connecting a different touchscreen.
