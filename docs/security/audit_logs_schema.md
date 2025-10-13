# Audit Logs 表结构草稿

> 负责人：Security Qiao × Backend Wu

## 表定义（Timescale/ClickHouse 通用）

| 字段 | 类型 | 描述 |
| --- | --- | --- |
| `id` | bigserial / UInt64 | 主键，自增 |
| `timestamp` | timestamptz / DateTime64 | 事件发生时间 |
| `user_id` | varchar | 操作者 ID（OIDC Subject 或内部账号） |
| `role` | varchar | 角色（teacher/admin/parent/system） |
| `action` | varchar | 操作类型（login, view_event, download_audio...） |
| `resource` | varchar | 资源标识（API 路径或对象 ID） |
| `session_id` | varchar | 课堂会话 ID（如适用） |
| `class_id` | varchar | 班级 ID（如适用） |
| `client_ip` | inet / String | 客户端 IP 或设备标识 |
| `status` | varchar | 操作结果（success/fail/denied） |
| `metadata` | jsonb / JSON | 额外信息（错误码、耗时等） |

## 索引建议
- TimescaleDB：
  - 超表维度：`timestamp`
  - 索引：`(user_id, timestamp DESC)`、`(session_id, timestamp DESC)`
- ClickHouse：可根据查询场景建立排序键 `(timestamp, action)`。

## 数据管控
- 保留周期：180 天（默认），支持冷存储归档。
- 接入方式：
  - FastAPI Middleware 记录 API 请求。
  - 后端服务关键操作手动写入。

## TODO
- 与 Backend Wu 确认字段是否满足 Timescale/ClickHouse 兼容。
- 出具 Alembic 迁移脚本（M1 结束前）。
- 制定索引与分区参数（chunk interval 等）。
