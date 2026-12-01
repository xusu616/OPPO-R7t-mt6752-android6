#!/usr/bin/env bash
# Build the already adapted frozen source; do not reapply historical base patches.
set -eo pipefail
: "${R7T_HANDOFF_ROOT:?Source restored env.sh}"
r7t_repo=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
r7t_logs=${R7T_LOG_DIR:?Set a new, empty log directory}
test ! -e "$r7t_logs"
mkdir -p "$r7t_logs"
python3 "$r7t_repo/scripts/verify-frozen.py" --root "$R7T_HANDOFF_ROOT" --cache "${R7T_CACHE:?Set the downloaded bundle directory}"
bash "$r7t_repo/scripts/preflight.sh" >"$r7t_logs/preflight.log" 2>&1
export JAVA_HOME="$R7T_BUILD_ROOT/toolchain/jdk8"
export PATH="$R7T_BUILD_ROOT/toolchain/python2-bin:$JAVA_HOME/bin:$R7T_BUILD_ROOT/bin:/usr/bin:/bin"
export LD_LIBRARY_PATH="$R7T_BUILD_ROOT/toolchain/host-abi5"
export R7T_HOST_PYTHON="$R7T_SOURCE_ARTIFACTS_ROOT/python2-compat.sh"
export TARGET_TOOLS_PREFIX="$R7T_GCC_ROOT/bin/aarch64-linux-android-"
export OUT_DIR="$R7T_BUILD_ROOT/out-full"
python3 "$R7T_SOURCE_ARTIFACTS_ROOT/build-r7t-kernel-headers.py" --report-dir "$r7t_logs/kernel-headers"
r7t_root=$R7T_BUILD_ROOT
r7t_artifacts=$R7T_SOURCE_ARTIFACTS_ROOT
# Maven settings/cache are build state. Keep frozen evidence and inputs immutable.
python3 - "$r7t_artifacts/maven-dependency-cache" "$r7t_logs" <<'PY'
import sys,shutil
from pathlib import Path
from xml.sax.saxutils import escape
source=Path(sys.argv[1]); logs=Path(sys.argv[2]); cache=logs/'maven-cache'
shutil.copytree(source,cache)
(logs/'maven-settings.xml').write_text('<settings xmlns="http://maven.apache.org/SETTINGS/1.0.0"><localRepository>'+escape(str(cache.resolve()))+'</localRepository><interactiveMode>false</interactiveMode></settings>\n')
PY
export PATH="$r7t_root/toolchain/apache-maven-3.9.9/bin:$PATH"
export MAVEN_ARGS="--offline --settings $r7t_logs/maven-settings.xml -B -ntp"
cd "$r7t_root"
source build/envsetup.sh
lunch cm_R7t-userdebug
set +e
make -j"${R7T_BUILD_JOBS:-2}" TARGET_TOOLS_PREFIX="$TARGET_TOOLS_PREFIX" \
 BISON="$r7t_artifacts/bison-compat.sh" CLANG="$r7t_artifacts/clang-compat.sh" \
 CLANG_CXX="$r7t_artifacts/clangxx-compat.sh" showcommands "${R7T_TARGET:-systemimage}" 2>&1 | tee "$r7t_logs/make.log"
r7t_status=${PIPESTATUS[0]}
printf '%s\n' "$r7t_status" >"$r7t_logs/make.exitcode"
exit "$r7t_status"
