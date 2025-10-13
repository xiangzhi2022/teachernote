# 事件字段映射（AudioDetection → ClassroomEvent）

| AudioDetection 字段 | ClassroomEvent 字段 | 描述 | 备注 |
| --- | --- | --- | --- |
| `event_type` (`ActionType`) | `action_type` | 标准课堂动作（speech / wake_word / praise …） | 端到端枚举校验 |
| `transcript` | `text` | 转写文本 | Whisper/Vosk 输出，UTF-8 |
| `confidence` | `asr_confidence` | 事件置信度 | 0–1，摄取前做范围校验 |
| `teacher_id` | `teacher_id` | 教师标识 | 非空，来自会话上下文 |
| `class_id` | `class_id` | 班级标识 | 非空，来自会话上下文 |
| `student_id` | `student_id` | 学生标识 | 可空，点名或关注事件填充 |
| `action_value` | `action_value` | 行为细化值（如“3次回答”） | 可空，规则引擎写入 |
| `visibility_scope` | `visibility_scope` | 可见范围（teacher_only/staff/guardian） | 控制看板与家长摘要 |
| `start_index` | `start_index` | 帧索引（起始） | 20 ms 帧编码 |
| `end_index` | `end_index` | 帧索引（结束） | 当前阶段与 start 相同 |
| `start_ms` | `start_ms` | 开始毫秒时间戳 | `index * frame_duration_ms` |
| `end_ms` | `end_ms` | 结束毫秒时间戳 | `start_ms + frame_duration_ms` |
| `audio_reference` | `audio_ref` | 音频片段引用 ID | 本地缓存 → S3 上传 |
| `metadata` | `metadata` | 附加指标（energy、buffer_* 等） | JSONB/JSON 存储 |

## Timescale 表结构建议

- 主键：`id` 自增；常用查询索引 `session_id, created_at`、`class_id, created_at`。
- 约束：`action_type`、`visibility_scope` CHECK 枚举，`asr_confidence` 0–1。
- GIN：`metadata`（JSONB）用于能量阈值、标签检索。

## 入库流程

1. `AudioPipeline` 输出 `AudioDetection` 列表（若端侧缺 teacher/class，使用 `unknown` 占位，客户端补齐）。
2. API `/events` 校验 DetectionPayload → 转换为 `ClassroomEvent` dataclass。
3. `EventIngestService` 批量写入 Timescale/SQLite，返回 `storage_ids` 并通过 NATS/WebSocket 广播。
4. 状态墙、家长摘要依据 `visibility_scope` 策略过滤可见事件。

## TODO（Backend Wu × Audio Chen）

- 确认 `metadata` 字段白名单（energy、stt_window_ms、buffer_* 等）。
- 定义事件 ID 生成策略（session 内自增或哈希）。
- 补充 Timescale/SQLite 迁移脚本示例查询，并与 RBAC 审计流程同步。
