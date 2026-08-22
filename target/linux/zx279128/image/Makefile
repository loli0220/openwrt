# SPDX-License-Identifier: GPL-2.0-only
include $(TOPDIR)/rules.mk
include $(INCLUDE_DIR)/image.mk

define Build/zte-header
	python3 $(TOPDIR)/scripts/mkztefw.py \
		-k $(IMAGE_KERNEL) \
		-r $@ \
		-m "$(DEVICE_MODEL) V1.0.0" \
		-o $@.new
	mv $@.new $@
endef

define Device/Default
  PROFILES = Generic $$(DEVICE_NAME)
  DEVICE_DTS = $$(SOC)-zte-$$(subst _,-,$$(DEVICE_NAME))
  DEVICE_DTS_DIR := $$(DTS_DIR)
  KERNEL_NAME := zImage
  KERNEL := kernel-bin | append-dtb | uImage none
  KERNEL_INITRAMFS := kernel-bin | append-dtb | uImage none
  KERNEL_INITRAMFS_SUFFIX := -initramfs.uImage
  IMAGES := sysupgrade.bin factory.bin
  IMAGE/sysupgrade.bin := append-rootfs | pad-rootfs | append-metadata
  IMAGE/factory.bin := append-rootfs | pad-rootfs | zte-header
endef

define Device/zte_zxhne2631
  SOC := zx279128s
  DEVICE_VENDOR := ZTE
  DEVICE_MODEL := ZXHN E2631
  DEVICE_PACKAGES := kmod-mt7915e mt7916-firmware wpad-basic-mbedtls kmod-usb3 kmod-usb-dwc3
  SUPPORTED_DEVICES := zte,zxhne2631
endef
TARGET_DEVICES += zte_zxhne2631

$(eval $(call BuildImage))
