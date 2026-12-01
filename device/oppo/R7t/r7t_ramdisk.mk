# Build-only product: this is NOT a complete Android ROM.
$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit.mk)
$(call inherit-product, device/oppo/R7t/device.mk)
PRODUCT_NAME := r7t_ramdisk
PRODUCT_DEVICE := R7t
PRODUCT_BRAND := OPPO
PRODUCT_MODEL := OPPO R7
PRODUCT_MANUFACTURER := OPPO
PRODUCT_PACKAGES += init init.environ.rc adbd healthd sepolicy file_contexts property_contexts service_contexts selinux_version
PRODUCT_COPY_FILES += \
    vendor/cm/prebuilt/common/etc/init.local.rc:root/init.cm.rc \
    system/core/rootdir/init.usb.rc:root/init.usb.rc \
    system/core/rootdir/init.usb.configfs.rc:root/init.usb.configfs.rc \
    system/core/rootdir/init.zygote64_32.rc:root/init.zygote64_32.rc \
    system/core/rootdir/ueventd.rc:root/ueventd.rc
