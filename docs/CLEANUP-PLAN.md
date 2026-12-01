# 本地清理记录（2026-12-01 已执行）

公开发布及下载 SHA-256 验收完成、机主明确确认清单后，已删除下列 7 个 Linux 构建输出/重复工作目录和 5 个 Windows 旧分块。执行前逐项核对最终绝对路径、符号链接/重解析点、挂载点及活动构建进程。没有扩大清理范围。

| 精确 Linux 目录 | 删除前分配字节数 | 容量 | 结果 |
| --- | ---: | ---: | --- |
| `/home/xvsu/oppo-r7t-cm13-probe/out-full` | 37,858,349,056 | 35.26 GiB | 已删除 |
| `/home/xvsu/oppo-r7t-cm13-probe/out` | 385,351,680 | 0.36 GiB | 已删除 |
| `/home/xvsu/oppo-r7t-cm13-probe/out-policy30` | 56,442,880 | 0.05 GiB | 已删除 |
| `/home/xvsu/oppo-r7t-cm13-probe/out-ramdisk30` | 373,178,368 | 0.35 GiB | 已删除 |
| `/home/xvsu/r7t-final-verification-20261130-build2` | 14,683,832,320 | 13.68 GiB | 已删除 |
| `/home/xvsu/r7t-kernel-xperms-20261130/out` | 2,673,668,096 | 2.49 GiB | 已删除 |
| `/home/xvsu/r7t-handoff-restore-20261201` | 14,243,270,656 | 13.27 GiB | 已删除 |

Linux 合计删除 **70,274,093,056 字节（65.45 GiB）**，该文件系统可用空间实际增加同等字节数。`out-full` 等增量构建输出及部分未公开调试符号已清除，再次调试需要重编。

Windows 仅删除 `assets/` 下旧版 `r7t-build5-artifacts.tar.gz.part000`、`part001`、`part002`、`part003`、`part004`，合计 **3,766,034,319 字节（3.51 GiB）**。这些文件不被最终 `BUNDLES.json` 引用，已由 `r7t-build5-artifacts-v2` 替代。旧 tree manifest 不在删除清单内，仍保留。

总清理量为 **74,040,127,375 字节（68.96 GiB）**。这是删除文件的容量统计，不能理解为 Windows 宿主盘立即返还了全部空间：

- C 盘删除旧分块后，可用空间增加约 3.51 GiB，测得剩余约 16.86 GiB。
- 65.45 GiB 在 WSL 文件系统内部释放。D 盘仍只剩约 3.15 GiB；没有进行 VHDX 压缩、关闭其他任务或注销发行版。
- 盘符可用空间是清理时快照，其他应用仍可能继续写入。

清理后已复核 7 个 Linux 目标与 5 个旧分块均不存在，最终 manifest 引用的 **11 个分块和 3 个 tree manifest 全部存在且尺寸吻合、无重解析点**。本次没有重新计算大附件 SHA-256；此前完整下载验收记录见 [发布验证](evidence/publication-20261201/REMOTE-DOWNLOAD-VERIFICATION.json)。

原 `D:/ROM-work/OPPO-R7t`、适配源树、15011 内核源码及 defconfig、最终 v2 交接包和验收 ZIP、仓库及最低限度审核证据均保留。两份 `device-private/readonly-20261130*` 手机原状态私有备份均保留，未公开上传。认证/keyring/SSH 文件、其他个人工程和 ROM 备份不在清理范围。

本次未操作手机，不重启、切换模式、刷写或擦除。完整构建、ABI 和实机验收的既有边界不因清理发生改变。后续接手仍按 [恢复说明](REPRODUCE.md) 从冻结交接包恢复。

精确统计与保留核验见 [清理结果 JSON](evidence/cleanup-20261201/CLEANUP-RESULT.json)。原早期审核文档中“尚未确认清理就绪”的描述保留为历史记录；本页记录之后完成的验收、确认和执行。
