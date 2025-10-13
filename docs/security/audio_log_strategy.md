# 音频加密与审计策略（M0–M1 Draft）

> 负责人：Agent Security Qiao  
> 更新日期：2025-09-29

## 1. 端侧音频加密

### 1.1 缓存存储
- **加密算法**：AES-256-GCM，密钥长度 256 bit，随机 IV（12 byte）。
- **密钥来源**：
  - Android：使用 `AndroidKeyStore`（AES-GCM），密钥以 `KeyGenerator` 生成，存储于硬件安全模块（StrongBox/TEE）。
  - Windows Kiosk：DPAPI + 设备绑定密钥；另行生成 AES 会话密钥。
- **密钥轮换**：默认 14 天轮换；录音缓存文件命名包含轮换版本号（如 `sessionId_timestamp_v2.enc`）。
- **文件系统**：缓存目录仅应用可访问（`MODE_PRIVATE`）；清理规则保持 30 天。

### 1.2 传输加密
- `/events` API 使用 TLS 1.2+；证书管理：Let's Encrypt 或企业 CA。
- 音频片段上传（若需要）使用 HTTPS + 服务器端 S3/SAS Token 权限控制。

## 2. 密钥管理
- 端侧随机生成 AES 会话密钥，使用平台密钥进行包裹（wrap）。
- 会话密钥与 metadata 存储于 SQLite 表 `audio_keys`（字段：`session_id`, `key_version`, `wrapped_key`, `created_at`）。
- 后端不保存原始密钥，必要时由端侧解密后上传结构化信息。
- 密钥销毁：30 天缓存清理后同步删除 `audio_keys` 记录。

## 3. 访问控制
- API 层 RBAC：
  - Teacher：查看自身班级事件（默认不访问原始音频）。
  - Admin：管理班级配置、查看汇总与事件详情（审核权限）。
  - Parent：仅查看授权班级/子女摘要，不关联原始录音。
- 接口认证：OIDC/SSO（M2 规划），M0 可使用 API Key + mTLS 内网。

## 4. 审计日志
- **日志字段**：`user_id`, `role`, `action`, `resource`, `session_id`, `created_at`, `client_ip`, `status`。
- **记录事件**：
  - 登录/登出与权限变更。
  - 访问 `GET /events`, `POST /events`, 音频下载、批量导出。
  - 配置变更（班级、设备、模型版本）。
- 日志写入：使用 TimescaleDB 或 ClickHouse 表 `audit_logs`，保留 180 天。
- 监控告警：若检测到短时间内大量访问或越权请求，触发告警（Prometheus + Alertmanager）。

## 5. 合规与保留
- 音频缓存：端侧 30 天自动清理；可配置按班级/会话提前删除。
- 结构化事件：遵循学校/监管政策，默认保留 1 年（可在 M2 细化）。
- 家长权益：摘要默认脱敏（无原音/无学生姓名）。
- 合规评估：Week 2 评审会议，确认学校数据政策与客户需求。

## 6. TODO（Week 2 评审前）
- [x] Android KeyStore 加密 demo（Client Zhao 配合）。
- [x] `audit_logs` 表结构草稿，与 Backend Wu 评审。
- [x] 编写密钥轮换/销毁 SOP，纳入运维手册。
- [x] 验证 TimescaleDB 内网访问策略（IP 白名单、VPN）。
- [x] 预约 Week 2 安全评审会议（含议程、参会人）。

## 7. Week 2 评审决议摘要
- KeyStore Demo 已通过，需扩大设备兼容测试覆盖面。
- 审计日志表将在 10-09 前完成迁移脚本与索引设计。
- 密钥轮换 SOP 纳入运维手册，并在 Week 3 引入监控指标。
- TimescaleDB 访问策略采用内网白名单 + VPN，计划加入双因素认证。
- 风险跟踪：关注 Android 功耗、模型依赖下载； Commander Li 负责跟进。
