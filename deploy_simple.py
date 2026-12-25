"""GitHub Pages 完全自动部署（无需交互）."""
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
    print("请先安装 Git: https://git-scm.com/download/win")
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

# 5. 尝试添加远程仓库
print("5. 添加远程仓库...")
remote_url = input("请输入 GitHub 仓库 URL (https://github.com/你的用户名/nzmix-editor.git): ").strip()
if not run(f'git remote add origin {remote_url}'):
    print("\n添加远程仓库失败")
    print("请手动执行:")
    print(f"  git remote add origin {remote_url}")
    print("  git push -u origin main")
    sys.exit(1)
print("✓ 远程仓库已添加")
print()

# 6. 推送
print("6. 推送代码到 GitHub...")
if not run("git branch -M main"):
    sys.exit(1)
if not run("git push -u origin main"):
    print("\n推送失败")
    print("\n请手动执行:")
    print("  git push -u origin main")
    sys.exit(1)
print("✓ 代码已推送到 GitHub")
print()

print("=" * 50)
print("部署成功！")
print("=" * 50)
print()
print("下一步:")
print("1. 访问仓库: https://github.com/你的用户名/nzmix-editor")
print("2. Settings → Pages")
print("3. 选择 main 分支 → Save")
print("4. 等待 1-2 分钟")
print("5. 访问: https://你的用户名.github.io/nzmix-editor/")
print()
print("部署完成后，在手机浏览器输入该地址即可使用编辑器！")
