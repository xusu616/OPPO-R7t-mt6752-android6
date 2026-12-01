#!/usr/bin/env bash
set -euo pipefail
r7t_root=${R7T_BUILD_ROOT:-$HOME/oppo-r7t-cm13-probe}
r7t_runtime="$r7t_root/prebuilts/python/linux-x86/2.7.5"
r7t_lib32="$r7t_root/prebuilts/gcc/linux-x86/host/x86_64-linux-glibc2.15-4.8/sysroot/usr/lib32"
r7t_extensions="$r7t_root/toolchain/python2-extra"
if [ ! -f "$r7t_extensions/zlib.so" ]; then
    printf '%s\n' 'Build the pinned private CPython2 zlib module with build-r7t-python2-zlib.py before running host tools.' >&2
    exit 2
fi
export PYTHONHOME="$r7t_runtime"
export PYTHONPATH="$r7t_extensions${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1
exec "$r7t_lib32/ld-linux.so.2" --library-path "$r7t_lib32" "$r7t_runtime/bin/python" "$@"
