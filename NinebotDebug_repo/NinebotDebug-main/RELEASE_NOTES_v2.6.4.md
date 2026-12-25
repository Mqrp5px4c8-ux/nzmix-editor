# 九号调试 v2.6.4

## 固件版本选择

- 新增 `MZMIX V1 / MZMIX V2` 固件版本下拉选择。
- `MZMIX V1` 保持原电压源 `0xB1`。
- `MZMIX V2` 改用保护板一致的电压源 `0x33`。

其中 `0xB1` 是 `rVrlaVoltage / vcu_sys_volt`；`0x33` 是 DIS 属性索引 51，
2 字节，数据位于交换数据区偏移 `0x66`，显示单位为 `0.01 V`。

选择版本后，“原厂 + 时间电压”和“显示解锁 + 时间电压”按钮会加载对应固件。

## V2 固件

| 固件 | SHA-256 |
|---|---|
| 原厂 + 时间电压 V2 | `9374BE930B5C176270A3C2E0001A9FBFE8B1AC5095C890A1DB170822BEAF23E5` |
| 显示解锁 + 时间电压 V2 | `EEFCB3C7A4A13F295E041A79B0FF09AC0CC434E37A0F8DB7102446C5AE1C74DC` |

V1 固件仍保留在 App 内，可随时回滚对照。

## APK

```text
versionCode 44
versionName 2.6.4
SHA-256 527797639D054EFAEBF271C521A6249498ABFA74333145AA7B22CC6FB7239101
```
