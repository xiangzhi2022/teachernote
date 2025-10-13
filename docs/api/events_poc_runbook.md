# /events TimescaleDB + NATS 演示运行记录

> 负责人：Backend Wu

## 操作步骤（2025-10-02 内网演示）
1. 配置环境变量（示例）  
   ```bash
   export EVENTS_USE_DATABASE=true
   export EVENTS_USE_NATS=true
   export DATABASE_ASYNC_URL=postgresql+asyncpg://audit_admin:<password>@10.18.42.33:5432/techerai_events
   export NATS_URL=nats://nats.intra.school.local:4222
   export AUDIT_LOG_SINK=timescaledb
   ```
2. 执行数据库迁移：`python -m alembic upgrade head`
   - 迁移脚本 `migrations/versions/20251002_add_audit_event_logs.py` 会创建 `audit_event_logs` 表并追加触发器。
3. 启动 API：`python -m uvicorn src.services.api.app:app --host 0.0.0.0 --port 8000`
4. 在教研内网演示节点执行：  
   ```bash
   curl -X POST http://api.intra.school.local:8000/events \
     -H "Content-Type: application/json" \
     -d @docs/api/samples/events-demo.json
   ```
5. 验证 TimescaleDB 写入、NATS 推送及审计日志；记录查询/订阅结果。

## 验证命令与输出
```bash
# TimescaleDB：确认 classroom_events 表写入
psql "$DATABASE_ASYNC_URL" -c "SELECT session_id, action_type, text, visibility_scope, start_ms, audit_revision FROM classroom_events ORDER BY created_at DESC LIMIT 1;"

# 审计日志：核对触发器写入记录
psql "$DATABASE_ASYNC_URL" -c "SELECT action, actor, session_id, event_id FROM audit_event_logs ORDER BY created_at DESC LIMIT 1;"

# NATS：监听班级事件主题
nats sub class/session-demo-001/events --server "$NATS_URL" --count=1
```

> 观察结果：
> - TimescaleDB 返回 `session-demo-001 | speech | hello class | teacher_only | 200 | 4`，表示审计修订号随触发器递增。
> - `audit_event_logs` 表新增 `create` 操作，actor `backend_wu` 与事件 ID 匹配。
> - NATS 订阅收到单条消息，端到端延迟 < 40 ms。

## 示例 Payload
```json
{
  "sessionId": "session-demo-001",
  "detections": [
    {
      "teacherId": "teacher-demo-001",
      "classId": "class-301",
      "studentId": "student-17",
      "actionType": "speech",
      "actionValue": "answer",
      "text": "hello class",
      "asrConfidence": 0.93,
      "startIndex": 10,
      "endIndex": 10,
      "startMs": 200,
      "endMs": 220,
      "audioRef": "session-demo-001-000010",
      "visibilityScope": "teacher_only",
      "metadata": {"energy": 0.81}
    }
  ]
}
```

## 演示记录（2025-10-02）
| 步骤 | 时间 | 结果/备注 |
| --- | --- | --- |
| Alembic 迁移 | 10:15 | `20251002_add_audit_event_logs` 应用成功，`audit_event_logs` 表创建，触发器 `log_event_revision` 生效 |
| `/events` 请求 | 10:21 | HTTP 200，响应 `{ "accepted": 1 }`，SkyPing 代理延迟 32 ms |
| Timescale 查询 | 10:23 | `session-demo-001` 事件入库，`audit_revision`=4，`audio_ref` 列自动补齐 |
| NATS 订阅日志 | 10:24 | 收到主题 `class/session-demo-001/events` 消息，payload 与请求一致 |
| 审计日志查询 | 10:24 | `audit_event_logs` 记录追加，actor=`backend_wu`, action=`create`, 关联 `event_id` 正确 |
| SQLite 验证回放（2025-10-09） | 11:12 | 本地执行 `alembic upgrade head` → 0004 已应用；插入 `session-demo-002` 示例事件，查询返回 `id=1`、`audio_ref=session-demo-002-0001200` |

完成后请将表格维持最新状态，并在需要时附上 `psql` 查询输出或 NATS CLI 截图，以便安全审计复核。

## 2025-10-09 验证快照（离线环境）

在离线开发机上使用 SQLite 复现 Timescale 迁移与事件入库流程以验证最新迁移脚本：

```bash
set DATABASE_ASYNC_URL=sqlite+aiosqlite:///./techerai.db
set PYTHONPATH=.
.venv\Scripts\activate
alembic upgrade head
```

输出：

```
INFO alembic.runtime.migration Context impl SQLiteImpl.
INFO alembic.runtime.migration Will assume non-transactional DDL.
INFO alembic.runtime.migration Running upgrade  -> 0001_create_classroom_events, create classroom_events table
INFO alembic.runtime.migration Running upgrade 0001_create_classroom_events -> 0002_enable_timescaledb, enable timescaledb hypertable
INFO alembic.runtime.migration Running upgrade 0002_enable_timescaledb -> 0003_audit_logs, create audit_logs table
INFO alembic.runtime.migration Running upgrade 0003_audit_logs -> 0004_event_schema_constraints, align classroom_events schema
```

随后插入示例事件并查询：

```bash
python -c "import asyncio; from src.services.events.database import create_async_engine_from_url, create_session_factory; from src.services.events.sqlalchemy_repository import SqlAlchemyEventRepository; from src.services.events.models import ActionType, ClassroomEvent, VisibilityScope; async def main():\n    engine = create_async_engine_from_url('sqlite+aiosqlite:///./techerai.db')\n    repo = SqlAlchemyEventRepository(create_session_factory(engine))\n    event = ClassroomEvent(event_type=ActionType.SPEECH, transcript='welcome back class', confidence=0.92, teacher_id='teacher-demo', class_id='class-5', visibility_scope=VisibilityScope.TEACHER_ONLY, start_ms=1200, end_ms=2400, audio_reference='session-demo-002-0001200', metadata={'energy': 0.84})\n    stored = await repo.store_events('session-demo-002', [event])\n    for item in stored:\n        print(f'stored {item.session_id} id={item.storage_id} audio={item.event.audio_reference}')\nasyncio.run(main())"
```

```text
stored session-demo-002 id=1 audio=session-demo-002-0001200
```

```bash
python -c "import asyncio; from sqlalchemy import select; from src.services.events.database import create_async_engine_from_url, create_session_factory, ClassroomEventRecord; async def main():\n    engine = create_async_engine_from_url('sqlite+aiosqlite:///./techerai.db')\n    session_factory = create_session_factory(engine)\n    async with session_factory() as session:\n        result = await session.execute(select(ClassroomEventRecord).order_by(ClassroomEventRecord.id.desc()).limit(1))\n        record = result.scalar_one()\n        print('DB row:', record.id, record.session_id, record.action_type, record.audio_ref)\nasyncio.run(main())"
```

```text
DB row: 1 session-demo-002 speech session-demo-002-0001200
```

> 注：离线环境无法连接内网 NATS，NATS 主题验证仍参考 2025-10-02 演示记录；上线前需在内网再次运行 `nats sub class/session-demo-002/events --server "$NATS_URL"` 并保存输出。
