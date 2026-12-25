# 部署到 GitHub Pages 完整指南

## 前置准备

### 1. 安装 Git（如果还没有）

**Windows**
1. 访问 https://git-scm.com/download/win
2. 下载并安装 Git for Windows
3. 安装完成后重启电脑

**验证安装**
打开命令提示符，输入：
```bash
git --version
```

### 2. 安装 GitHub CLI（推荐）

**Windows**
1. 访问 https://cli.github.com/
2. 下载 GitHub CLI 安装包
3. 安装后重启命令提示符

**验证安装**
```bash
gh --version
```

---

## 部署步骤

### 步骤 1: 创建 GitHub 仓库

**方法一：通过网页创建**
1. 访问 https://github.com/new
2. 填写信息：
   - Repository name: `nzmix-editor`
   - Description: `NZMIX v2 灯效编辑器 - 手机端可用`
   - Public/Private: 选择 Public（免费）
   - 不要勾选 "Add a README file"
3. 点击 "Create repository"

**方法二：通过 GitHub CLI 创建**
```bash
# 登录 GitHub
gh auth login

# 创建仓库
gh repo create nzmix-editor --public --source=. --remote=origin --push
```

---

### 步骤 2: 推送代码到 GitHub

打开命令提示符，执行：

```bash
cd C:\Users\22393\.zcode\workspace\default

# 初始化 Git 仓库
git init

# 添加所有文件
git add .

# 提交
git commit -m "Initial commit: NZMIX v2 editor"

# 添加远程仓库（替换为你的 GitHub 用户名）
git remote add origin https://github.com/你的用户名/nzmix-editor.git

# 推送到 GitHub
git branch -M main
git push -u origin main
```

---

### 步骤 3: 启用 GitHub Pages

1. 访问你的仓库页面：`https://github.com/你的用户名/nzmix-editor`
2. 点击 **Settings**（设置）
3. 在左侧菜单找到 **Pages**
4. 在 **Build and deployment** 部分：
   - Branch: 选择 `main` 分支
   - Folder: 选择 `/ (root)`
5. 点击 **Save**

---

### 步骤 4: 等待部署完成

- 首次部署需要 1-2 分钟
- 部署成功后，你会看到绿色的 "Published" 提示
- 访问地址：
  ```
  https://你的用户名.github.io/nzmix-editor/
  ```

---

## 验证部署

1. 在浏览器中打开访问地址
2. 应该能看到编辑器界面
3. 尝试调整效果和颜色
4. 点击"生成 v2 固件"查看配置

---

## 常见问题

### Q: git 命令找不到？
A: 需要先安装 Git，然后重启命令提示符。

### Q: gh 命令找不到？
A: 需要先安装 GitHub CLI，然后重启命令提示符。

### Q: 推送时提示认证失败？
A: 运行 `gh auth login` 并按照提示登录 GitHub。

### Q: Pages 部署失败？
A:
1. 检查仓库是否为 Public
2. 确保代码已成功推送到 main 分支
3. 等待 2-3 分钟后刷新页面

### Q: 手机无法访问？
A:
1. 确保手机和电脑在同一 WiFi
2. GitHub Pages 是全球可访问的，不需要本地服务器
3. 直接在手机浏览器输入访问地址即可

---

## 更新代码

以后修改文件后，执行：

```bash
git add .
git commit -m "更新说明"
git push
```

GitHub Pages 会自动重新部署。

---

## 自定义域名（可选）

如果你想用自己的域名（如 `nzmix.yourdomain.com`）：

1. 在域名提供商处添加 CNAME 记录：
   ```
   Type: CNAME
   Name: nzmix
   Value: 你的用户名.github.io
   ```

2. 在 GitHub 仓库 Settings → Pages → Custom domain 中输入你的域名

3. 在仓库根目录创建 `CNAME` 文件，内容为你的域名

---

## 总结

- **GitHub Pages 是免费的**
- **不需要安装额外工具**（只需要 Git）
- **部署后永久可用**（只要仓库存在）
- **手机可以直接访问**（无需本地服务器）

完成！现在你可以在手机浏览器中打开 `https://你的用户名.github.io/nzmix-editor/` 使用编辑器了。
