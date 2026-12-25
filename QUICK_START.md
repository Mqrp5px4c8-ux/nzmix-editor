# 🚀 NZMIX v2 快速开始

## 📱 在线编辑器（推荐）

访问：`https://mqrp5px4c8-ux.github.io/nzmix-editor/editor_v4.html`

---

## 🎯 生成固件步骤

### 步骤 1：调整配置
1. 打开编辑器
2. 选择行驶灯和停车灯效果
3. 设置速率和颜色
4. 点击"生成并下载配置 JSON"

### 步骤 2：生成固件
打开命令行（CMD 或 PowerShell），运行：

```bash
python build_from_json.py nzmix_v2_config.json my_nzmix.bin
```

### 步骤 3：烧录固件
使用烧录工具将 `my_nzmix.bin` 烧录到 NZMIX 设备。

---

## 📝 配置说明

### 效果选项
- **0** = 爆闪
- **1** = 常亮
- **2** = 呼吸
- **3** = 彩虹
- **4** = 探针
- **5** = 熄灭

### 速率位 (0-3)
- **0** = 最慢
- **1**
- **2** = 中等
- **3** = 最快

---

## 🔧 Python 环境要求

确保已安装 Python 3：

```bash
python --version
```

如果没有安装，访问：https://www.python.org/downloads/

---

## 📱 手机使用

### 方法一：直接输入网址
```
https://mqrp5px4c8-ux.github.io/nzmix-editor/editor_v4.html
```

### 方法二：微信中打开
1. 复制上面的网址
2. 打开微信，粘贴到聊天框
3. 点击链接

---

## ✅ 完整示例

### 1. 打开编辑器
访问：`https://mqrp5px4c8-ux.github.io/nzmix-editor/editor_v4.html`

### 2. 设置配置
- 行驶灯效果：彩虹 (3)
- 行驶灯速率：2
- 行驶灯 A 色：红色 (#ff0000)
- 行驶灯 B 色：绿色 (#00ff00)
- 停车灯效果：常亮 (1)
- 停车灯速率：0
- 停车灯 A 色：绿色 (#00ff00)
- 停车灯 B 色：蓝色 (#0000ff)
- 停车阈值：1345
- Boost：关闭

### 3. 生成配置
点击"生成并下载配置 JSON"，下载 `nzmix_v2_config.json`

### 4. 生成固件
在命令行运行：
```bash
python build_from_json.py nzmix_v2_config.json my_nzmix.bin
```

### 5. 烧录固件
使用烧录工具烧录 `my_nzmix.bin` 到 NZMIX 设备

---

## 🆘 常见问题

### Q: 点击按钮没反应？
A: 检查网络连接，确保能访问 GitHub Pages

### Q: Python 报错 "找不到 build_from_json.py"？
A: 确保 build_from_json.py 在同一目录下

### Q: 生成固件失败？
A: 检查 Python 环境是否正确安装

### Q: 手机无法访问？
A: 确保网络连接正常，尝试刷新或使用其他浏览器

---

## 📚 更多信息

- 主编辑器：`https://mqrp5px4c8-ux.github.io/nzmix-editor/editor_v4.html`
- 配置示例：`https://mqrp5px4c8-ux.github.io/nzmix-editor/editor_v4.html`

---

完成！现在可以在手机上编辑 NZMIX v2 灯效配置了！🎉
