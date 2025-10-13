# M0–M1 Week 2 安全评审会纪要

**时间**：2025-10-07 14:00–15:00  
**地点**：Teams 会议室（内网）  
**主持人**：Security Qiao

## 议程摘要
1. KeyStore 加密 Demo 展示
2. 审计日志表结构评审
3. 密钥轮换/销毁 SOP 讲解
4. TimescaleDB 访问控制检查
5. 风险与整改计划

## 参会人员
- Commander Li（PM）
- Audio Chen（语音）
- Backend Wu（后端）
- Client Zhao（客户端）
- Security Qiao（安全）
- Ops Mei（运维）
- Data Sun（数据）
- GPU Tang（观摩）

## 会议结论
- KeyStore Demo：AES/GCM 加密流程获批，后续需覆盖旧设备兼容性测试并在 APK MVP 中集成。
- 审计日志结构：字段定义确认无误，Backend Wu 前提交 Alembic 迁移与索引策略。
- 密钥轮换 SOP：流程通过，Week 3 引入自动化监控指标并纳入运维手册。
- TimescaleDB 访问策略：内网白名单 + VPN 方案确认，可追补双因素认证增强保障。
- 风险与改进项：
  - Android 后台保活功耗待 Client Zhao 提交测试数据；如超阈值需优化。
  - 模型依赖下载速度需 DevOps 提供内网镜像，Audio Chen 跟进。
  - NATS 持续性监控交由 Ops Mei 规划。

## 下一步任务
- [x] Security Qiao 更新策略文档并记录兼容性测试计划。
- [ ] Backend Wu 编写审计日志迁移脚本（截止 10-09）。
- [ ] Client Zhao 在 APK MVP 中集成 KeyStore 加密逻辑。
- [ ] Commander Li 将会议纪要纳入周报并跟踪风险项。
