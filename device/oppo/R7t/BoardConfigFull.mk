# Proposed complete-product scope. Include only when TARGET_PRODUCT=cm_R7t.
# Applied to the full product; providers and runtime compatibility still require verification.
USE_CAMERA_STUB := false
USE_OPENGL_RENDERER := true
BOARD_USES_MTK_AUDIO := true
BOARD_HAVE_BLUETOOTH := true
BOARD_HAVE_BLUETOOTH_MTK := true
BOARD_BLUETOOTH_DOES_NOT_USE_RFKILL := true
WPA_SUPPLICANT_VERSION := VER_0_8_X
BOARD_HOSTAPD_DRIVER := NL80211
BOARD_WPA_SUPPLICANT_DRIVER := NL80211
BOARD_HOSTAPD_PRIVATE_LIB := lib_driver_cmd_mt66xx
BOARD_WPA_SUPPLICANT_PRIVATE_LIB := lib_driver_cmd_mt66xx
WIFI_DRIVER_FW_PATH_PARAM := "/dev/wmtWifi"
WIFI_DRIVER_FW_PATH_STA := STA
WIFI_DRIVER_FW_PATH_AP := AP
WIFI_DRIVER_FW_PATH_P2P := P2P
# No automatic TARGET_LDPRELOAD, MT6630 chip claim, or legacy-symbol flag.
# Verify the actual CM13 consumers/providers before enabling these settings.

# Third stage: pair Android M policy30 with the SHA-locked old-ABI XPERMS kernel.
POLICYVERS := 30
TARGET_PREBUILT_KERNEL := $(LOCAL_PATH)/prebuilt/kernel-xperms-packed
