# 在新机器恢复并继续工作

本入口恢复 2026-12-01 build5 已适配源树、工具链、内核源与配置、原锁定来源和研究证据。它不要求原用户名或原磁盘路径，不执行 ADB、重启或刷写。全产品静态审计尚未通过；恢复成功不能替代 ROM 验收。

## 获取交接包

克隆本仓库，然后从任一平台的 `handoff-2026.12.01` Release 下载 `manifests/BUNDLES.json` 列出的全部分块及 `.tree.json`。GitHub 是全部大附件的主存储；GitLab 保留已上传的包，其余链接指向 GitHub 同名文件，因此不是完整二进制独立镜像。原阶段包与历史 boot/sparse system 在 `host-builds-2026.12.01`。

```bash
git clone https://github.com/xusu616/OPPO-R7t-mt6752-android6.git
cd OPPO-R7t-mt6752-android6
python3 scripts/restore-handoff.py --cache /path/to/release-downloads \
  --destination "$HOME/r7t-handoff" --download github
# 或 --download gitlab；也可以先自行下载所有文件，省略 --download。
source "$HOME/r7t-handoff/env.sh"
bash scripts/preflight.sh
```

下载模式分别使用已有 `gh` 或 `glab`。恢复依赖 Linux x86_64、Python3 的 `tarfile.data_filter`，建议 Python 3.12 或更新。目录放在 Linux 原生 ext4 等文件系统；WSL 请使用 `/home/...`，不在 `/mnt/c` 或 `/mnt/d` 展开。目标目录必须不存在，路径不含空格或单引号。校验失败保留诊断和已解出的新目录，不覆盖原项目。

程序先核对每个分块的大小/SHA 和拼接后的完整归档 SHA，再安全展开，逐一核对 regular file SHA、权限和符号链接。无需额外拼接出一份大 tar。`.tree.json` 随 Release 保存，其身份由仓库 manifest 锁定。

## 环境与目录

建议留出至少 70 GiB Linux 空间，其中源码、环境、证据约十余 GiB，全产品输出历史约 36 GiB；下载分块另占空间。2 个构建线程可控制内存峰值，历史主机为 32 GiB 内存。高并发不是本项目的默认值。

```text
r7t-handoff/
  platform/          最终已适配 CM13 源码、device/oppo/R7t、vendor/oppo/R7t
  artifacts/         当前脚本、原锁定归档、补丁与版本化历史证据
  kernel/src/        完整固定 15011 源码及 XPERMS 回补
  kernel/out/.config 固定配置，完整内核输出可重建
  kernel-toolchain/  固定 GCC4.9 与 bc
  env.sh             恢复器生成的可搬路径
```

离线包带 Temurin JDK 8.0.514+1、GCC4.9、CPython2.7.5、真实 32 位 loader、ncurses/tinfo ABI5、Maven3.9.9 及缓存。系统仍需 GNU make、C 编译器、git、patch、tar/gzip、zip/unzip、rsync、curl、binutils/readelf/ar。Arch 可使用 `pacman`，不需要 yay/paru；其他 Linux 用各自包管理器。编译内核的主机 C 工具仍来自系统，不声称整个宿主 OS 是 bit-for-bit 冻结镜像。

291 份原平台归档保留在 `artifacts` 锁定相对路径下，可满足旧消费者的压缩 SHA 检查。新的冻结源树作为主入口。原始来源的重新应用及历史脚本留作研究，不要求接手者先重跑全部旧适配器。

## 验证与构建

先核对完整冻结文件，再验证完整内核输入：

```bash
export R7T_CACHE=/path/to/release-downloads
python3 scripts/verify-frozen.py --root "$R7T_HANDOFF_ROOT" --cache "$R7T_CACHE"
python3 "$R7T_SOURCE_ARTIFACTS_ROOT/build-r7t-kernel-headers.py" \
  --verify-inputs-only --report-dir "$HOME/r7t-kernel-input-check"
```

产品必须选中 `cm_R7t-userdebug`、policy30 与 `kernel-xperms-packed`。固定 prebuilt kernel SHA 为 `3051a7565afccaa84fb8d1055aa309d0b1b644beba1d6c74ff1137a4f78a780e`，配置 SHA 为 `154d9d50786686fa44d22c54df69cbb8518fe16c7419813fc4ab368e71ffdfc0`。完整源码核验由原内核身份工具负责；没有 Git 元数据也可验证。

真实小模块 Make 示例：

```bash
mkdir "$HOME/r7t-libcutils-smoke"
R7T_ARTIFACTS_ROOT="$HOME/r7t-libcutils-smoke" R7T_MODULE_MODE=cutils \
  bash "$R7T_SOURCE_ARTIFACTS_ROOT/build-r7t-wifi-vpn.sh"
```

最终源树的全产品入口把源码准备与构建分开。它校验最终组合，导出真实 kernel headers，设置固定运行时，然后调用真实 Make：

```bash
export R7T_LOG_DIR="$HOME/r7t-systemimage-build-1" # 必须尚不存在
export R7T_BUILD_JOBS=2
bash scripts/build-final.sh
# 也可 R7T_TARGET=libcutils 使用同一最终入口做模块检查。
```

旧 `artifacts/build-r7t-systemimage.sh` 会再次运行基础 narrow 应用器，与 build4 后的 libui 配方冲突，不作为最终入口。新版没有跳过来源 guard；它改为核对已完成组合的完整文件清单。编辑源码后应独立审阅并保存新的清单与差异，不能把未经审阅 SHA 自动加入通过表。

新的 `system.img` 必须重做结构、容量、ELF、跨 ABI 和 kernel/policy 审计。历史 ELF 审计脚本见 `artifacts/audit-cm13-installed-elf.py --help`，运行在实际新安装树并保留报告。`verify-r7t-xlog-build5.py` 等阶段复核器有原阶段绝对路径证据，不能当作任意新构建的现成验收；迁移这些证据引用时须重新核对输入身份。

## 本次验证与限制

确切验证结果见 [发布验收记录](VALIDATION.md)。新目录恢复、preflight、模块 Make 和全产品构建分别记录。发布未执行手机测试，未生成宣称可刷的最终 Recovery ZIP。失败时保留 Make 日志、exitcode 和源身份；不要将编译成功或 0 缺库当作整机兼容。
