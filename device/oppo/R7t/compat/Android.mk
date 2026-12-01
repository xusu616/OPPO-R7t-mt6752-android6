LOCAL_PATH := $(call my-dir)
ifeq ($(TARGET_PRODUCT),cm_R7t)
include $(call all-named-subdir-makefiles, asec_helper)
endif
