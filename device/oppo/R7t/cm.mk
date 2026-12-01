$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/full_base_telephony.mk)
$(call inherit-product, device/oppo/R7t/device.mk)
$(call inherit-product, vendor/cm/config/common_full_phone.mk)
PRODUCT_NAME := cm_R7t
PRODUCT_DEVICE := R7t
PRODUCT_BRAND := OPPO
PRODUCT_MODEL := OPPO R7
PRODUCT_MANUFACTURER := OPPO
PRODUCT_RELEASE_NAME := R7t
TARGET_SCREEN_WIDTH := 1080
TARGET_SCREEN_HEIGHT := 1920
TARGET_BOOTANIMATION_NAME := 1080
# Reviewed C.01 R7t blobs and the existing asec helper.
$(call inherit-product, vendor/oppo/R7t/R7t-vendor.mk)
$(call inherit-product, device/oppo/R7t/compat/components.mk)
