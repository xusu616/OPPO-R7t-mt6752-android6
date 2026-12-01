# Measured C.01 values. Basename lets the 64-bit mtkrild linker find lib64.
PRODUCT_PROPERTY_OVERRIDES += \
    rild.libpath=mtk-ril.so \
    rild.libargs=-d /dev/ttyC0
