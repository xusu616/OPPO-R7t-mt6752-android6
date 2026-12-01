# R7t CM13 Release 复现材料审查（2026-12-01）

这是补齐源码/JDK8及修正最终恢复入口之前的历史审查。所列问题及证据保留用于追溯；后续实际恢复和双 ABI 模块构建结果见 [发布验收记录](../VALIDATION.md)。最终入口已避开基础适配器重复应用问题，并隔离 Maven 状态。

四份包可以交接已有主机适配成果，但不足以宣称“离线恢复环境并从零完成build5全量构建”。需要补齐源码归档和JDK8，并修正源码准备、最终组合校验与全量构建入口的衔接。当前全量入口在build4之后会被旧native配方guard拒绝，不应将它原样写成最终重建命令。

本轮只读审查原文件、ZIP与WSL工具链身份，仅在本报告目录写新报告。没有修改源码，没有调用构建或手机命令，没有发布、移动或删除数据。没有执行新的完整来源展开、冷构建或实机验收。

## 归档与源码输入核验

四份归档完整读取全部ZIP成员，CRC通过，重新计算的整包SHA-256与已记录身份一致：

| 包 | 压缩字节 | 成员数 | 本轮SHA-256 |
|---|---:|---:|---|
| build2 | 699045042 | 21188 | bfe5d49fe0409a9d25136e6d4897dee0a764bcb05acd567210270f5a8fda816a |
| build3-rev2 | 18919277 | 587 | 600985ebc0fec6536c3e3fbeb9415c99e531fc63435c1d42d696ac24556bb08d |
| build4 | 484206 | 56 | 6174c78488b28362109af370cfa80d23ae14695e77eed75bff853331c51af59a |
| build5 | 340183 | 62 | 40da2cd90d0d1276a7345054efe48fc0d09244e2ca3eb0de4b672ed6c9ca3ea6 |

build3使用rev2，保留原版历史身份，不能用原版替代rev2。build2本轮真实ZIP成员数21188，不能沿用旧README其他历史数字描述本次检查。

remaining-source-audit/actual-source-lock.json锁定291份平台归档，压缩总字节3053796300。**本轮重新读取本地全部291归档，bytes与SHA-256全部匹配。** 四份Release仅携带其中2份，缺289份、3048553658字节。最小离线源码追加就是289份原压缩归档，保留锁中相对路径。可按适中资产拆包，附每包和每个归档身份；不必再复制完整out、VHDX或重复展开树。

精确缺项在ARCHIVE-COVERAGE.json，包含相对路径、固定commit、URL、bytes及SHA。actual lock SHA为6e9104324594b3b9044300c19a70016210e1fbb9dfc49901d5e45f4cb4c6c531；顶层source lock SHA为488570af502c96ad904f88626653788be70987de7081b5a6f2e1105e4acd032f。

## 下载目录与在线来源接线

主恢复器remaining-source-audit/restore-actual-source-lock.py支持download、restore、download-and-restore，按actual lock的相对路径放归档。旧顶层download-locked-sources.py平铺输出且只看原压缩SHA，不应作为主入口。

REPRODUCE-CM13.md:354把下载根设为$HOME/r7t-source-inputs，后续build-r7t-python2-zlib.py:62、test-r7t-manifest-merger.py:36却从artifact根cm13-source-inputs读取原归档。必须统一下载到合并artifact根，或提供一对一映射。只恢复源码树不能满足归档消费者。

在线固定Gitiles URL可能因请求时间戳产生不同压缩字节。主恢复器在这种情况下验证冻结的完整source-tree身份，包含路径、内容、类型、执行位及相对链接，没有声称原压缩SHA相同。旧host-GCC、devtools等消费者仍要求原压缩SHA，因此“在线来源恢复成功”不等于后续适配器可用。**补齐本轮校验的原291归档可保持现有严格guards。** 若支持在线单独恢复，需要将消费者接到同一规范身份验证，保留原证据，不能跳过校验。

以下为审查过的来源入口，不代表本轮完成恢复：

~~~bash
r7t_art=/path/to/merged-artifacts
r7t_build=/path/to/new-linux-source-root
python3 "$r7t_art/remaining-source-audit/restore-actual-source-lock.py" restore   --downloads-root "$r7t_art" --source-root "$r7t_build"
# 在线mode为download-and-restore，仍需处理旧压缩SHA消费者。
~~~

源码根须是新Linux原生目录，现存不同内容会被明确拒绝，不在已适配主机重复恢复。

## 适配顺序与全量入口的确定问题

frameworks/native/libs/ui/Android.mk的三种身份：

- 原锁定归档：20ec5862f0a17feaa70885c3b18bf4d7c0db13bf5c2a667a61036a7aee73e944。
- 基础narrow候选：2001cbfb948a88bbdcc0310639a9fed2bc414faf18d08f2efb24e5cb6a80374e。
- build4选定、当前WSL实测：da0e6dbd33e7a6807929f28552528e6af375359d2c83df8f935f7dc3b3106fe5。

apply-r7t-idumptunnel-build4.py:16要求第二种基线，所以基础native适配必须先于build4。build-r7t-systemimage.sh前半段依次调用narrow、Parcel、Wilhelm，但文档未给无需先构建整平台的独立准备阶段。

**最终再次运行build-r7t-systemimage.sh:7会重新调用narrow应用器。** apply_candidate.py:105只接受原始或基础候选SHA；build4的第三种SHA均不符合，因此抛出Unreviewed target content并在Make前停止。本轮未执行该入口，结论来自代码分支、归档原始字节、候选身份与WSL当前文件SHA一致比对。

应补明确的源码准备入口，按base narrow→Parcel→Wilhelm→build3 Wi-Fi/VPN→TXQ双ABI→RPC→MT66xx WPA→build4 IDumpTunnel→build5 xlog顺序应用。全量入口验证最终组合状态与全部已审阅变更，随后保留原Make、真实内核headers、工具链及policy配对检查。不要删除guard、忽略错误或用旧配方覆盖build4。当前没有build5完整system.img重建验收。

## 主机与内核工具链

四份包已带CPython2.7.5原.tgz、预编译运行时输入、zlib扩展构建器、Maven3.9.9原归档、321项依赖缓存、ABI5资料及rsync真实包，不能误报为缺项。Python2扩展仍需host-GCC/zlib原平台归档，属于289补包范围。

JDK8单独缺项。四份包没有JDK发行归档、下载锁或恢复器。当前WSL实际为Eclipse Adoptium/Temurin Linux amd64 Hotspot 8.0.514+1：
- java SHA：32239035b9aa82d354466ab5554c2fc1b8d354a34873946d6d5678e67242930c。
- javac SHA：b97d5b2312580d97e46e631e65810d5bf08cfa85f1702eac102ed0fcd6459e83。
- libjvm.so SHA：8c73e7fcbd0217930661bb200efae6f426aedce0ce205d8ea13fe65c511489ad。

补固定发行URL/版本/归档SHA/许可，或完整已核对runtime和全目录manifest，并提供restore/preflight。恢复到build/toolchain/jdk8可满足现有Wi-Fi入口；完整入口另支持R7T_JDK_ROOT。

build2 ZIP已含kernel-work/prepare-source.sh、prepare-bc.sh与build-15011.sh，勿误报缺失。固定kernel commit c3c788a48836f195aeb70e464bee310feb655dd8、AArch64 GCC4.9 commit 4b341df712969ca2ac0c3cf6294260d406b9d9be，compiler SHA 49f4f30c140e58cca61c38fedea4ccfd638e6851dd34d4cd9e41dd55f539e035；BC固定包bc-1.08.2-1-x86_64.pkg.tar.zst，SHA b9e5f0d61a674c9be1a0608f3fcab766d989d9a002c37e55a74ccfc8e87027ab。离线交接仍需GCC/BC输入。

kernel来源包含公开源码归档、补丁与规范清单，但reproduce-from-archive验证后清理临时源码，不能当持久bootstrap；kernel-xperms/reproduce-kernel.sh要求clean Git checkout。需给持久源码/config恢复入口并校验完整清单。不能用Image.gz-dtb替代headers源码。headers exporter有--verify-inputs-only，需显式R7T_KERNEL_HEADERS_SOURCE、R7T_KERNEL_HEADERS_BUILD_DIR、R7T_GCC_ROOT和R7T_KERNEL_BC_BIN。

补统一preflight：Linux x86_64、源码/输出原生文件系统、GNU patch、Python3 tarfile filter能力、Git/curl/bsdtar/tar/gzip/make/zip/unzip/rsync/readelf、真实32位loader，以及xlog合同测试所用提供strlcpy的C库和C编译器。当前qemu-arm/qemu-aarch64不在PATH，历史对象测试不证明新环境已有相同运行时。cm13-xperm-abi/prepare_and_build.py:233用extractall(filter=...)，应验证实际API能力，不仅写Python>=3.9。

## 合包与历史证据

四份包有9个共享成员名，7个内容不同，精确SHA在OVERLAY-CONFLICTS.json。除活动构建和监控脚本，还包括状态、SUPPLEMENT-MANIFEST与build4/build5同名actual-build-evidence/application.json、ACTUAL-INSTALLATION-1.json、patch-replay.log。整体直接覆盖会丢历史证据。

每包独立保存校验；活动脚本按明确顺序升级，候选按声明路径合入；manifest、状态与历史证据保留在版本命名空间。新的总manifest记录最终活动文件来源，不把历史报告改写成当前验收。

## 最小追加与清理门槛

1. 289份缺失原平台归档，保留actual lock路径及完整SHA。
2. JDK8锁定归档/runtime、GCC4.9/BC离线输入、持久kernel/config恢复和preflight。
3. 明确源码准备顺序、最终组合校验与可搬全量入口。
4. 版本化合包规则、Release总资产/源码/runtime manifest、剩余任务与确切失败证据。

不要把1079 ELF历史审核或零缺库写为整体通过。当前仍为host-work-not-installable-rom，音频、DNS、AGPSD、thermal、GPS、RIL、加载上下文等有明确未完成项，跨C++/Binder ABI及硬件验收不由模块Make成功代替。

本轮未确认清理就绪。清理前至少从GitHub与GitLab实际下载每份资产校验SHA，在独立Linux目录完成离线291来源、环境、持久kernel/config与phase8配置恢复，按顺序验证最终组合。完整冷构建和原ELF/ABI审计要明确是否执行与结果，不能借历史回执。设备私有C.01回退备份单独保留，不随公共Release或批量源码缓存清理。删除范围由主代理按用户授权处理。
