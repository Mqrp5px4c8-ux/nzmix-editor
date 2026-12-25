@echo off
echo ====================================
echo NZMIX v2 手机端编辑器服务器
echo ====================================
echo.
echo 正在启动本地服务器...
echo.
echo 1. 请查看命令提示符中的 IP 地址（如 192.168.1.100）
echo 2. 在手机浏览器访问: http://192.168.1.100:8000
echo 3. 按 Ctrl+C 停止服务器
echo.
python serve.py
pause
