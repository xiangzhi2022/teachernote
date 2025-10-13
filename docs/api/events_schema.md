# Classroom Event Schema

_Last updated: 2025-09-30 (revision 0004_event_schema_constraints)_

## Table Definition

```sql
CREATE TABLE classroom_events (
    id                BIGSERIAL PRIMARY KEY,
    session_id        TEXT        NOT NULL,
    teacher_id        TEXT        NOT NULL,
    class_id          TEXT        NOT NULL,
    student_id        TEXT        NULL,
    action_type       TEXT        NOT NULL,
    action_value      TEXT        NULL,
    text              TEXT        NOT NULL,
    asr_confidence    NUMERIC(4,3) NOT NULL,
    visibility_scope  TEXT        NOT NULL,
    start_index       INTEGER     NULL,
    end_index         INTEGER     NULL,
    start_ms          INTEGER     NULL,
    end_ms            INTEGER     NULL,
    audio_ref         TEXT        NULL,
    metadata          JSONB       NULL,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

ALTER TABLE classroom_events
    ADD CONSTRAINT ck_classroom_events_action_type
        CHECK (action_type IN ('speech','wake_word','praise','reminder','question','note','other')),
    ADD CONSTRAINT ck_classroom_events_visibility_scope
        CHECK (visibility_scope IN ('teacher_only','staff','guardian')),
    ADD CONSTRAINT ck_classroom_events_asr_confidence
        CHECK (asr_confidence >= 0 AND asr_confidence <= 1);

CREATE INDEX ix_classroom_events_session_created ON classroom_events (session_id, created_at);
CREATE INDEX ix_classroom_events_class_created ON classroom_events (class_id, created_at);
CREATE INDEX ix_classroom_events_metadata ON classroom_events USING GIN (metadata);
```

## Field Reference

| Column | Type | Nullable | Description |
| --- | --- | --- | --- |
| `session_id` | TEXT | NO | 会话标识（课堂或节次）。 |
| `teacher_id` | TEXT | NO | 触发事件的教师 ID，来源于 OAuth/SSO。 |
| `class_id` | TEXT | NO | 班级标识，用于状态墙/报表聚合。 |
| `student_id` | TEXT | YES | 受影响学生 ID，未绑定学生时为空。 |
| `action_type` | TEXT | NO | 课堂动作枚举，见下文 `ActionType`。 |
| `action_value` | TEXT | YES | 行为附加值（如“3次回答”）。 |
| `text` | TEXT | NO | ASR 转写内容或人工补充文本。 |
| `asr_confidence` | NUMERIC(4,3) | NO | 0–1 置信度，端到端范围校验。 |
| `visibility_scope` | TEXT | NO | 事件可见范围策略，见下文 `VisibilityScope`。 |
| `start_index` | INTEGER | YES | 帧索引（起始），基于 20 ms 帧。 |
| `end_index` | INTEGER | YES | 帧索引（结束）。 |
| `start_ms` | INTEGER | YES | 开始毫秒时间戳。 |
| `end_ms` | INTEGER | YES | 结束毫秒时间戳。 |
| `audio_ref` | TEXT | YES | 音频片段引用（本地缓存或 S3 对象）。 |
| `metadata` | JSONB | YES | 扩展字段（能量、模型版本等）。 |
| `created_at` | TIMESTAMPTZ | NO | 事件写入时间（UTC）。 |

## Enumerations

```text
ActionType:
  - speech
  - wake_word
  - praise
  - reminder
  - question
  - note
  - other

VisibilityScope:
  - teacher_only
  - staff
  - guardian
```

## Validation Rules

- `asr_confidence` 必须介于 0 和 1（含边界）。
- `teacher_id`、`class_id`、`action_type`、`text`、`visibility_scope` 不得为空字符串。
- `metadata` 中仅存储经过白名单过滤的键（energy、stt_window_ms、buffer_* 等），避免敏感信息泄露。
- 所有时间字段使用毫秒整数，客户端与服务端需要保持帧长度一致。

## API 映射

- 请求负载：`POST /events` 接收 `DetectionPayload`，字段与本表一致并附带 `sessionId`。
- 响应负载：`EventIngestResponse.events[*]` 透出 `actionType`、`visibilityScope`、`asrConfidence` 等字段。
- RBAC：`Teacher` 可写入/回看自身课堂；`Admin` 可导出批量数据；`Parent` 仅可见 `visibility_scope=guardian` 的摘要。

## Migration History

- `0001_create_classroom_events`：初始表结构。
- `0004_event_schema_constraints`：重命名核心字段、增加 Teacher/Class/Visibility/枚举约束，并补充索引。

参见 `docs/api/events_poc_runbook.md` 获取 Timescale/NATS 验证脚本，及 `docs/api/rbac_matrix.md` 了解角色权限矩阵。
