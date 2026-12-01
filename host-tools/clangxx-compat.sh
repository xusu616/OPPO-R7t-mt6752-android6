#!/usr/bin/env bash
set -euo pipefail
r7t_root=${R7T_BUILD_ROOT:-$HOME/oppo-r7t-cm13-probe}
r7t_abi5="$r7t_root/toolchain/host-abi5"
r7t_compiler="$r7t_root/prebuilts/clang/linux-x86/host/3.6/bin/clang++"
test -f "$r7t_abi5/libncurses.so.5"
test -f "$r7t_abi5/libtinfo.so.5"
test -f "$r7t_compiler"
export LD_LIBRARY_PATH="$r7t_abi5${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
exec "$r7t_compiler" "$@"
