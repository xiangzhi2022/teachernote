# 音频缓存密钥轮换 / 销毁 SOP

> 负责人：Security Qiao  
> 版本：v0.1（2025-09-29）

## 轮换策略
- 周期：14 天自动轮换；支持手动触发（安全事故/策略更新）。
- 轮换方式：
  1. 生成新 AES 会话密钥（KeyStore/DPAPI）。
  2. 更新缓存文件命名中的版本号（例如 `_v3`）。
  3. 后续录音使用新密钥写入；旧密钥用于解密历史缓存直至清理。
- 通知流程：轮换成功后写入审计日志（action=`rotate_key`）。

## 销毁流程
1. 扫描缓存目录，删除超过 30 天的加密文件。
2. 同步删除 SQLite `audio_keys` 表中对应 `key_version` 的记录。
3. 调用 KeyStore/DPAPI 删除旧密钥别名。
4. 记录销毁日志（action=`destroy_key`）。

## 异常处理
- 若 KeyStore 不可用：
  - 立即告警，阻止录音写入，并提示用户重启或检查设备安全模块。
- 若密钥删除失败：
  - 重试三次；若仍失败，标记为 `pending_destroy`，由运维介入。

## 责任划分
- Client Zhao 团队：实现轮换/销毁逻辑、定时任务。
- Backend Wu：提供轮换状态监控接口，便于 Ops 查看。
- Ops Mei：维护执行计划与值班记录。

## 监控与告警
- 指标：`audio_key_rotation_success_total`、`audio_key_rotation_failure_total`。
- 告警条件：连续两次轮换失败或销毁 pending 超过 24 小时。

## 文档与培训
- 将该 SOP 纳入 `docs/security/audio_log_strategy.md` 引用。
- Week 2 安全评审时向各团队讲解流程。
