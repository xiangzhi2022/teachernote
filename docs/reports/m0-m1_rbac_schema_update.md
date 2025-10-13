# M0–M1 RBAC & Schema Update (2025-09-30)

## 提交摘要
- 更新 `docs/api/rbac_matrix.md`，明确 Teacher/Admin/Parent 权限矩阵与审计要求。
- 新增 `docs/api/events_schema.md`，记录最新的 classroom_events 表字段、约束、索引及迁移编号。
- 同步更新 `TimescaleDB/README.md` 关键章节（API 样例、客户端脚本、验证规则）以使用 `sessionId`/`actionType`/`asrConfidence` 等最新字段命名。
- 执行并通过以下测试：
  - `pytest tests/services/test_api.py`
  - `pytest tests/services/test_repository.py`
  - `pytest tests/services/test_service.py`
  - `pytest tests/pipelines/test_audio_pipeline.py`
  - `pytest tests/test_smoke.py`

## 后续提醒
- TimescaleDB 长文档（例如 `TimescaleDB/README.md`）仍使用旧字段命名，需在后续批次统一替换。
- Taskmaster 已同步至最新状态；若有额外变更，请在此文件追加记录以替代 Slack 日报。
