"""GitHub Pages 自动化部署脚本."""
import os
import sys
import subprocess
import pathlib

def run_command(cmd, check=True):
    """运行命令并检查结果."""
    print(f"$ {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout)
    if result.stderr and check:
        print("错误:", result.stderr, file=sys.stderr)
        return False
    return result.returncode == 0

def main():
    print("=" * 50)
    print("NZMIX v2 GitHub Pages 部署脚本")
    print("=" * 50)
    print()

    # 检查 Git
    print("1. 检查 Git...")
    if not run_command("git --version"):
        print("\n错误: 未检测到 Git，请先安装 Git: https://git-scm.com/download/win")
        print("安装完成后重新运行此脚本")
        input("\n按回车键退出...")
        return
    print("✓ Git 已安装")
    print()

    # 检查当前目录
    script_dir = pathlib.Path(__file__).resolve().parent
    os.chdir(script_dir)
    print(f"当前目录: {script_dir}")
    print()

    # 初始化 Git（如果还没有）
    print("2. 检查 Git 仓库...")
    if not run_command("git rev-parse --is-inside-work-tree", check=False):
        print("初始化 Git 仓库...")
        if not run_command("git init"):
            input("\n初始化失败，按回车退出...")
            return
        print("✓ Git 仓库已初始化")
    else:
        print("✓ 已是 Git 仓库")
    print()

    # 添加文件
    print("3. 添加所有文件...")
    if not run_command("git add ."):
        input("\n添加文件失败，按回车退出...")
        return
    print("✓ 文件已添加")
    print()

    # 提交
    print("4. 提交代码...")
    if not run_command('git commit -m "Initial commit: NZMIX v2 editor"'):
        input("\n提交失败，按回车退出...")
        return
    print("✓ 代码已提交")
    print()

    # 检查是否已有远程仓库
    print("5. 检查远程仓库...")
    result = subprocess.run("git remote -v", shell=True, capture_output=True, text=True)
    if result.stdout.strip():
        print("发现远程仓库:")
        print(result.stdout)
        use_existing = input("使用现有仓库？(y/n): ").strip().lower()
        if use_existing != 'y':
            print("请手动添加远程仓库:")
            print("  git remote add origin https://github.com/你的用户名/nzmix-editor.git")
            input("\n配置完成后按回车继续...")
    else:
        print("未发现远程仓库")
        print("请手动执行以下命令:")
        print("  1. 访问 https://github.com/new 创建新仓库")
        print("  2. 复制仓库 URL: https://github.com/你的用户名/nzmix-editor.git")
        print("  3. 运行: git remote add origin <仓库 URL>")
        input("\n配置完成后按回车继续...")

    # 添加远程仓库
    print("6. 添加远程仓库...")
    remote_url = input("请输入 GitHub 仓库 URL (https://github.com/你的用户名/nzmix-editor.git): ").strip()
    if not run_command(f'git remote add origin {remote_url}'):
        input("\n添加远程仓库失败，按回车退出...")
        return
    print("✓ 远程仓库已添加")
    print()

    # 推送代码
    print("7. 推送代码到 GitHub...")
    if not run_command("git branch -M main"):
        input("\n设置分支失败，按回车退出...")
        return
    if not run_command("git push -u origin main"):
        print("\n推送失败，请检查:")
        print("  1. GitHub 凭证是否正确（运行 gh auth login）")
        print("  2. 仓库 URL 是否正确")
        print("  3. 网络连接是否正常")
        input("\n按回车退出...")
        return
    print("✓ 代码已推送到 GitHub")
    print()

    print("=" * 50)
    print("部署成功！")
    print("=" * 50)
    print()
    print("下一步:")
    print("1. 访问你的仓库页面: https://github.com/你的用户名/nzmix-editor")
    print("2. 点击 Settings → Pages")
    print("3. 在 Build and deployment 中选择 main 分支")
    print("4. 点击 Save")
    print("5. 等待 1-2 分钟后访问:")
    print(f"   https://你的用户名.github.io/nzmix-editor/")
    print()
    input("按回车键退出...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n操作已取消")
        input("按回车键退出...")
