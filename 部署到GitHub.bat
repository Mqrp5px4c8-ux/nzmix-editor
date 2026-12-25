@echo off
chcp 65001 >nul
echo ====================================
echo NZMIX v2 GitHub Pages 部署工具
echo ====================================
echo.
echo 此脚本将自动完成以下操作:
echo   1. 检查 Git 是否安装
echo   2. 初始化 Git 仓库（如果需要）
echo   3. 添加所有文件
echo   4. 提交代码
echo   5. 引导你添加远程仓库
echo   6. 推送代码到 GitHub
echo.
echo 部署后请手动完成:
echo   - 访问 GitHub 仓库 Settings → Pages
echo   - 启用 Pages（选择 main 分支）
echo.
echo ====================================
echo.
pause

python deploy_to_github.py

pause
