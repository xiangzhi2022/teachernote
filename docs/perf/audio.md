# 音频流水线性能基线

## 测试环境假设（M0）

- 设备：Android 教室终端（16 kHz / 20 ms 帧长，单声道 8-bit PCM）
- 模型：Whisper.cpp int4（默认）/ Vosk（低算力兜底）
- 管线：RNNoise → Silero/WebRTC VAD → Porcupine → RollingAudioBuffer → Whisper/Vosk
- 当前运行环境缺省可选原生库（RNNoise/Silero/PV），因此相关阶段以回退逻辑执行

## 最新延迟基准（2025-09-30）

| 场景 | 平均延迟 (ms) | P95 (ms) | 备注 |
| --- | --- | --- | --- |
| 默认样例（脚本内置） | 0.11 | 0.15 | `python -m scripts.benchmark_audio_pipeline 5`，用于环境连通性检查 |
| 教师独讲 | 67.62 | 69.88 | `references/audio_samples/teacher_monologue/teacher_monologue.wav`，原生库缺失时 VAD 为能量阈值 |
| 小组讨论 | 126.63 | 160.50 | `references/audio_samples/group_discussion/group_discussion.wav`，多人发声导致 P95 略高 |
| 静默监控 | 32.98 | 34.58 | `references/audio_samples/classroom_silence/classroom_silence.wav`，检出 393 个 `speech` 片段（静默误触偏高，需集成 RNNoise/Silero/PV 后复测） |

> **静默检测说明**：在缺省回退模式下，能量阈值会将静默帧标记为 `speech`，但未触发 `wake_word`。后续需在目标终端启用 RNNoise/Silero/PV 原生库，验证误唤醒率 <0.3 次/小时并更新本表。

## 采集记录

- 2025-09-29：RollingAudioBuffer + STT 接口改造完成，录制教师独讲/小组讨论/静默样本，初步跑通基准脚本。
- 2025-09-30：运行 `python -m scripts.collect_audio_benchmarks --root references/audio_samples --output docs/perf/audio_metrics.csv`，生成上表及 `audio_metrics.csv`。
- 2025-09-30：通过脚本确认静默样本产生 393 条 `speech` 片段，记录为缺省环境的误触参考；后续引入原生库后需复测并更新统计。

## 度量步骤

1. 在录制端确保原始音频为 16-bit PCM（44.1 kHz 或 48 kHz 立体声均可），麦克位置贴近教师。
2. 将音频样本放入 `references/audio_samples/<scene>/`，执行：
   ```bash
   python -m scripts.benchmark_audio_pipeline --file <path-to-wav> <repetitions>
   ```
   脚本会自动转换为 16 kHz / 8-bit 单声并按 20 ms 切片。
3. 记录 `Stage latency` 输出的各阶段平均值与 P95，确认端到端延迟 ≤300 ms，并将结果写入 CSV/文档。

## 批量汇总脚本

- 运行 `python -m scripts.collect_audio_benchmarks --root references/audio_samples --output docs/perf/audio_metrics.csv` 自动遍历场景目录并汇总指标。
- 生成的 CSV 包含总延迟与各阶段平均/P95 可用于 Excel、监控面板或后续持续化基线。
