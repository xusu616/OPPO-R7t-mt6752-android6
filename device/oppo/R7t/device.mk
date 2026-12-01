LOCAL_PATH := device/oppo/R7t
TARGET_OTA_ASSERT_DEVICE := R7,R7t
PRODUCT_AAPT_CONFIG := normal xhdpi xxhdpi
PRODUCT_AAPT_PREF_CONFIG := xxhdpi
PRODUCT_DEFAULT_PROPERTY_OVERRIDES += \
    ro.zygote=zygote64_32 \
    ro.adb.secure=1 \
    persist.sys.usb.config=mtp,adb

# Native WLAN/P2P services declared by the R7t init configuration.
PRODUCT_PACKAGES += wpa_supplicant
PRODUCT_COPY_FILES += $(LOCAL_PATH)/rootdir/enableswap.sh:root/enableswap.sh
PRODUCT_COPY_FILES += $(LOCAL_PATH)/rootdir/factory_init.project.rc:root/factory_init.project.rc
PRODUCT_COPY_FILES += $(LOCAL_PATH)/rootdir/factory_init.rc:root/factory_init.rc
PRODUCT_COPY_FILES += $(LOCAL_PATH)/rootdir/fstab.mt6752:root/fstab.mt6752
PRODUCT_COPY_FILES += $(LOCAL_PATH)/rootdir/init.aee.rc:root/init.aee.rc
PRODUCT_COPY_FILES += $(LOCAL_PATH)/rootdir/init.modem.rc:root/init.modem.rc
PRODUCT_COPY_FILES += $(LOCAL_PATH)/rootdir/init.mt6752.rc:root/init.mt6752.rc
PRODUCT_COPY_FILES += $(LOCAL_PATH)/rootdir/init.mt6752.usb.rc:root/init.mt6752.usb.rc
PRODUCT_COPY_FILES += $(LOCAL_PATH)/rootdir/init.performance.rc:root/init.performance.rc
PRODUCT_COPY_FILES += $(LOCAL_PATH)/rootdir/init.project.rc:root/init.project.rc
PRODUCT_COPY_FILES += $(LOCAL_PATH)/rootdir/init.rc:root/init.rc
PRODUCT_COPY_FILES += $(LOCAL_PATH)/rootdir/init.ssd.rc:root/init.ssd.rc
PRODUCT_COPY_FILES += $(LOCAL_PATH)/rootdir/init.xlog.rc:root/init.xlog.rc
PRODUCT_COPY_FILES += $(LOCAL_PATH)/rootdir/meta_init.modem.rc:root/meta_init.modem.rc
PRODUCT_COPY_FILES += $(LOCAL_PATH)/rootdir/meta_init.project.rc:root/meta_init.project.rc
PRODUCT_COPY_FILES += $(LOCAL_PATH)/rootdir/meta_init.rc:root/meta_init.rc
PRODUCT_COPY_FILES += $(LOCAL_PATH)/rootdir/ueventd.mt6752.rc:root/ueventd.mt6752.rc

# Native mknod applet for preserved MTK post-fs actions.
PRODUCT_PACKAGES += toybox
