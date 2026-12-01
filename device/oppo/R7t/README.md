# R7t CM13 adaptation work in progress

This tree is a build candidate, not a tested ROM. `r7t_ramdisk-eng` is a build-only probe.
`cm_R7t-userdebug` is the future full CM13 product and intentionally has no Jiayu vendor inheritance.

Donor: MediatekAndroidDevelopers/android_device_jiayu_s3_h560 at e744b938f15ea8f31a47e911e687b1211515e431.
The donor rootdir/sepolicy are retained as a CM13 starting point. C.01 init.project.rc
preserves R7t audio, calibration and OTG node permissions; CM12 init.mt6752.usb.rc supplies
the reviewed USB configuration. They require a CM13 init built-in audit; host build success
alone does not prove these services function.

Changes: R7t identity; measured 16 MiB boot/recovery, 2063597568-byte system; original
by-name aliases; no protect autoformat; no donor symlink creation into the existing by-name
aliases; no absent FRP mount; no donor MT6630 firmware or modem. The C.01 packed kernel is pinned by SHA256.

Final boot packing must use the project's repack-r7t-boot.py to retain C.01 header/MTK wrappers.
Do not flash a generic mkbootimg result from this tree. Runtime testing needs user confirmation.

Pending: validate all hardware init built-ins/imports; R7t blob groups and ELF dependencies;
compile/test full system; compare sepolicy against kernel capabilities; HAL runtime validation.

## 阶段五相机待测试变体

保持305项C.01原始输入，阶段四五项源码库选择不变；六项相机安装路径选用局部ABI候选，并增加两架构独立桥。只给sensorlistener/feature增加桥的局部DT_NEEDED。选择和固定输入记录见camera-library-selection.json；硬件/Binder/Android linker仍待测试。
