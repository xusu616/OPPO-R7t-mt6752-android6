# 剩余工作与判断依据

截至 2026-12-01，build5 后实际安装树全审计：1079 ELF、33 缺失符号事件、13 失败闭包、0 缺库、0 安装来源错误，`passed=false`。33 是审计事件数，不是 33 个可独立加别名的函数，也不是 33 个硬件故障。

只处理已知静态缺项估计 80–160 有效工时，约 2–4 个完整工作周。未计全产品 C++ ABI、首次实机启动、功能及稳定性验证；部分合同可能需要重新选择 blob 或继续内核适配，因此不能承诺在此工时内全部解决。

## 33 个事件的分组

| 家族 | 事件数 | 已有证据与下一步 |
| --- | ---: | --- |
| MTK 音频扩展 + MediaRecorder 旧构造 | 4 | 三个 AudioSystem 方法缺跨 Binder 的服务器实现；无参 MediaRecorder 与 CM13 包名及生命周期合同还需核对。 |
| DHCP6C `naptr_srv_query` | 1 | 缺可信 resolver 实现及调用者的参数、返回与内存释放协议。 |
| AGPSD 旧 OpenSSL / SSLv2 / ICU53 | 12 | 当前 provider 缺旧 API；ICU 当前为 55，调用方要求 53。需真实兼容 provider 或适配 blob，并审查数据和对象 ABI。 |
| thermal `ifc_set_throttle` | 1 | 需要客户端、netd command/controller、tc/ip 与内核的完整执行和取消链。候选 `ready=false`，保持未应用。 |
| GPS `BIO_f_base64`（双 ABI） | 2 | 当前 BoringSSL 没有该 API；需隔离兼容实现或可信替代 blob。 |
| RIL `ifc_ccmni_md_cfg`（四消费者） | 4 | 真实客户端调用私有 ioctl，ECCCI 目前对 unknown 操作返回 0 却不执行映射。需要驱动数据路径合同，不能以假成功补符号。 |
| loader 内建 libdl / mnld callback 上下文 | 9 | 审计需按真实进程建模 linker 内建 provider 与 mnld 导出范围；不能全局忽略缺项或新增重复 shim。 |
| 合计 | **33** | 仍保留所有原失败直到新实现或正式审计模型独立通过。 |

build3 的 TX 队列、build4 的 IDumpTunnel 与 build5 的 xlog 已有实际选中文件和双 ABI 构建/安装证明，不应再次从旧 build2 失败集合推断当前状态。历史报告保留旧数字是为了追溯。

## 音频和 C++ ABI

回溯审计读取了 693 个实际 `.so`、164 个消费者和 7698 条 C++ 导入记录。这些数是范围清点，不是通过率；没有授予任何整库 ABI 兼容认证。

原厂 ARM32 audiocmdservice 为 MediaRecorder 分配 60 字节，当前 Clang/DWARF 同为 60 字节，不能把该调用点误报为确定的大小越界。但旧无参构造确实缺失，包名/权限、虚基调整、旧派生类和析构仍需独立验证。

MTK AudioSystem 的 SetAudioCommand / GetAudioCommand / SetAudioData 不是补三个同名导出就能解决。已确认原厂虚槽、Binder 交易 `0x7fff0002–0x7fff0004` 及 wire 格式；当前 AudioFlinger 没有对应处理。直接保留旧槽偏移会落入语义不同的表项。必须核对客户端、proxy、服务端和 HAL 的实际合同。ARM32 长度 `j` 与 ARM64 长度 `m` 的名称和 wire 的 int32 宽度也不能混用。

Parcel Blob、旧图形传输类型和部分对象布局有确定差异。相机桥、BufferItem 逐字段转换、SensorManager token、Parcel 和部分布局夹具只在已列出的局部边界通过。IDumpTunnel 原厂隐藏槽、完整相机 HAL、STL 跨库生命周期和全产品人工覆盖仍是证据不足。ABI 报告在审阅期间出现过 libcutils 输入漂移，不能将前一快照的通过结论继承给新字节。

继续工作应先冻结当前源树及安装文件，记录每一端 ABI 与动态依赖，再对真实调用点核对参数、对象大小、虚槽语义、异常/析构、分配释放方和 Binder 端点。编译成功、同名导出和单个布局探针都不足以替代这些证据。

build5 xlog 实际独审另发现 ARM64 libcutils 的 `.dynsym`：`sh_info=3`，但10个local项中有7个落在错误边界之后。旧CM13版本也有相同问题，不能因此判为合法或全局忽略。LINKED/PACKED/installed 的动态表字节相同，证据表明它并非本次strip引入；仍需单独修复ELF元数据并核对真实loader行为。详细原始报告在交接包 `remaining-source-audit/xlog-actual-peer-build5-1`。

## thermal 候选不能直接应用

隔离候选包含真实 tc/ip 执行、child status、kernel dump 检查和取消路径，仍未完成构建与验证。IFB create/alias 非原子、接口替换后的 ifindex 生命周期、daemon 重启后的 stale IFB 归属和客户端失败日志尚未解决。实验 handle/priority/IFB 名称没有运行态独占证明。不能用事后检查、返回成功或任意重试掩盖这些缺口。

接手者请保留 `thermal-netd-source-candidate-20261201-1` 中 `CONTRACT.md`、`VALIDATION.md`、`SOURCE-INPUTS.json` 和 `ready=false`。先建立资源所有权与接口生命周期，再做 fake namespace、真实 netns、最终 policy 和实机验证。

## 主机复现与构建入口

交接包需保留最终冻结源码、工具链、内核/config、原锁定归档、已审补丁以及未应用研究草案。原 291 份源码归档中，旧四包只有 2 份；从空机器恢复不能只下载旧包。原包版本覆盖还会丢失历史记录，应版本化保留。

旧 `build-r7t-systemimage.sh` 重新应用基础 narrow 补丁，与 build4 后的 libui Make 配方冲突。根因是“源码准备”与“已准备源树的构建”混在同一个入口；应分离两阶段并核对最终组合源身份。不得删除内容检查，或把所有新 SHA 无条件加入接受列表。

恢复后的验证须区分：归档完整性、路径/mode/symlink 恢复、环境 preflight、真实模块 Make、全产品 Make、镜像审计和实机功能。这些是不同结果。本次新目录实际通过哪些，以发布的验证记录为准；不能凭历史证据宣布从零全量构建成功。

## 后续实机任务

静态缺项和最终组合状态可复核后，再准备明确标注的待测试镜像或 Recovery ZIP。必须使用 R7t 的实测 boot/system 路径，核验容量及 kernel/policy 配对；首次启动日志、显示/触摸/存储/ADB 优先，随后是音频、Wi-Fi、蓝牙、基带与相机。

手机不在本次主机交接的操作范围。首次测试需先决定 userdata 隔离/备份及回退策略，验证原状态 boot/system 备份。进入其他模式、写入、擦除均需机主批准。回写系统镜像不能恢复未备份用户数据，也不能逆转新系统对数据的修改。
