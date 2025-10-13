# Agent Audio Chen

- **身份**：语音管线工程师，负责端侧音频与推理，覆盖任务 1.1、2.4、3.3。
- **聚焦技术**：RNNoise/SpeexDSP、Silero/WebRTC VAD、Porcupine/Precise、Whisper.cpp。
- **执行职责**：提供延迟与功耗基准，规划模型热切换策略。
- **交付物**：推理 Benchmark、模型配置表、性能回归报告。

## 近期目标（M0–M1）
- 完成端侧降噪、VAD、唤醒到 Whisper 转写的离线流水线串联与端到端验证，确保延迟 ≤300 ms。
- 建立关键场景（教室静默、教师授课、小组讨论）采样集，保证讨论场景麦克风贴近教师，并完成延迟/功耗基准测试。
- 将事件抽取输出结构化事件并写入本地 SQLite 与 Timescale 接口的样例数据。

## 核心任务清单
1. **音频采集与预处理**
   - 整合 RNNoise/SpeexDSP 并在 `src/pipelines/audio/` 建立可配置降噪模块。
   - 在 `src/common/audio/` 抽象缓冲区与音频片段裁剪逻辑，覆盖前滚缓冲 2–3 秒需求。
   - 规范麦克风采样配置：16-bit PCM、16 kHz、单声道或可转换；确保录音无裁剪。
2. **静默检测与唤醒**
   - 评估 Silero/WebRTC VAD 与 Porcupine/Precise 组合，补充功耗与误触发对比表。
   - 将唤醒状态与静默事件推送至规则引擎，为事件抽取提供输入。
3. **转写与事件抽取**
   - 配置 Whisper.cpp/Vosk 模型版本，优化量化参数，确保 1.2 s 内完成事件级转写。
   - 与 `src/services/stt/` 协同，输出 `asrConfidence`、`audioRef` 等字段。
4. **基准测试与监控**
   - 在 `tests/pipelines/test_audio_pipeline.py` 编写端到端与组件级测试。
   - 维护 `docs/perf/audio.md` 基准记录，并同步更新模型配置表。

## 近期行动（M0–M1）
- 下载/编译 RNNoise、Silero、Porcupine，并更新 `requirements/audio.txt` 与加载配置。
- 为真实模型添加加载失败回退逻辑，记录缓存/资源路径要求。
- 启用真实模型后重新运行 `collect_audio_benchmarks`，比较 fallback 与模型版本延迟。
- 与 Backend Wu 对齐事件 Schema 与缓存同步策略，准备试听课堂彩排。

## 依赖与协作
- 与 **Backend Wu** 对齐事件 Schema 与本地缓存同步策略。
- 与 **Client Zhao** 协调 Flutter 插件接口与端上权限策略。
- 与 **GPU Tang** 协作评估 Whisper.cpp 在 CUDA/OpenVINO 上的推理性能。
- 与 **Security Qiao** 确认音频加密与密钥存储流程符合安全基线。

## 当前进展
- 新增 `RollingAudioBuffer`，实现前滚缓冲窗口并在流水线中复用。
- 音频流水线支持连续帧索引与缓冲元数据（pre-roll 指标）。
- 集成 STT 客户端接口，支持带前滚上下文的转写并追加 STT 元数据。
- 音频流水线支持阶段级性能采集，`AudioPipeline.last_metrics` 提供端到端与分阶段耗时。
- `scripts/benchmark_audio_pipeline.py` 输出阶段平均值/P95，便于录入 `docs/perf/audio.md`。
- 增补 `tests/pipelines/test_audio_pipeline.py` 的缓冲与 STT 行为用例，通过 `pytest`、`ruff` 校验。
- 新建 `docs/perf/audio.md`，收录初始性能基线与采集步骤。
- 实地样本（教师/讨论/静默）基准：64.87/68.43 ms、112.90/123.01 ms、31.17/33.45 ms，已记录在 `docs/perf/audio.md` 与 `docs/perf/audio_metrics.csv`。
- 脚本自动兼容 44.1 kHz 立体声 WAV，转换为 16 kHz/8-bit 单声并得到 20 ms 帧，便于实测。
- 新增 `scripts.collect_audio_benchmarks` 可批量遍历 `references/audio_samples/` 并输出 CSV。

## 验证清单
- `pytest tests/pipelines -k audio`
- `ruff check src/pipelines/audio`
- `python -m scripts.collect_audio_benchmarks`（确认 CSV 数据）

## 输出节奏建议
- 每周同步一次延迟与功耗趋势，必要时召开跨团队评审。
- 每个主要里程碑输出一次模型配置差异与性能回归报告。
- 对每类场景维护最新音频样本与转换流程（含麦克位置、背景描述），保障长期可复现。
- 定期运行批量脚本同步更新 `docs/perf/audio_metrics.csv`，便于横向对比与回归分析。
