# 本地清理候选（等待机主确认）

发布和下载核验完成前不删除。以下是明确的 R7t 主机目录，不包含其他学习项目、游戏、WSL 发行版或手机数据。容量来自本次 `du`，不是删除后必然返还的宿主空间；WSL VHDX 还可能需要另行压缩，不能因此注销整个发行版。

| 精确目录 | 大致容量 | 删除影响及保留前提 |
| --- | ---: | --- |
| `/home/xvsu/oppo-r7t-cm13-probe/out-full` | 36 GiB | 丢失增量编译输出和调试符号；历史镜像已另存 Release，关键审核证据已交接。原始调试输出不全部发布，需重新编译才能再调试。 |
| `/home/xvsu/oppo-r7t-cm13-probe/out` | 368 MiB | 旧输出，可从交接源和环境重建。 |
| `/home/xvsu/oppo-r7t-cm13-probe/out-policy30` | 54 MiB | 策略输出，固定输入与历史审核已保留。 |
| `/home/xvsu/oppo-r7t-cm13-probe/out-ramdisk30` | 356 MiB | 旧 ramdisk 输出，固定输入与审核已保留。 |
| `/home/xvsu/r7t-final-verification-20261130-build2` | 14 GiB | 旧包重复展开及镜像验收工作副本；须确认镜像、验收记录均在已核验 Release。 |
| `/home/xvsu/r7t-kernel-xperms-20261130/out` | 2.5 GiB | 内核对象与调试文件；完整源/config 和选定内核已保留，可重编。 |
| `/home/xvsu/r7t-handoff-restore-20261201` | 13.27 GiB | 本次新目录恢复和模块检查副本，验收报告归档后可删除。 |

另有发布过程中生成的旧 `r7t-build5-artifacts.tar.gz.part*`（约 3.8 GB），已被最终 `r7t-build5-artifacts-v2` 替代。只删除 manifest 不引用的旧分块，保留 v2 以及下载/发布验收清单。

原 `D:/ROM-work/OPPO-R7t`、已适配源树、交接包和最低限度证据暂时保留。`device-private/readonly-20261130*` 下的原手机分区备份以及用户其他 ROM 备份必须保留；它们未公开上传，不得随研究缓存删除。认证/keyring/SSH 文件也不属于清理范围。

这份文档是候选清单，未表示已执行删除。机主确认具体范围后，再检查每个最终绝对路径并执行原生文件操作。

2026-12-01 只读复测：Linux 候选合计约 65.45 GiB，旧非 v2 分块另约 3.51 GiB，总计约 68.96 GiB。上述主目录合计使用量以 `du` 为依据，执行前必须逐项核对最终路径；尚未删除。
