目标与指标

课堂语音助手，服务教师为主，采集教师本人语音，唤醒后实时记录“学生姓名 + 行为标签 + 评价”，低延迟、离线优先、可多端查看。
关键指标：唤醒准确率≥95%（安静≥98%，嘈杂≥92%）；误唤醒≤0.3/小时；端侧识别延迟≤300ms（短句端到端≤1.2s）；本地识别准确率≥90%（含非标准普通话）；云兜底后≥95%；离线可用率≥99%。
用户与场景

教师端（手机为主）：常驻监听唤醒→录音→转写→事件生成→课堂看板同步；课后审校与补充。
教室大屏/平板：实时可视化（提醒/表扬/关注）、学生状态墙与节次统计。
教研/管理员后台：班级与学校级统计、规则配置、设备与模型监控、数据治理。
家长端：收到授权范围内的课堂表现摘要与趋势，不默认接触原始音频。
总体架构

端侧链路：麦克风输入 → 降噪（RNNoise/SpeexDSP）→ 语音活动检测（Silero/WebRTC VAD）→ 唤醒词引擎 → 录音缓冲（保留唤醒前2–3s）→ 本地 STT（Whisper.cpp/Vosk）→ 意图与实体抽取（NLU+规则引擎）→ 事件存储与多端同步。
云端：认证与权限（Keycloak/Cognito）→ API（FastAPI/Node）→ 实时消息（NATS/MQTT/Supabase Realtime）→ 关系库（Postgres/Timescale）→ 对象存储（S3 兼容，加密）→ 可选云 STT（Azure/Google/Ali）兜底与批处理分析。
多端：Flutter（Android/iOS/Android TV/Web），Web 后台（Next.js/React），家长端（Flutter Web/小程序桥接）。
音频与唤醒设计

硬件前提：普通麦克风但接近教师，优先单通道近讲，必要时选带物理降噪的领夹/耳麦。
降噪/VAD：RNNoise TFLite（5–10ms 帧）、Silero VAD（轻量高精度），先减噪再VAD，降低后端负载。
唤醒策略（推荐混合式）：
唤醒词固定短语（如“开始记录”/“同学注意”）→ 精准、低耗，本地 Porcupine/Precise。
“叫名即唤醒”在嘈杂环境鲁棒性弱，改为“叫名触发事件”的二阶段：唤醒词通过后，在限定窗口内识别“姓名+动作”。
置信度自适应：环境噪声升高自动提高阈值，防误触；支持教师个性化多样本训练（5–10条录音）提升口音适配。
本地 STT：
Whisper.cpp（gguf）：Android NDK + NEON，iOS Metal 后端。动态选择 tiny/small/distil 模型（首选 distil-small.zh 级别），在中高端机型可达实时。
词表增强：将“学生姓名库/课程术语”作为后处理加权（Whisper难以强制热词，采用拼音-汉字重评分+模糊匹配+语言模型重排）。
替代方案：Vosk-Android（轻量离线，中度口音适配），可做低端机兜底。
云侧兜底（可选、按需）：当本地识别置信度低或检测到关键词遗漏，截取短片段（2–5s）匿名化后上传云 STT 重识别；设配额与费用阈值。
口音与准确性优化

数据闭环：课堂中标记低置信结果，课后教师一键审校；采样修正进入训练集，定期微调唤醒与姓名词典。
名称识别：学生姓名预载拼音-汉字映射，结合同班候选集做限域匹配，语义上与班级名单对齐，错配时 UI 高亮等待确认。
环境增强：采集实地噪声（空调、翻书、讨论）做数据增强；引入短停顿规则（0.6–0.8s）减少连读误解。
事件与规则引擎

统一事件 Schema（JSON）：
id, sessionId, teacherId, classId, studentId, actionType, actionValue, text, asrConfidence, audioRef, createdAt, visibilityScope
规则能力：
合并去重：同一学生5分钟内同类事件合并计数；提醒→关注的阈值升级。
权重与得分：不同行为映射分值与标签，生成“参与度/注意力/合作度”。
通知策略：关注事件实时推送到大屏与教师端；家长端只接收课后摘要且可配置屏蔽项。
审核流：教师端快速滑动修订；后台支持批量修订与版本审计。
多端产品设计

教师手机 APP（核心）：
后台常驻监听（Android 前台服务 + 通知；iOS “音频”后台模式，注意审核策略）。
主界面：唤醒状态、转写预览、事件建议、快速标签（表扬/提醒/提问/作业）、撤销与修订。
课后：事件审核、班级报告生成、学生画像更新；离线缓存 SQLite（Room/Core Data），Wi‑Fi 自动同步。
权限与隐私：默认不上传原始音频；云端仅收纳加密短片段用于重识别或质检（可关闭）。
教室平板/电视：
班级状态墙、个人卡片、即时提示（颜色/图标）；WebSocket 订阅教师端事件。
点名/随机提问辅助工具；二维码配对绑定课堂会话。
云端后台（教师/教研/管理员）：
统计：班级/学生趋势、行为分布、热力图、Top关注与Top表扬；报表导出 PDF。
配置：行为标签库、评分权重、通知策略、数据留存期、模型版本灰度。
运维：设备在线率、唤醒误触率、ASR置信度、端侧性能与崩溃。
家长端：
课后摘要、趋势与建议；时段与科目筛选；消息订阅与反馈。
权限隔离：仅可见本子女的摘要级结构化数据，不含原音频。
数据与接口

数据库（Postgres/Timescale）：
表：users, roles, students, classes, enrollments, sessions, events, event_rules, device_metrics, consents。
索引：events(sessionId, studentId, createdAt)，events(gin(text)) 便于检索；timescaledb 分区。
对象存储（S3 兼容）：
路径：audio/{sessionId}/{eventId}.m4a，AES-256 客户端加密；KMS 管理密钥。
实时通道：
NATS/MQTT 主题：class/{sessionId}/events、device/{id}/metrics。
API（REST/GraphQL示例）：
POST /sessions 开始/结束课堂；POST /events 上报/修订；GET /reports?classId=..&range=..；GET /students/{id}/summary；WebSocket /realtime?sessionId=..。
安全与合规

最小化原则：默认仅上传结构化事件；音频本地留存，除非为重识别/质检且需显式开启。
端到端加密：TLS1.2+；端侧密钥 Secure Enclave/Keystore；音频与导出报表加密存储。
身份与权限：SSO + RBAC（Teacher, Admin, Parent）；家长需监护同意绑定；操作审计日志全链路记录。
数据留存：可配置保留期（例如事件2年、音频30天）；一键导出与删除，满足数据主体权利。
性能与成本

端侧预算（中端安卓）：RNNoise+VAD CPU <10%；Whisper tiny 实时1×、small 0.6–0.8×；单节电量消耗<8%。
云端预算（每万学生/月）：
基础：Postgres + 对象存储 + NATS ≈ 数百元级。
云STT兜底：仅低置信样本（<10%片段），按千小时计费控制在可预期区间；支持阈值与配额。
降本策略：离线优先；夜间批处理；重识别采样限额；多级缓存与冷存储。
可观测性与质量

指标：唤醒/误唤醒、ASR置信度分布、端侧延迟、事件修订率、云调用频次与单价。
日志：端侧环形日志本地保留24–48小时；云端集中式日志与告警（Grafana/Prometheus）。
测试：合成与真实噪声回放基准；金标集（不同口音/噪声/姓名）准确率跟踪；暗发布与A/B模型灰度。
技术选型

客户端：Flutter 3.x；Native 插件：Porcupine/Precise、Silero VAD（TFLite）、RNNoise（C/C++/FFI）、Whisper.cpp（ggml/gguf）。
后端：FastAPI（Python）或 NestJS（Node）；Postgres + Timescale；NATS/Supabase Realtime；MinIO/S3。
认证：Keycloak 或 AWS Cognito；对象存储加密与KMS。
报表：DuckDB/ClickHouse（离线统计）+ Pandas/Polars 生成 PDF。
里程碑与交付

M0–M1：需求与隐私评审、数据模型/接口契约、采样与评测基线建立。
M1–M2：MVP（本地唤醒+VAD+Whisper 端侧识别+事件入库+大屏实时显示）；Android优先。
M2–M3：iOS 适配（音频后台模式与策略）；家长端摘要页；后台首版统计。
M3–M4：规则引擎、主动学习闭环、模型灰度与遥测；云STT兜底与成本控制面板。
M4–M6：报告自动化、数据合规完善、多校试点与性能优化（端侧算力自适应）。
风险与规避

iOS 后台录音限制：采用“音频后台模式+前台提示”，必要时改为“轻触唤醒+短时窗口”；评估审核合规文案。
嘈杂环境叫名：坚持“固定唤醒词+窗口内叫名”，避免“姓名即唤醒”的高误触；大屏或手表端提供物理快捷键。
名字多音与同音：拼音限域+班级名单+模糊匹配+二次确认，减少错标。
设备碎片化：模型动态选择与降级路径（Vosk兜底），云兜底置信阈值开关。
团队与分工

端侧算法（音频/ASR/NLU）、移动端（Flutter+Native 插件）、后端（API/数据/实时）、前端（大屏/后台/家长）、数据工程与报表、SRE/安全合规、PM/教学教研顾问。
MVP 待办清单

端侧：Porcupine 唤醒词（“开始记录”）、Silero VAD、Whisper.cpp tiny.zh、姓名词典后处理、事件本地存储与同步。
云端：Auth + POST /events + GET /realtime、Postgres + MinIO、基础仪表盘。
大屏：实时订阅与可视化（学生卡片、事件滚动）。
报告：班级摘要、学生 TopN 表扬/关注、导出。
Windows 端定位

使用场景：教室主机/笔记本大屏展示 + 可作为采集备份；部分教师仅有 PC 环境时充当主采集端。
目标指标：端侧延迟≤300ms（VAD+唤醒+缓冲），短句转写≤1.2s；误唤醒≤0.3/小时；离线可用率≥99%；课堂整节 CPU 占用≤25%，内存≤500MB。
应用形态

教师桌面应用：系统托盘常驻，唤醒词监听；主窗体展示转写与事件编辑、快捷标签；可独立上报事件。
教室看板（Kiosk）：全屏展示学生状态墙与即时提示；扫码配对课堂；受策略锁定（禁止切出/休眠）。
后台守护：可选 Windows Service 运行唤醒与录音（看板机无人值守时），UI 作为前端壳与配置入口。
技术选型（推荐优先）

UI 与多端复用：Flutter Windows（最大化与手机端组件复用；单一代码栈）。
原生能力封装：C/C++ 动态库 + Flutter FFI 插件，统一接入音频、VAD、RNNoise、唤醒、Whisper。
备选方案（按需）：Electron（前端上手快，体积大）、Tauri（体积小、Rust 生态强，需重建插件层）。若选备选，仍沿用相同本地推理库。
音频链路（Windows）

采集：WASAPI Shared 模式，16 kHz/16-bit/mono，帧长 10ms；环形缓冲保留唤醒前 2–3s。
降噪：RNNoise（C/C++）在 10ms 帧级处理，目标增益 < 8 dB，避免过抑制。
VAD：WebRTC VAD 或 Silero VAD（ONNX Runtime CPU），门限自适应（环境噪声升高自动提高触发阈值 ~10–15%）。
唤醒：Porcupine Windows SDK（优选）或 Mycroft Precise（可自训）；策略为“固定唤醒词→限定窗口内识别姓名+动作”。
STT：whisper.cpp（gguf）本地离线；默认 tiny/small distil 量化模型，按设备算力动态切换。
事件生成：转写→实体抽取（姓名/动作）→规则引擎映射结构化事件（去重/合并/计分）。
推理加速与兼容

CPU 加速：whisper.cpp + OpenBLAS；或 faster-whisper（CTranslate2）CPU（需 Python 运行时时谨慎打包）。
NVIDIA GPU（可选）：whisper.cpp CUDA 构建或 CTranslate2 CUDA；老机型回退 CPU。
Intel 平台（可选）：OpenVINO Whisper 端侧推理以降低 CPU 占用。
ONNX Runtime：承载 Silero VAD；如未来接入 ONNX 版 ASR，可启用 DirectML 做 GPU 加速（可按机型白名单放开）。
插件与模块划分（Flutter Windows）

plugin_audio_win：WASAPI 采集、设备热插拔监听、格式转换、环形缓冲。
plugin_denoise：RNNoise 帧处理（C 接口），参数可调。
plugin_vad：WebRTC/Silero VAD 封装，输出语音段切片。
plugin_wakeword：Porcupine/Precise 统一接口，支持多唤醒词与阈值配置。
plugin_whisper：whisper.cpp 推理线程池、热词后处理（姓名词典 + 拼音模糊匹配 + 语言模型重排）。
plugin_rules：事件规则引擎（去重、计分、通知策略）。
plugin_sync：加密缓存 + 增量同步 + WebSocket/MQTT 实时通道。
本地存储与同步

缓存：SQLite（事件、学生名单、模型与配置版本），音频片段磁盘缓存（AES-256 客户端加密）。
同步：网络可用时与云端增量同步，冲突解决“教师端编辑优先”；看板仅订阅课堂会话实时流。
云兜底 STT（可开关）：低置信片段（如 <0.6）匿名化截取 2–5s 上传重识别；控制每日配额与单价报警。
部署与运维

安装包：MSIX（企业分发/商店）或 MSI（WiX Toolset/NSIS）；代码签名（EV 证书）。
自启动与权限：开机自启（任务计划/注册表 Run）；麦克风权限检测与引导；教室机用 Assigned Access/Kiosk 模式。
更新：应用内更新检查 + 增量包；或 MSIX 分发通道。
监控：本地日志（环形，24–48h）、Windows Event Log、崩溃上报（Sentry）；采集 CPU/内存/延迟/误触率上送。
安全与合规（Windows 要点）

端到端 TLS；本地敏感缓存加密；对象存储加密；密钥在 Windows DPAPI/凭据库中保护。
账号与 SSO：支持 Azure AD/学域账号登录；RBAC 控制教师/管理员权限。
数据最小化：默认不上传原始音频；仅结构化事件，同步音频需显式开启并设保留期（如 30 天）。
与其他端协同

教师手机为主采集时：Windows 看板订阅同一 sessionId 的实时事件流。
Windows 作为备采集：冲突避免策略（同一会话仅一端上报音频转写，其余端只做显示/校对）。
模型与配置：统一版本管理与灰度下发；端上按硬件能力挑选模型规格。
性能基线与目标（典型 i5-8250U/8G）

RNNoise+VAD：CPU 6–10%。
Whisper tiny（CPU OpenBLAS）：实时 1.0× 左右；small（distil）0.5–0.8×。
CUDA（MX150/GTX1650 级）：small 实时可达 1.0× 附近。
整体内存占用：tiny ~250–350MB，small ~450–600MB。
测试与验收

场景回放：安静/中噪/嘈杂三档录音回放；姓名库（50–100 人）、多口音（金标对齐）。
指标验收：唤醒准确率≥95%（安静≥98%）；误触≤0.3/小时；本地 ASR ≥90%，兜底后≥95%。
稳定性：运行 2×45 分钟课时不崩溃，资源无明显爬升；设备热插拔自动恢复。
兼容性：Win10/11，x64；无管理员权限也可安装与运行（除 Service 模式）。
实施里程碑（Windows 专项，8–10 周）

W1：项目脚手架（Flutter Windows）+ 音频采集（WASAPI）+ 环形缓冲。
W2：RNNoise 与 VAD 接入，端到端语音段输出。
W3：Porcupine 唤醒集成，阈值自适应与多唤醒词；小范围口音样本测试。
W4：whisper.cpp 集成与模型管理（tiny/small），姓名词典后处理；事件生成入库。
W5：看板（Kiosk）模式与实时订阅；扫码配对课堂；离线缓存与增量同步。
W6：安装包（MSIX/MSI）、自启/托盘/服务模式、日志与监控；性能调优与验收。
W7–W8：灰度发布，A/B 指标对比（手机端 vs Windows 端），优化阈值与规则；文档与运维手册完善。
W9–W10（可选）：CUDA/OpenVINO 加速通道，云兜底接入与费用策略面板。
风险与对策

老旧机型性能不足：自动降级 tiny + 降噪/VAD 简化；必要时仅做“唤醒→上云兜底”。
误触与漏唤醒：环境噪声自适应阈值+固定唤醒词策略；语音按钮/快捷键兜底。
设备热插拔/权限丢失：设备变更监听与自动重试；权限健康检查与一键修复引导。
IT 管控冲突（企业域策略）：与校方 IT 协调白名单（麦克风/自启/服务/防火墙端口）。