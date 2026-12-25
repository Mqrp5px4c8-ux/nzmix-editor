"""创建 GitHub Pages 仓库并部署代码."""
import subprocess
import sys

def run(cmd, check=True):
    print(f"$ {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout)
    if result.stderr and check:
        print("错误:", result.stderr, file=sys.stderr)
        return False
    return result.returncode == 0

print("=" * 60)
print("NZMIX v2 GitHub Pages 部署向导")
print("=" * 60)
print()

# 1. 检查 Git
print("步骤 1: 检查 Git...")
if not run("git --version"):
    print("\n错误: 未检测到 Git")
    print("请先安装 Git: https://git-scm.com/download/win")
    sys.exit(1)
print("✓ Git 已安装")
print()

# 2. 初始化仓库
print("步骤 2: 初始化 Git 仓库...")
if not run("git init"):
    sys.exit(1)
print("✓ Git 仓库已初始化")
print()

# 3. 添加文件
print("步骤 3: 添加所有文件...")
if not run("git add ."):
    sys.exit(1)
print("✓ 文件已添加")
print()

# 4. 提交
print("步骤 4: 提交代码...")
if not run('git commit -m "Initial commit: NZMIX v2 editor"'):
    sys.exit(1)
print("✓ 代码已提交")
print()

# 5. 创建远程仓库（使用 gh CLI）
print("步骤 5: 创建 GitHub Pages 仓库...")
try:
    # 检查 gh CLI
    result = subprocess.run("gh --version", shell=True, capture_output=True, text=True)
    if result.returncode == 0:
        print("✓ GitHub CLI 已安装")

        # 登录
        print("\n正在登录 GitHub...")
        subprocess.run("gh auth login", shell=True)

        # 创建仓库
        print("\n创建 GitHub Pages 仓库...")
        result = subprocess.run(
            'gh repo create nzmix-editor --public --source=. --remote=origin --push',
            shell=True,
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print("✓ 仓库创建并推送成功！")
        else:
            print("仓库创建失败，尝试手动创建...")
            print(result.stdout)
            print(result.stderr)
            print("\n请手动访问: https://github.com/new")
            print("创建名为 'nzmix-editor' 的 Public 仓库")
            print("然后运行: git remote add origin https://github.com/你的用户名/nzmix-editor.git")
            print("最后运行: git push -u origin main")
            sys.exit(0)
    else:
        print("GitHub CLI 未安装")
        print("请手动创建仓库:")
        print("  访问: https://github.com/new")
        print("  仓库名: nzmix-editor")
        print("  Public/Private: Public")
        print("  不要勾选 Add a README file")
        print()
        remote_url = input("请输入你的 GitHub 仓库 URL: ").strip()
        if not run(f'git remote add origin {remote_url}'):
            sys.exit(1)
        if not run("git branch -M main"):
            sys.exit(1)
        if not run("git push -u origin main"):
            print("\n推送失败，请检查:")
            print("  1. 仓库 URL 是否正确")
            print("  2. GitHub 凭证是否正确")
            print("  3. 网络连接是否正常")
            sys.exit(1)
        print("✓ 代码已推送")
    print()
except Exception as e:
    print(f"错误: {e}")
    print("\n请手动创建仓库:")
    print("  访问: https://github.com/new")
    print("  仓库名: nzmix-editor")
    print("  Public/Private: Public")
    print()
    remote_url = input("请输入你的 GitHub 仓库 URL: ").strip()
    if not run(f'git remote add origin {remote_url}'):
        sys.exit(1)
    if not run("git branch -M main"):
        sys.exit(1)
    if not run("git push -u origin main"):
        sys.exit(1)
    print("✓ 代码已推送")
print()

print("=" * 60)
print("✅ 部署成功！")
print("=" * 60)
print()
print("下一步:")
print("1. 访问你的仓库: https://github.com/你的用户名/nzmix-editor")
print("2. 点击 Settings → Pages")
print("3. 在 Build and deployment 中:")
print("   - Branch: 选择 'main' 分支")
print("   - Folder: 选择 '/ (root)'")
print("4. 点击 Save")
print()
print("等待 1-2 分钟后访问:")
print("  https://你的用户名.github.io/nzmix-editor/")
print()
print("现在可以在手机浏览器中打开编辑器了！")
print()
