#!/usr/bin/env bash
set -euo pipefail
: "${R7T_HANDOFF_ROOT:?Source restored env.sh first}"
: "${R7T_BUILD_ROOT:?}"
: "${R7T_SOURCE_ARTIFACTS_ROOT:?}"
: "${R7T_GCC_ROOT:?}"
test "$(uname -m)" = x86_64
export JAVA_HOME="$R7T_BUILD_ROOT/toolchain/jdk8"
export PATH="$R7T_BUILD_ROOT/toolchain/python2-bin:$JAVA_HOME/bin:$R7T_BUILD_ROOT/bin:/usr/bin:/bin"
for tool in python3 make cc git patch tar gzip zip unzip readelf ar rsync curl; do command -v "$tool" >/dev/null; done
python3 -c 'import tarfile; assert hasattr(tarfile,"data_filter")'
export LD_LIBRARY_PATH="$R7T_BUILD_ROOT/toolchain/host-abi5"
export R7T_HOST_PYTHON="$R7T_SOURCE_ARTIFACTS_ROOT/python2-compat.sh"
export TARGET_TOOLS_PREFIX="$R7T_GCC_ROOT/bin/aarch64-linux-android-"
export OUT_DIR="$R7T_BUILD_ROOT/out-full"
"$JAVA_HOME/bin/java" -version
"$R7T_GCC_ROOT/bin/aarch64-linux-android-gcc" --version | head -n 1
"$R7T_HOST_PYTHON" -c 'import zlib,sys; assert sys.version_info[:2]==(2,7); print(sys.version)'
bash "$R7T_SOURCE_ARTIFACTS_ROOT/bison-compat.sh" --version | head -n 1
bash "$R7T_SOURCE_ARTIFACTS_ROOT/clang-compat.sh" --version | head -n 1
cd "$R7T_BUILD_ROOT"
set +u
source build/envsetup.sh
lunch cm_R7t-userdebug
test "$(get_build_var POLICYVERS)" = 30
test "$(get_build_var TARGET_PREBUILT_KERNEL)" = device/oppo/R7t/prebuilt/kernel-xperms-packed
printf '%s\n' 'Host preflight passed; no device command was issued.'
