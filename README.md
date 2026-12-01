# OPPO R7t / MT6752 / Android 6.0.1 移植交接

**项目暂时暂停，欢迎接手。当前没有可刷成品，也没有完成实机启动验证。** 最新已构建安装树的审计仍为 `passed=false`：1079 个 ELF、33 个缺失符号事件、13 条失败依赖闭包，缺库和安装来源错误均为 0。C++ ABI 审查还有确定缺项及大量证据不足的边界。

仅处理已知静态缺项，预计还需 **80–160 个有效工时，约 2–4 个完整工作周**。这是工作量估算，不是完成承诺；不包含完整 C++ ABI 证明、实机启动排错和硬件稳定性测试。更好的电脑能缩短构建等待，接口合同与驱动研究仍需人工投入。下一位维护者请先读 [剩余工作](docs/REMAINING-WORK.md)。

本仓库交接目标是让别人恢复冻结源码、工具链、补丁和证据后继续研究。历史 `boot.img` / `system.img` 是主机实验产物；它们没有包含全部后续修复，不能当作已适配 ROM。分区镜像和 ZIP 的身份、阶段及 SHA-256 见 [历史产物](docs/HISTORICAL-ARTIFACTS.md)。

## 目标设备

| 项目 | 已核对信息 |
| --- | --- |
| 机型 | OPPO R7t，系统属性 `OPPO R7` / `R7` |
| SoC / 构建项目 | MT6752 / `oppo6752_15011` |
| 原系统 | ColorOS 3.0 / Android 5.1 / `R7_11_C.01_160623` |
| 原内核 | `3.10.72+`，系统报告支持 `arm64-v8a` |
| 目标系统 | CM13 / Android 6.0.1 类原生框架 |
| 设备树入口 | `device/oppo/R7t`，`lunch cm_R7t-userdebug` |

R7sf 是高通机型。R7st 虽也使用 MT6752，硬件配置及分区仍须单独核对。本工程不适用于这些机型，也不能仅凭相同 SoC 用于其他手机。

桌面、设置与系统框架来自 CM13。R7t 的专有硬件库、固件和启动配置来自 C.01。佳域 S3 的 CM13 及既有 R7t CM12 用作移植候选与比较材料；ZIP 中留下 `s3_h560` 元数据不代表它是 R7t 的适配证明。

## 已完成的主机工作

- 对照原厂 C.01、既有 CM12 和实机可读属性，建立 R7t 的启动配置、分区和专有库边界。C.01 与既有 CM12 的 packed kernel 段逐字节相同。
- 用公开 15011 内核源码实际编译 `oppo6752_15011_defconfig`。固定基准提交为 `c3c788a48836f195aeb70e464bee310feb655dd8`；实际源码及后续补丁身份由交接清单记录。原始内核编译所得 DTB 与 C.01 一致。
- 对 CM13 的 ioctl SELinux 规则做完整 XPERMS 回补并构建内核；当前产品选择 **policy30 + `device/oppo/R7t/prebuilt/kernel-xperms-packed`**。原内核、当前运行策略和新策略版本不能混用。
- 构建历史 build2 的 boot/system 主机镜像，完成镜像结构、容量及部分库来源检查。镜像阶段仍有未通过的 ELF / ABI 检查。
- build3 修复并真实构建双 ABI 的 TX 队列接口及选定 Wi-Fi/VPN 模块；build4 构建选定 IDumpTunnel/display 修复；build5 将两个 xlog 接口编入真实双 ABI libcutils，核对对象、归档、动态导出及安装字节。
- 保留 syscall 合同夹具、Parcel/类布局审查、原厂反汇编证据、实际构建日志、源身份锁和剩余失败报告。局部合同通过不等于整库、HAL 或整机通过。

## 恢复与开始工作

从 GitHub 或 GitLab 的交接 Release 取得 manifest 所列文件，按 [环境恢复说明](docs/REPRODUCE.md) 在 **新的 Linux 原生文件系统目录**恢复。Git 仓库保留入口、说明与清单；大源码、工具链和历史镜像放在 Release。

代码和文档同步到 GitHub、GitLab。大附件的主存储是 GitHub Release；GitLab 保留已上传资产，其余附件链接指向 GitHub 的同一文件，因此它不是全部二进制的独立镜像。下载时保持原文件名，统一使用 `BUNDLES.json` / `SHA256SUMS` 核对内容。

冻结源码恢复是继续工作的主要入口。各阶段原包单独保留用于追溯，不能把 build2、build3、build4、build5 的所有成员无条件覆盖到一个目录：同名成员存在不同内容，覆盖会丢失历史证据。

当前仍未完成从空环境构建整个最终 system 的验收。恢复、preflight、模块构建或审计各项通过范围，以本次发布附带的验证报告为准。历史 `build-r7t-systemimage.sh` 会再次运行基础适配器；build4 的 libui 配方已改变，它会触发 `Unreviewed target content`。请使用新版恢复后的构建入口，保留原来的来源检查，不要删除 guard 或把未审内容加入允许列表。

接手时先确认冻结文件清单与内核/策略配对，运行主机环境检查和一个小模块构建，再重算 ELF 与 ABI 报告。不要把 33 事件清零作为唯一目标：同名导出也可能具有不同的参数、对象布局、虚表、Binder 协议或所有权语义。

## 手机测试与回退边界

本次交接发布不重启、擦除或写入手机。未来 Recovery ZIP 的写入范围应只包含经批准的 boot/system，并使用 R7t 实测路径；不写 preloader、LK、TEE、NVRAM，也不修改 GPT。

本机已有单独保留的原状态 boot/recovery/system 私有备份。公开 Release 不包含用户私有分区备份、校准数据或设备标识。接手者必须为自己的手机做并核验相应备份；公开 C.01 固件不能恢复个人数据。系统分区回退也不能逆转新系统对 userdata 的修改。现场进入恢复环境、写入或擦除均需机主明确确认。

## 目录与许可证

| 入口 | 用途 |
| --- | --- |
| `docs/REPRODUCE.md` | 恢复入口、主机依赖、构建和验证边界 |
| `docs/REMAINING-WORK.md` | 剩余 33 事件、ABI 与实机任务 |
| `docs/HISTORICAL-ARTIFACTS.md` | build2–5 产物身份与阶段关系 |
| `docs/CLEANUP-PLAN.md` | 已执行的本地清理、空间统计和保留核验 |
| `docs/THIRD-PARTY.md` | 上游来源与许可证边界 |

本仓库保留既有 MIT LICENSE。它不替代 Android/CM、Linux 内核、工具链或专有固件各自的许可证。第三方文件须保留其原许可证和版权声明。
