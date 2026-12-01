#!/usr/bin/env bash
set -eo pipefail
r7t_root=${R7T_BUILD_ROOT:-$HOME/oppo-r7t-cm13-probe}
r7t_sources=${R7T_SOURCE_ARTIFACTS_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}
r7t_logs=${R7T_ARTIFACTS_ROOT:?Set a new stage output directory}
r7t_targets=(wpa_supplicant racoon mtpd)
if [ -n "${R7T_MODULE_MODE:-}" ]; then
    case "$R7T_MODULE_MODE" in
        all) r7t_targets=(wpa_supplicant racoon mtpd) ;;
        vpn) r7t_targets=(racoon mtpd) ;;
        txq) r7t_targets=(libnetutils) ;;
        txq32) r7t_targets=(libnetutils_32) ;;
        wpa) r7t_targets=(wpa_supplicant) ;;
        ramdisk) r7t_targets=(ramdisk) ;;
        ui) r7t_targets=(libui) ;;
        ui32) r7t_targets=(libui_32) ;;
        cutils) r7t_targets=(libcutils) ;;
        cutils32) r7t_targets=(libcutils_32) ;;
        *) printf '%s\n' 'Unsupported R7T_MODULE_MODE' >&2; exit 2 ;;
    esac
elif [ "${R7T_VPN_ONLY:-0}" = 1 ]; then
    r7t_targets=(racoon mtpd)
elif [ "${R7T_TXQ_ONLY:-0}" = 1 ]; then
    r7t_targets=(libnetutils)
elif [ "${R7T_TXQ_32_ONLY:-0}" = 1 ]; then
    r7t_targets=(libnetutils_32)
fi
cd "$r7t_root"
export JAVA_HOME="$r7t_root/toolchain/jdk8"
export PATH="$r7t_root/toolchain/python2-bin:$JAVA_HOME/bin:$r7t_root/bin:/usr/bin:/bin"
export LD_LIBRARY_PATH="$r7t_root/toolchain/host-abi5${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export R7T_HOST_PYTHON="$r7t_sources/python2-compat.sh"
export TARGET_TOOLS_PREFIX="${R7T_GCC_ROOT:-$HOME/r7t-kernel-work/gcc49}/bin/aarch64-linux-android-"
export OUT_DIR="$r7t_root/out-full"
source build/envsetup.sh
lunch cm_R7t-userdebug
if [ "$(get_build_var POLICYVERS)" != 30 ] || [ "$(get_build_var TARGET_PREBUILT_KERNEL)" != device/oppo/R7t/prebuilt/kernel-xperms-packed ]; then
    printf '%s\n' 'The selected CM13 kernel/policy pairing changed.' >&2
    exit 2
fi
printf 'Building real selected modules: %s\n' "${r7t_targets[*]}"
set +e
command make -j"${R7T_BUILD_JOBS:-2}" TARGET_TOOLS_PREFIX="$TARGET_TOOLS_PREFIX" \
    BISON="$r7t_sources/bison-compat.sh" CLANG="$r7t_sources/clang-compat.sh" \
    CLANG_CXX="$r7t_sources/clangxx-compat.sh" showcommands "${r7t_targets[@]}" \
    2>&1 | tee "$r7t_logs/modules-build.log"
r7t_status=${PIPESTATUS[0]}
set -e
printf '%s\n' "$r7t_status" > "$r7t_logs/modules-build.exitcode"
exit "$r7t_status"
