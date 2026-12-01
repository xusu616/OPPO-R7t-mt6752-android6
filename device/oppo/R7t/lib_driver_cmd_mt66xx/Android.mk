# This module is defined only by the WPA owner's explicit include below.
# Automatic Android.mk discovery must not capture unrelated global L_CFLAGS.
ifneq ($(R7T_MT66XX_WPA_OWNER),)
LOCAL_PATH := $(call my-dir)

include $(CLEAR_VARS)
LOCAL_MODULE := lib_driver_cmd_mt66xx
LOCAL_SHARED_LIBRARIES := libc libcutils
LOCAL_CFLAGS := $(R7T_MT66XX_WPA_CFLAGS) -DCONFIG_MTK_TURNKEY_WLAN
LOCAL_SRC_FILES := mediatek_driver_cmd_nl80211.c
LOCAL_C_INCLUDES := $(R7T_MT66XX_WPA_INCLUDES)
include $(BUILD_STATIC_LIBRARY)

LOCAL_PATH := $(R7T_MT66XX_WPA_OWNER)
endif
