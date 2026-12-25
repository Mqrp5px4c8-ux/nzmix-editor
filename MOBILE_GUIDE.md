# 手机端使用说明

## 快速开始

### 步骤 1: 在电脑上启动服务器
```bash
python serve.py
```

### 步骤 2: 查看电脑 IP 地址
- Windows: 打开命令提示符，输入 `ipconfig`，找到 IPv4 地址（如 192.168.1.100）

### 步骤 3: 在手机浏览器访问
```
http://192.168.1.100:8000
```

### 步骤 4: 使用编辑器
1. 在下拉菜单中选择效果（爆闪/常亮/呼吸/彩虹/探针/熄灭）
2. 设置速率位（0-3）
3. 点击颜色选择器设置 A 色、B 色
4. 设置停车阈值（默认 1345）
5. 勾选 Boost（可选）
6. 点击"生成 v2 固件"查看配置

### 步骤 5: 获取固件
复制显示的 JSON 配置，然后在电脑上用以下命令生成固件：

```bash
python build_from_json.py example_config.json my_nzmix.bin
```

---

## 常见问题

### Q: 手机无法访问电脑上的服务器？
A: 确保手机和电脑连接同一 WiFi，并且防火墙没有阻止 8000 端口。

### Q: 如何测试生成的固件？
A: 使用 Ninebot Debug 中的固件升级功能，将生成的 `my_nzmix.bin` 上传到车辆。

### Q: 配置文件格式是什么？
A: 参见 `example_config.json`，包含 magic、version、boost、threshold、drive、park 字段。

---

## 部署到云端（推荐）

如果不想每次都用本地服务器，可以部署到 GitHub Pages 或 Vercel：

1. **GitHub Pages（免费）**
   - 创建仓库并上传所有文件
   - 在仓库 Settings → Pages 启用 Pages
   - 访问: `https://你的用户名.github.io/nzmix-editor/`

2. **Vercel（更快）**
   ```bash
   npm install -g vercel
   vercel
   ```
   - 访问: `https://nzmix-editor.vercel.app`

---

## 示例配置

### 紫色爆闪（v1 复刻）
```json
{
  "drive": {"effect": "爆闪", "rate": 5, "rgb_a": [255, 0, 255], "rgb_b": [255, 0, 255]},
  "park": {"effect": "常亮", "rate": 0, "rgb_a": [0, 255, 0], "rgb_b": [0, 255, 0]}
}
```

### 彩虹行驶 + 蓝色停车
```json
{
  "drive": {"effect": "彩虹", "rate": 2, "rgb_a": [255, 0, 0], "rgb_b": [0, 255, 0]},
  "park": {"effect": "常亮", "rate": 0, "rgb_a": [0, 0, 255], "rgb_b": [0, 0, 255]}
}
```

### 探针效果
```json
{
  "drive": {"effect": "探针", "rate": 3, "rgb_a": [255, 255, 255], "rgb_b": [255, 255, 255]},
  "park": {"effect": "探针", "rate": 3, "rgb_a": [255, 255, 255], "rgb_b": [255, 255, 255]}
}
```
