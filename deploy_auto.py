"""GitHub Pages 自动部署（非交互式）."""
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

print("=" * 50)
print("NZMIX v2 GitHub Pages 自动部署")
print("=" * 50)
print()

# 1. 检查 Git
print("1. 检查 Git...")
if not run("git --version"):
    print("错误: 未检测到 Git")
    sys.exit(1)
print("✓ Git 已安装")
print()

# 2. 初始化仓库
print("2. 初始化 Git 仓库...")
if not run("git init"):
    sys.exit(1)
print("✓ Git 仓库已初始化")
print()

# 3. 添加文件
print("3. 添加所有文件...")
if not run("git add ."):
    sys.exit(1)
print("✓ 文件已添加")
print()

# 4. 提交
print("4. 提交代码...")
if not run('git commit -m "Initial commit: NZMIX v2 editor"'):
    sys.exit(1)
print("✓ 代码已提交")
print()

# 5. 检查远程仓库
print("5. 检查远程仓库...")
result = subprocess.run("git remote -v", shell=True, capture_output=True, text=True)
if result.stdout.strip():
    print("发现现有远程仓库:")
    print(result.stdout)
    use_existing = input("使用现有仓库？(y/n): ").strip().lower()
    if use_existing != 'y':
        print("请手动添加远程仓库:")
        print("  git remote add origin https://github.com/你的用户名/nzmix-editor.git")
        sys.exit(0)
else:
    print("未发现远程仓库")
    print()
    print("请手动完成以下步骤:")
    print("1. 访问 https://github.com/new 创建新仓库")
    print("2. 仓库名: nzmix-editor")
    print("3. Public/Private: Public")
    print("4. 不要勾选 Add a README file")
    print()
    print("创建后运行:")
    print("  git remote add origin https://github.com/你的用户名/nzmix-editor.git")
    print("  git push -u origin main")
    sys.exit(0)

# 6. 推送
print("6. 推送代码到 GitHub...")
if not run("git branch -M main"):
    sys.exit(1)
if not run("git push -u origin main"):
    print("\n推送失败，请检查:")
    print("  1. GitHub 凭证是否正确")
    print("  2. 仓库 URL 是否正确")
    print("  3. 网络连接是否正常")
    sys.exit(1)
print("✓ 代码已推送到 GitHub")
print()

print("=" * 50)
print("部署成功！")
print("=" * 50)
print()
print("下一步:")
print("1. 访问你的仓库: https://github.com/你的用户名/nzmix-editor")
print("2. 点击 Settings → Pages")
print("3. 选择 main 分支 → Save")
print("4. 等待 1-2 分钟")
print("5. 访问: https://你的用户名.github.io/nzmix-editor/")
print()
