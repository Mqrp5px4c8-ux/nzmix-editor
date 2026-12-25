# 九号调试 v2.6.8 更新报告

```text
versionCode 48
versionName 2.6.8
```

## 新增固件

| 型号 | 原厂 | 解速 |
|---|---|---|
| Mmax2 110P v6.4.1 | `MMAX2_110P_stock.bin` | `MMAX2_110P_speed.bin` |
| MZ MIX 25 v3.1.5 | `MZMIX25_stock.bin` | `MZMIX25_speed.bin` |

- 两份解速固件均标注“第三方用户上传固件”。
- 两个型号没有内置 TFT 固件，TFT 显示“暂无固件”。

## 界面与流程

- 删除内置 TFT 自定义图片/动画包，仅保留原厂 TFT。
- 扫描到 `1RDA` / `1RDF` 时自动切换到 `Mmax2 110P`。
- 扫描到 `2PDE` 时自动切换到 `MZ MIX 25`。
- `2PDA` 可能对应多个车型，因此不自动切换。
- 应用冷启动时显示免责声明；选择“退出”会关闭应用。

## 验证

- Release APK 已通过 v2/v3 签名验证。
- MuMu 已验证型号切换、免责声明、第三方提示和 TFT 无固件状态。
- 两个新固件尚未进行实车刷写验证。
