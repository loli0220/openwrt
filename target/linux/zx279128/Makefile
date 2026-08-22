# SPDX-License-Identifier: GPL-2.0-only
include $(TOPDIR)/rules.mk

ARCH:=arm
BOARD:=zx279128
BOARDNAME:=ZTE ZX279128
FEATURES:=squashfs nand usb pci pcie gpio
CPU_TYPE:=cortex-a9
SUBTARGETS:=generic

KERNEL_PATCHVER:=6.12

define Target/Description
	Build firmware images for ZTE ZX279128/ZX279128S based devices (ARM Cortex-A9).
endef

include $(INCLUDE_DIR)/target.mk

DEFAULT_PACKAGES += \
	kmod-gpio-button-hotplug \
	kmod-leds-gpio \
	kmod-mt7915e \
	mt7916-firmware \
	wpad-basic-mbedtls \
	uboot-envtools

$(eval $(call BuildTarget))
