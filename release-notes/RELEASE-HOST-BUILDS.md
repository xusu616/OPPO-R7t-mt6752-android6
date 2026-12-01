历史 R7t CM13 主机构建与补充包，供回溯和接手使用。**全部原 ZIP 都是 `host-work-not-installable-rom`，不能用 Recovery 安装。boot/system 镜像未完成实机启动验证。**

继续研究请使用包含最终恢复修复的提交 `d7f606c4b3e2bfc1f62c08ccc708239ce067d3d7` 或更新的 main：[GitHub 复现说明](https://github.com/xusu616/OPPO-R7t-mt6752-android6/blob/d7f606c4b3e2bfc1f62c08ccc708239ce067d3d7/docs/REPRODUCE.md) / [GitLab 复现说明](https://gitlab.com/xusu616/OPPO-R7t-mt6752-android6/-/blob/d7f606c4b3e2bfc1f62c08ccc708239ce067d3d7/docs/REPRODUCE.md)。历史标签和各阶段包保留原身份，不用它们的旧构建入口代替当前入口。

- build2-final：当时的设备树、vendor 配置、内核输入、已审补丁、构建和审查证据。
- build3-rev2：选定 Wi-Fi/VPN 与双 ABI TX 队列修复的主机补充。
- build4-display：选定 IDumpTunnel/display 实现及双 ABI 构建/安装证据。
- build5-xlog：两个真实 xlog syscall 客户端接口、12 项隔离合同测试和双 ABI libcutils 构建/安装证据。
- build2 boot/system：历史镜像，不包含 build3–5 后续修复。sparse system 展开后的 raw 身份也单独记录。

各原包、镜像的尺寸和 SHA-256 见 `docs/HISTORICAL-ARTIFACTS.md` 与 Release 清单。源包有同名成员但不同内容，请按版本分别保存；不要无条件覆盖解压。继续工作优先使用新的冻结交接 Release。

build5 后的实际安装树仍为 1079 ELF / 33 缺失符号事件 / 13 失败闭包，`passed=false`。后续未重新构建完整 system.img，也没有生成已验收的 Recovery ZIP。局部合同或 CRC/SHA 通过不表示整机适配完成。

本次发布未重启、擦除或写入手机，未公开个人分区备份。不同机型不能仅凭 MT6752 相同直接使用这些材料。

GitHub 是大附件主存储；GitLab 本地已上传的文件保留，其余 Release 链接指向 GitHub 同名资产。它不是完整二进制独立镜像。

本Release的7项GitHub资产均实际下载SHA通过；两边全部Release的逐文件记录见 [GitHub验收记录](https://github.com/xusu616/OPPO-R7t-mt6752-android6/blob/main/docs/VALIDATION.md) / [GitLab验收记录](https://gitlab.com/xusu616/OPPO-R7t-mt6752-android6/-/blob/main/docs/VALIDATION.md)。
