# M0–M1 多 Agent 协同计划

> 更新时间：2025-09-29

## 时间轴概览
- **Week 1（当前周）**：完成模型依赖准备、事件 Schema 对齐、Android 采集规格确认、指标例会。
- **Week 2**：端侧流水线启用真实模型、事件入库 PoC、Android MVP 打包、试听课堂彩排。

## 关键里程碑
| 里程碑 | 截止 | Owner | 验收标准 |
| --- | --- | --- | --- |
| 模型依赖完备 | Week 1 周中 | Audio Chen | RNNoise/Silero/Porcupine 可加载，`requirements/audio.txt`/缓存路径更新 |
| 事件 Schema 冻结 | Week 1 周末 | Backend Wu × Audio Chen | `AudioDetection→ClassroomEvent` 映射文档 + Timescale 表定义 |
| Android 采集规格确认 | Week 1 周末 | Client Zhao | 录音格式、权限弹窗、功耗测试 checklist 发布 |
| 端到端延迟回归 | Week 2 周中 | Audio Chen | 启用真实模型后教师/讨论延迟 ≤150 ms，静默误触<2% |
| 事件入库 PoC | Week 2 周中 | Backend Wu | FastAPI/NATS/Timescale 流程演示 + 自动化测试用例 |
| 安卓 MVP 打包 | Week 2 周末 | Client Zhao | APK（后台保活+事件上报）+ 功耗报告 |
| 安全策略草案 | Week 2 周末 | Security Qiao | 音频加密、密钥分发、日志要求草稿 |
| 试听课堂彩排 | Week 2 周末 | Commander Li | 场景脚本 & checklist 完成，彩排效果合格 |

## Agent 行动清单

### Commander Li（PM）
- 周一召开跨团队 Kickoff，确认本文件内容并记录会议纪要。
- 每周五更新 `docs/perf/audio_metrics.csv`，将延迟/功耗趋势同步至邮件组。
- 跟进风险：模型依赖、客户端功耗、事件 Schema 变更；必要时召集临时评审。

### Audio Chen（语音）
- 安装/编译 RNNoise、Silero、Porcupine，补充加载失败回退策略。
- 更新 `src/pipelines/audio/integrations.py` 支持模型路径配置，记录于 `requirements/audio.txt`。
- 在 `tests/pipelines/test_audio_pipeline.py` 添加启用真实模型的集成测试（可 mock）。
- 重新跑 `collect_audio_benchmarks`，对比 fallback vs. 模型版本，将结果追加到 CSV。

### Backend Wu（后端）
- 与 Audio Chen 定稿事件 Schema，更新 `src/services/events/models.py` 与数据库迁移脚本。
- 编写 FastAPI/NATS demo（可放于 `src/services/api/example_pipeline.py`），演示事件入库。
- 在 `tests/services/test_api.py` 新增事件 ingest 用例；确认 Timescale/SQLite 同步策略。

### Client Zhao（客户端）
- 根据 `docs/perf/audio.md` 采样要求，校验 Flutter 录音插件是否满足 16 kHz/16-bit 单声。
- 起草功耗测试脚本（adb + batterystats），并附录于 `docs/client/release_notes.md`。
- 评估后台保活、权限弹窗、录音存储路径，与 Audio Chen 对齐缓存同步策略。

### Security Qiao（安全）
- 制定音频加密与密钥管理方案（Secure Enclave/KeyStore + AES-256）。
- 审查事件访问日志需求，制定审计 log schema；与 Backend Wu 协调。
- 评估录音保留 30 天策略的合规风险，并编写初版整改清单。

### Additional Agents
- **Data Sun**：准备 Timescale/ClickHouse 表，确保事件写入后可直接用于报表。
- **GPU Tang**：预研 Whisper.cpp CUDA/OpenVINO 部署路径，提供 Week 2 可用基准脚本。
- **QA Zhou**：设计端到端测试骨架，覆盖语音触发→事件上报→后端入库流程。

## 跟踪方式
- Commander Li 维护任务白板（Taskmaster `M0–M1` 条目），每周至少更新一次状态。
- 每次基准测试或 PoC 需将结果同步至 `docs/perf/audio_metrics.csv` 或相应 docs。
- 所有跨团队文档（Schema、功耗、加密策略）统一归档于 `docs/` 下对应子目录。

