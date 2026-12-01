OPPO R7t / MT6752 / oppo6752_15011 的 CM13 / Android 6.0.1 主机移植交接。项目暂时暂停，欢迎继续研究。**本 Release 不是可刷 ROM，没有完成实机启动验证。**

当前真实安装树审计为 1079 ELF、33 缺失符号事件、13 失败闭包、0 缺库、0 安装来源错误，`passed=false`。仅处理已知静态缺项估计仍需 80–160 有效工时；完整 C++ ABI 与实机稳定性另计。

交接文件按 manifest 记录冻结源码、恢复环境、补丁和审查证据。文件分块必须按 manifest 顺序拼接、核对完整 SHA 后恢复到新 Linux 原生目录。README 和 `docs/REPRODUCE.md` 给出恢复和继续工作的入口；实际验证范围由本次附带验证报告记录。

保留了原锁定来源、内核/config 和已应用/未应用状态。thermal、RIL remap、旧加密/ICU、音频及完整 ABI 仍有确切缺项。不要用空返回、任意别名或删除来源检查将失败数字清零。

历史 build2 镜像及 build2–5 原阶段包由另一个历史构建 Release 保存。build2 镜像没有包含 build3–5 修复。公开资料不含个人分区备份、NVRAM/校准、设备标识或认证文件；本次未操作手机。

根 MIT LICENSE 不替代第三方项目的原许可证。来源与许可证说明见 `docs/THIRD-PARTY.md`。
