# 手机端使用指南

## 方案一：本地服务器（最简单，无需注册账号）

### 步骤

1. **在电脑上启动服务器**
   ```bash
   python serve.py
   ```

2. **查看手机 IP 地址**
   - Windows: 打开命令提示符，输入 `ipconfig`，找到 "无线局域网适配器 WLAN" 下的 IPv4 地址（如 192.168.1.100）
   - 手机和电脑连接同一 WiFi

3. **在手机浏览器访问**
   ```
   http://192.168.1.100:8000
   ```

4. **使用编辑器**
   - 调整行驶灯/停车灯效果、颜色、速率
   - 点击"生成 v2 固件"查看配置
   - 复制 JSON 配置或十六进制配置块

5. **停止服务器**
   - 在命令提示符按 `Ctrl+C`

---

## 方案二：部署到 GitHub Pages（永久访问）

### 步骤

1. **创建 GitHub 仓库**
   - 访问 https://github.com/new
   - 仓库名: `nzmix-editor`
   - 选择 Public

2. **上传文件**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/你的用户名/nzmix-editor.git
   git push -u origin main
   ```

3. **启用 GitHub Pages**
   - 访问仓库 Settings → Pages
   - Source 选择 `main` 分支
   - 点击 Save

4. **等待部署完成**（约 1-2 分钟）

5. **访问编辑器**
   ```
   https://你的用户名.github.io/nzmix-editor/
   ```

---

## 方案三：部署到 Vercel（更快速，支持自定义域名）

### 步骤

1. **安装 Vercel CLI**
   ```bash
   npm install -g vercel
   ```

2. **登录并部署**
   ```bash
   vercel
   # 按提示操作
   ```

3. **访问部署的 URL**
   ```
   https://nzmix-editor.vercel.app
   ```

---

## 获取生成的固件

### 方法一：复制 JSON 配置
在编辑器中点击"生成 v2 固件"，复制显示的 JSON 配置，然后用 Python 构建固件：

```python
import nzmix_v2

plain = open("work/NZMIX_DIS_v314_stock.plain.bin", "rb").read()

# 从 JSON 解析配置
config = {
    "drive": {"effect": "彩虹", "rate": 2, "rgb_a": [255, 0, 0], "rgb_b": [0, 255, 0]},
    "park": {"effect": "常亮", "rate": 0, "rgb_a": [0, 255, 0], "rgb_b": [0, 0, 255]},
    "threshold": 1345,
    "boost": False,
}

patched = nzmix_v2.build_v2(plain, **config)
enc = nzmix_v2.to_encrypted(patched)
open("my_nzmix.bin", "wb").write(enc)
```

### 方法二：使用 Python 脚本自动化<tool_call>Write<arg_key>content</arg_key><arg_value>"""从 JSON 配置生成固件（供手机端使用）."""
import pathlib
import json
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import nzmix_v2

def build_from_json(json_path, output_path):
    """从 JSON 配置文件生成固件."""
    config = json.load(open(json_path, encoding="utf-8"))
    plain = open("work/NZMIX_DIS_v314_stock.plain.bin", "rb").read()

    patched = nzmix_v2.build_v2(
        plain,
        drive=config.get("drive", {}),
        park=config.get("park", {}),
        threshold=int(config.get("threshold", 1345)),
        boost=bool(config.get("boost", False)),
    )

    enc = nzmix_v2.to_encrypted(patched)
    open(output_path, "wb").write(enc)
    print(f"固件已生成: {output_path}")
    print(f"文件大小: {len(enc)} 字节")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("用法: python build_from_json.py <config.json> <output.bin>")
        print("\n示例 JSON 配置:")
        print(json.dumps({
            "drive": {"effect": "彩虹", "rate": 2, "rgb_a": [255, 0, 0], "rgb_b": [0, 255, 0]},
            "park": {"effect": "常亮", "rate": 0, "rgb_a": [0, 255, 0], "rgb_b": [0, 0, 255]},
            "threshold": 1345,
            "boost": False,
        }, indent=2))
    else:
        build_from_json(sys.argv[1], sys.argv[2])
