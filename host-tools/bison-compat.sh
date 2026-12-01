#!/usr/bin/env bash
set -euo pipefail
r7t_root=${R7T_BUILD_ROOT:-$HOME/oppo-r7t-cm13-probe}
r7t_host_gcc="$r7t_root/prebuilts/gcc/linux-x86/host/x86_64-linux-glibc2.15-4.8"
r7t_loader="$r7t_host_gcc/sysroot/usr/lib32/ld-linux.so.2"
r7t_libraries="$r7t_host_gcc/x86_64-linux/lib32:$r7t_host_gcc/sysroot/usr/lib32"
r7t_bison="$r7t_root/prebuilts/misc/linux-x86/bison/bison"
test -f "$r7t_loader"
test -f "$r7t_bison"
exec "$r7t_loader" --library-path "$r7t_libraries" "$r7t_bison" "$@"
