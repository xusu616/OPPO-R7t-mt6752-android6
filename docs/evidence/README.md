# 公开材料边界检查（2026-12-01）

此页是完整冻结包生成前的历史审查。后续三个冻结包已另行扫描、分类并恢复验证，当前结论见 [发布验收记录](../VALIDATION.md)。本页保留原检查范围及当时缺项，不能据此判断当前冻结包尚未检查。

本轮只读检查四份明确候选 Release ZIP（build2 final、build3 rev2、build4、build5），包括包内的源码 tar 归档，并检查 `D:/ROM-work/OPPO-R7t/host-checks/cpp-abi-audit-20261201` 的29个文件。共扫描21893个ZIP文件条目和65804个嵌套tar条目；SHA、大小、命中位置保存在 `SCAN.json`，复算脚本为 `scan-publication.py`。

没有命中 GitHub/GitLab token、设备私有目录、SSH配置/密钥文件路径、其他词典笔序列号或先前远端Tailscale地址。11个私钥头命中均来自公开CPython SSL测试/文档、AOSP mincrypt测试、ipsec-tools测试或wpa_supplicant PEM解析源码；8个带账号形式的URL命中均来自公开Linux ktest示例和CPython urllib测试/源码。这些公开测试输入不能误判为本人的SSH私钥，也无需删改其上游源码。

219个设备属性名命中来自init配置中的`${ro.serialno}`引用、公开源码/二进制中的属性字符串及其历史审计快照，不是当前设备的实测序列号清单。检查过包内USB只读记录的identity字段：它只含机型、平台、版本、CPU ABI及加密状态，不含序列号或IMEI。`nvram`相关命名条目是原厂公开系统包的程序、库或SELinux规则，未见NVRAM分区镜像。

现有 `device-private/readonly-20261130*` 包含当前手机boot/recovery/system和策略备份，必须继续排除于Release和源码快照并保留本机；`publication/private-tools` 包含本机发布CLI，也必须排除。发布应采用明确输入列表，不能直接归档整个R7t-HostWork、D盘工程或用户目录。

这是有限模式扫描和命中分类，不等于证明所有个人内容都不存在。后续新生成的完整源码/环境包及研究补充包尚未在本报告范围内，须按同一边界再检查。历史本机绝对路径可作为证据保留，但恢复脚本必须重定位路径，不应依赖原用户名或磁盘。

另外扫描了本轮归档选择的278个当前根目录脚本、thermal/RIL/netutils/modem研究及C++/复现审查文件，未命中上述凭证模式，见 `ADDITIONAL-INPUTS.json`。这项检查不替代完整冻结包检查。

`scan-frozen.py` 可在 `assets/BUNDLES.json` 完整生成后直接扫描分块tar包（逐块校验SHA，不需拼接额外磁盘副本），并递归扫描两层源码tar。已用临时隔离夹具验证跨分块读取、私有路径命中、跨1MiB读取边界的匹配计数，三个检查通过。
