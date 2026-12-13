# LineageOS 23.2 for Redmi 13C / POCO C65 (gale / gust)

This device-tree port targets LineageOS 23.2, based on Android 16. It supports the `gale` platform used by the Redmi 13C and POCO C65, plus `gust` Redmi 13C NFC variants. NFC configurations include the `c3un` and `c3upg` SKUs.

## Android 16 build status

This branch was used with local fixes to build two signed Android 16 GApps ROMs on 13 December 2026. Both used the `lineage_gale` product and the `user` variant.

| ROM | Build | Device testing |
| --- | --- | --- |
| AxionOS 2.9 NOESIS | 1797180914 | Booted on Redmi 13C (`gale`). Google account setup timed out at “Checking info” on Wi-Fi and mobile data. |
| Lunaris 3.14 Community | 1797189765 | Build and OTA signature verified. Boot testing pending. |

Standalone LineageOS 23.2 and the `gust` variant still need build and device testing.

### Changes used for these builds

- The Beanpod Gatekeeper service needs the `hal_gatekeeper_default_exec` label in `sepolicy/vendor/file_contexts`. Without it, Gatekeeper failed to register and Android repeatedly restarted `system_server`.
- In `hardware/mediatek` at `68f9be72a32bca66e7c63d69e9739b18f13c8b48`, apply the [MediaTek patch](gale-mediatek.patch) from the Android source root with `git -C hardware/mediatek apply ../../device/xiaomi/gale/gale-mediatek.patch`. Keep the normal boot transition to `sys.usb.configfs=2`.
- The patch also supplies the MediaTek power, Bluetooth audio, ION and netdagent changes used in both builds. Run `python3 device/xiaomi/gale/fix-vendor-audio.py` from the Android source root with `patchelf` installed. The vendor copy of `libsink-mtk.so` needs `libaudioclient_shim.so` in its ELF dependencies and `libaudioclient_shim` in its Soong shared libraries.
- For Lunaris 16.2, set `WITH_GMS := true` and `PRODUCT_PRODUCT_PROPERTIES += ro.lunaris.maintainer=hannahthecutie` before inheriting the common phone configuration. The build used `lunch lineage_gale-bp4a-user` and `m bacon`.

## Platform dependencies

The LineageOS-hosted dependencies are pinned to `lineage-23.2`. The kernel-prebuilt and proprietary vendor forks only publish `lineage-24.0`; `local_manifests/gale.xml` pins those repositories to their actual GitHub owner and available branch. The kernel manifest builds from Android 15 common 6.6 sources, matching the 6.6 artifacts expected by this tree.

The ZRAM configuration uses the legacy init setup because AOSP documents `mmd` as Android 17 and newer. The Android 16 tree restores the prior `init.zram.rc` and 40% ZRAM fstab configuration.

## Kernel and vendor inputs

The forked kernel repos provide the kernel build sources and manifest:

- [Kernel manifest](https://github.com/hannahthecutie/android_kernel_xiaomi_gale_manifest/tree/lineage-24.0) pins the Android 15 common 6.6 tree and the MediaTek module repos.
- [Kernel modules](https://github.com/hannahthecutie/android_kernel_xiaomi_gale-modules/tree/lineage-24.0) provides `build_mgk_64_k66.sh`; the manifest links this script into the kernel checkout.
- [MediaTek kernel modules](https://github.com/hannahthecutie/android_kernel_xiaomi_gale-mediatek_modules/tree/lineage-24.0) provides the vendor module sources.

The kernel-prebuilt repo contains only the four module-load lists; its `.gitignore` excludes the `Image.gz`, DTBs/DTBO, `.ko` modules, and UAPI archive required by `BoardConfig.mk`. The [6.6 TWRP device tree](https://github.com/hannahthecutie/recovery_device_xiaomi_gale-6.6/tree/twrp-12.1) has a `dtb.img` and recovery modules, but no ROM kernel image, DTBO, or UAPI archive. Those recovery files do not fill the ROM's kernel-prebuilt inputs.

Build the kernel separately from the forked manifest. In a Linux kernel-build environment:

```sh
repo init -u https://github.com/hannahthecutie/android_kernel_xiaomi_gale_manifest.git -b lineage-24.0
repo sync -c
./build_mgk_64_k66.sh
```

The script writes build outputs under `out/mgk_64_k66/dist`. Stage the expected kernel image, DTB/DTBO, modules, and UAPI header archive under `device/xiaomi/gale-kernels/6.6` before building the ROM. Copy `local_manifests/gale.xml` into the Android source checkout at `.repo/local_manifests/gale.xml` before running `repo sync`; it fetches your kernel-prebuilt fork and the [vendor fork](https://github.com/hannahthecutie/proprietary_vendor_xiaomi_gale/tree/lineage-24.0) into the paths used by this tree. The vendor Android 15 fingerprint describes the firmware blobs and is retained for that reason.

In the LineageOS 23.2 source checkout, build the ROM:

```sh
source build/envsetup.sh
breakfast gale
mka bacon
```

## Device

| Item | Specification |
| --- | --- |
| SoC | MediaTek Helio G85 (MT6768) |
| CPU | 2x Cortex-A75 + 6x Cortex-A55 |
| GPU | Mali-G52 MC2 |
| Display | 720 x 1600, 90 Hz |
| RAM | 4 / 6 / 8 GB |
| Storage | 128 / 256 GB eMMC 5.1 |
| Shipped Android | Android 13 |
