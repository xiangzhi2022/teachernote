# TimescaleDB 文档字段更新计划

## 目标
- 将 `TimescaleDB/README.md` 中的旧字段命名（如 `event_type`, `transcript`, `confidence`, `audio_reference` 等）重命名为最新 Schema 对齐的字段（`action_type`, `text`, `asr_confidence`, `audio_ref`, `teacher_id`, `class_id`, `visibility_scope` 等）。
- 统一示例、API 说明、查询片段与表结构描述，确保与 `docs/api/events_schema.md`、`docs/api/event_field_mapping.md` 保持一致。

## 受影响文件
- `TimescaleDB/README.md`（当前检测到旧字段：`event_type` 多处出现；其他字段待全文复核）。
- 其他 Timescale 相关手册（若存在）需在复核时一并纳入。

## 拟定步骤
1. **字段映射确认**：
   - `event_type` → `action_type`
   - `transcript` → `text`
   - `confidence` → `asr_confidence`
   - `audio_reference` → `audio_ref`
   - 新增字段说明：`teacher_id`, `class_id`, `student_id`, `visibility_scope`, `action_value`
2. **内容替换**：
   - 表结构、示例 JSON、SQL 查询、API 说明全面替换。
   - 更新文档中角色/可见性描述，引用 `rbac_matrix` 与最新 schema。
3. **验证**：
   - 对照 `docs/api/events_schema.md`、`docs/api/event_field_mapping.md` 逐项核对。
   - 请相关团队 review（Backend、Data、Audio）确认无遗漏。
4. **记录结果**：
   - 在本文件中追加“更新完成”记录，包括日期、责任人、关键 diff。

## 后续动作
- 完成字段替换后，建议在 Taskmaster 中创建对应任务并标记完成。
- 若未来 Schema 再次调整，请优先回查此映射表以减少重复工作。

## 2025-09-30 更新记录
- 已在 `TimescaleDB/README.md` 中替换 API 示例、客户端脚本与验证规则，统一使用 `sessionId`/`detections`、`actionType`、`classId`、`asrConfidence`、`audioRef` 等新字段。
- curl/Python 示例、错误提示及手动测试脚本已同步更新；遗留的 SQL 片段也改为 `action_type`、`class_id` 等最新列名。
- 后续持续关注 Timescale 章节的性能/容量配置段落，必要时补充 `visibility_scope`、`teacher_id` 等字段的索引策略说明。
