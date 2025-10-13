# Android KeyStore 加密 Demo 指南

> 负责人：Security Qiao × Client Zhao  
> 目标：证明端侧录音缓存可使用 AndroidKeyStore 进行 AES-256-GCM 加密。

## 1. Demo 概述
- 使用 Java/Kotlin 在原生层生成 AES Key（`KeyGenerator` with `KeyProperties.KEY_ALGORITHM_AES`）。
- 模式：`KeyProperties.BLOCK_MODE_GCM` + `KeyProperties.ENCRYPTION_PADDING_NONE`。
- 将密钥别名命名为 `techerai_audio_cache_key`，受限于设备解锁状态。

## 2. 实现步骤
1. 调用 `KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")`。
2. 配置 `KeyGenParameterSpec`：
   - `setBlockModes(KeyProperties.BLOCK_MODE_GCM)`
   - `setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)`
   - `setKeySize(256)`
   - `setUserAuthenticationRequired(false)`（若需绑定生物特征可调整）
3. 使用生成的密钥加密音频缓存：
   - `Cipher.getInstance("AES/GCM/NoPadding")`
   - 随机生成 12-byte IV，附加在密文首部。
4. 将密文与 IV 写入缓存文件；文件命名加入版本号。

## 3. 解密流程
1. 读取缓存文件，拆分 IV + 密文。
2. 使用同一密钥通过 `Cipher` 初始化解密。
3. 输出原始 PCM 数据供流水线后续处理或上传。

## 4. 验证清单
- [ ] 录音缓存加密/解密单元测试（JVM 层）。
- [ ] 存储在设备上的文件均为二进制密文（随抽样验证）。
- [ ] 切换用户/卸载应用后密钥失效，密文不可恢复。
- [ ] Fallback 方案：若 KeyStore 不可用，记录日志并停止写入（防止明文泄露）。

## 5. 输出物
- Demo 代码片段（Kotlin/Java）
- 单元测试截图或日志
- 录音缓存样例（加密前/后大小对比）
- 风险与兼容性说明（旧设备、无硬件支持等）
