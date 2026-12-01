# 发布验收记录

本页记录的最终恢复入口对应源码提交 `d7f606c4b3e2bfc1f62c08ccc708239ce067d3d7`。新增验收包为 `R7t-Handoff-Validation-20261201-v2.zip`（1,317,566 字节），SHA-256：`a3bf4719e4097a251dc946c709c05c0f2bbbebf502f2f9b7c7fd3c8d2325baa8`。不带 `-v2` 的初版保留用于追溯，不包含最终 Maven 隔离复测。

两个 Release 均已公开：`handoff-2026.12.01`（18项）与 `host-builds-2026.12.01`（7项）。GitHub 25项附件的服务端大小/digest与本地一致，且全部实际下载并重算SHA-256通过。GitLab本地保存14项也全部实际下载SHA通过；另外11项是指向同一GitHub资产的链接。GitLab全部25个公开入口的匿名HEAD重定向、HTTP200及最终大小检查通过，外链没有重复声称为第二份独立存储或第二次完整哈希。完整下载共39项、9,546,781,844字节。

逐文件证据：[完整下载SHA](evidence/publication-20261201/REMOTE-DOWNLOAD-VERIFICATION.json)、[公开链接检查](evidence/publication-20261201/PUBLIC-LINK-VERIFICATION.json)、[Release完整性](evidence/publication-20261201/PUBLICATION-STATE.json)、[资产真实位置](evidence/publication-20261201/RELEASE-ASSET-LOCATIONS.json)。网络曾出现EOF或提前截断，失败记录不计入通过；重新读取完整大小及SHA匹配后才保存成功记录。

2026-12-01：三个冻结 tar 的实际内容、SHA、权限和链接记录复核通过，共381,960个条目。14个分块/树清单文件约7.43GB。四份历史 ZIP 的完整CRC/SHA通过，历史boot/sparse system重新计算SHA通过。

完整凭据模式扫描无token、已知私有设备标识或私有路径命中。28个PEM头命中全部逐字节对照公共上游归档，包括3个原版CPython2.7.5负向SSL测试fixture。有限扫描不能证明所有个人内容不存在。

恢复器两项回归测试通过：保留相对链接原始文本和执行位，并拒绝目录逃逸/特殊文件。第一轮独立恢复发现Python3.14安全过滤规范化链接文本，已修复并重跑。新目录恢复全部381,960项身份通过。

Linux/WSL新目录的JDK8、Python2+zlib、Bison、Clang、GCC4.9运行通过；`lunch cm_R7t-userdebug`、policy30和选定prebuilt kernel通过。首版preflight漏传TARGET_TOOLS_PREFIX，虽返回0但打印默认AArch64 GCC缺失；修正显式前缀后重跑无该错误。完整内核源码48,819项、canonical SHA、3,643项header输入和2,713项递归Make/Kbuild输入核验通过。

真实ARM64 `libcutils`与ARM32 `libcutils_32`冷模块Make均通过：exitcode=0，实际编译R7tXlog.c并分别安装system/lib64与system/lib的libcutils.so。ARM64产物100312字节，SHA为`bfb60f0c27d36b84535e96b11b2aa54ced2922c26903882080714d63b680e601`；ARM32为67368字节，SHA为`cfdaab9556a25b1cd44b23f7527e3b3d93a20c21c6c1d4b078e4fec6bfedc087`。两侧两个xlog接口均为非零大小GLOBAL/FUNC。独立路径会改变调试/构建信息，不能假定整文件SHA与原主机相同。

新版最终入口以`R7T_TARGET=libcutils`真实运行返回0，完成完整冻结源身份检查、双架构headers_install、环境准备与Make。首版重复性检查发现Maven准备器改写三份冻结状态；已改为在新日志目录复制Maven cache、生成offline settings，v2再次运行返回0。它复用了已经冷构建的模块，不能称v2又做了一次冷构建；全量systemimage目标未执行。

v2运行后重新计算证据包全部regular file SHA，差异为0；冻结证据没有再被Maven状态改写。每次完整文件身份核验会耗时数分钟，这是明确的来源检查，不应静默跳过。

未执行从零全量systemimage冷构建或任何手机操作。旧历史1079 ELF/33事件/13闭包审计不能当作本次新模块产物的完整ABI验收。Release上传和远端下载校验以另附记录为准。
