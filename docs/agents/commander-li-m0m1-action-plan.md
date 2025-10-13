# Commander Li — M0–M1 行动计划

## 总览
- **当前目标**：完成端侧语音管线 MVP、事件入库骨架、Android 采集端 MVP，并在试听课堂前达成延迟 ≤300 ms / 唤醒准确率 ≥95%。
- **最新状态**：端侧流水线已完成基础串联（fallback 模式），教师/讨论/静默延迟平均 65/113/31 ms；后端与客户端尚未接入实链路。
- **关键风险**：RNNoise/Silero/Porcupine 模型未集成、事件写库缺少闭环、客户端后台保活与权限流程未验证、跨团队协调尚未开展。

## 本周行动（Week 1）
| 序号 | 工作项 | Owner | 交付内容 | 依赖 |
| --- | --- | --- | --- | --- |
| 1 | 拉通跨团队例会 | Commander Li | 30min 例会纪要，收敛 M0 指标 & 责任人 | — |
| 2 | 模型依赖准备 | Audio Chen | 下载/编译 RNNoise、Silero、Porcupine；更新 `requirements/audio.txt` 与加载逻辑 | DevOps 支持 GPU/CPU 驱动 |
| 3 | 事件 Schema 对齐 | Backend Wu × Audio Chen | `AudioDetection → ClassroomEvent` 字段映射、SQLite/Timescale upsert 策略文档 | 数据模型确认 |
| 4 | Android 采集需求确认 | Client Zhao × Audio Chen | 录音格式规范（16 kHz/16-bit PCM）、权限弹窗、功耗测试 checklist | — |
| 5 | 指标基准追踪 | Commander Li | `docs/perf/audio_metrics.csv` 周更新、差异分析邮件 | collect 脚本输出 |

## 下周行动（Week 2）
| 序号 | 工作项 | Owner | 交付内容 | 前置 |
| --- | --- | --- | --- | --- |
| 6 | 流水线集成测试 | Audio Chen | `pytest tests/pipelines -k audio` + 真机延迟对照（启用模型） | 任务 2 |
| 7 | 事件入库 PoC | Backend Wu | FastAPI/NATS 接口、Timescale 表结构、示例入库脚本 | 任务 3 |
| 8 | Android MVP 打包 | Client Zhao | APK（后台保活、事件上报）、功耗报告 | 任务 4 |
| 9 | 安全评审准备 | Security Qiao | 音频加密、密钥分发、录音保留策略草稿 | 任务 7 |
| 10 | 试听课堂彩排 | Commander Li | 场景脚本 + checklist（指标、风险、回滚） | 任务 6–9 |

## 指标与检查点
- **端侧延迟**：启用真实模型后，教师/讨论场景需 ≤150 ms；静默场景误触发 <2%。
- **事件入库**：Transcription → `ClassroomEvent` 字段完整率 100%，Timescale 写入延迟 ≤100 ms。
- **客户端功耗**：Android 背景运行 45 min 电量跌幅 <8%。
- **安全合规**：音频缓存加密（AES-256）、密钥存储于 Secure Enclave/KeyStore。
- **例会节奏**：每周例会 + 周中指标同步邮件。

## 风险与应对
| 风险 | 等级 | 影响 | 缓解措施 |
| --- | --- | --- | --- |
| 模型编译/部署阻塞 | 高 | 延迟指标无法达成 | 预留 fallback + 预约 DevOps 支援，必要时采用 Whisper.cpp 量化备选 |
| 客户端权限/功耗超预期 | 中 | 无法达成后台保活目标 | 与 Client Zhao 联调、提供功耗脚本与最小化采样策略 |
| 事件 Schema 迭代频繁 | 中 | 端后端对接延迟 | Commander Li 主导 Schema 冻结会议，每次改动配套迁移脚本 |
| 安全合规审查延后 | 低 | M0 审批风险 | 及早准备加密策略、与 Security Qiao 对齐审计需求 |

## 下一步里程碑
- **Week 3**：完成试听课堂试点（含指标验证）、整理风控清单、准备 M0 评审材料。
- **Week 4**：评审通过后切换到 M2 准备（iOS、家长摘要、状态墙）。
