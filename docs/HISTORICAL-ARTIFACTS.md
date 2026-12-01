# 历史主机构建与产物

所有下列 ZIP 都是 `host-work-not-installable-rom`。它们保存阶段源码、补丁、构建/审查证据，不能通过 Recovery 安装。没有完成整机启动验证，没有提供已通过验收的 Recovery ZIP。

## 四份原交接包

| 阶段 / 文件名 | 字节数 | SHA-256 |
| --- | ---: | --- |
| build2 `R7t-CM13-Phase8-HostWork-20261130-build2-final.zip` | 699045042 | `bfe5d49fe0409a9d25136e6d4897dee0a764bcb05acd567210270f5a8fda816a` |
| build3-rev2 `R7t-CM13-Build3-HostSupplement.zip` | 18919277 | `600985ebc0fec6536c3e3fbeb9415c99e531fc63435c1d42d696ac24556bb08d` |
| build4 `R7t-CM13-Build4-Display-HostSupplement.zip` | 484206 | `6174c78488b28362109af370cfa80d23ae14695e77eed75bff853331c51af59a` |
| build5 `R7t-CM13-Build5-Xlog-HostSupplement.zip` | 340183 | `40da2cd90d0d1276a7345054efe48fc0d09244e2ca3eb0de4b672ed6c9ca3ea6` |

build2 基础包包含当时设备树、vendor 配置、内核源码归档、已审补丁和历史证据；它不包含完整 Android 源码及全部工具链/缓存。后续三包是增量主机证据。四包完整 CRC/SHA 检查通过不能证明四包直接覆盖能恢复最终源树：9 个同名成员中有 7 个内容不同，应保留阶段身份。

build3 发布使用 rev2。build4 修复 display/IDumpTunnel 选定实现。build5 修复 xlog 客户端 syscall 合同并真实构建安装双 ABI libcutils，12 项隔离测试证明其客户端合同；真实内核执行、DAC/SELinux 权限仍需现场验证。

build5 后全 ELF 的 1079 / 33 / 13 / `passed=false` 是实际安装树结果；旧 build2 报告仍可保留其历史失败数，不能改成后续数字。

## build2 历史镜像

| 内容 | 字节数 | SHA-256 |
| --- | ---: | --- |
| `boot.img` | 8034304 | `c2eb13ec6b81bb157de70ca4b291617eb16081dea5cca432618dbe923eb0d385` |
| sparse `system.img` | 911716668 | `86be94b146a26eb578e02e2d24710c43bc135bb1d5e5bbe1425df3f77b7468c5` |
| 展开后的 `system.raw.img` | 2063597568 | `e4455c7faa59faca87db573979e0bb5d06650c1570d3690250487c3f6e4d4a19` |

这些镜像形成于 build2，不包含 build3–5 修复。后续没有重新构建完整 system.img，也没有验证上述镜像能在 R7t 启动。

Release 可只保存 sparse system 及其展开后的身份记录；用 Android sparse 工具展开后须核对 raw 大小和 SHA。不要将 raw 镜像缺席误认为没有保留 system 内容，也不要将 ZIP 的 SHA 和解压镜像 SHA 混用。

## 新交接冻结快照

新 Release 的源码、环境与证据包由发布 manifest 指定。manifest 中各包/分块的完整 SHA、尺寸、拼接顺序和恢复根目录是恢复依据；上表用于追溯原阶段。新快照若已包含 build3–5 源改动，不应再次无条件重放增量应用器。

每个新产物必须建立独立构建目录或证据目录、源身份与命令记录。历史绝对路径是当时主机的证据，不是接手者必须复制的用户名或磁盘布局。
