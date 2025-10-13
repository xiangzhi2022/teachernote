# Android 端 M0–M1 Checklist

> 负责人：Agent Client Zhao  
> 最近更新：2025-09-29

## 录音规格核对
- 确认 Flutter 录音插件输出 **16 kHz / 16-bit PCM / 单声道**；若插件仅支持 44.1 kHz，可在本地转换后再写入缓存。
- 预期输出格式：`PCM16LE` 原始流或 WAV；与 Audio Chen 对齐缓冲策略（2–3 秒前滚）。
- 验证录音文件落库路径、文件名规范（`sessionId_timestamp.wav`）。
- 测试录音时音量、裁剪情况，确保不会出现 0 填充或静音片段。

## 后台保活计划
- 采用 Foreground Service + Notification（Android 10+），确保录音不中断。
- 补充 `WorkManager` / `AlarmManager` 唤醒策略，避免 Doze 模式停止。
- 权限提示流程：`RECORD_AUDIO`、`FOREGROUND_SERVICE`、`POST_NOTIFICATIONS`（Android 13+）。
- 验证在息屏、切换 App、蓝牙/耳麦等场景下维持录音。

## 功耗测试计划
- 工具：`adb shell dumpsys batterystats`、`Battery Historian`，或硬件电量监测。
- 场景：
  1. 静默录音 45 min（无事件触发）。
  2. 教师授课样本播放 + 录音 45 min（含唤醒词）。
  3. 小组讨论样本播放 + 录音 30 min。
- 目标：45 min 电量跌幅 <8%，表面温升可接受。
- 记录数据：起止电量、CPU/GPU 占用、平均功耗 (mAh)、温度曲线。

## 事件同步与缓存
- 录音片段缓存：AES-256 加密（待 Security Qiao 策略）；本地保留 30 天。
- Detections 上传：批量 vs. 实时策略评估；考虑弱网重试与去重。
- 与 Backend Wu 对齐 `/events` API 字段映射与异常处理。

## 交付物
- APK MVP（后台保活 + 事件上报）。
- 功耗测试报告（Excel 或 Markdown）。
- 权限与录音流程文档（包含截图）。
- 问题清单 & 迭代计划。
