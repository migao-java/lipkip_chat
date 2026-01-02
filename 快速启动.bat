@echo off
chcp 65001 >nul
echo ========================================
echo   Lipkip Chat 客户端快速启动
echo ========================================
echo.
echo 请选择连接方式：
echo.
echo 1. 连接到本机服务器 (127.0.0.1)
echo 2. 连接到其他服务器 (手动输入IP)
echo 3. 先测试服务器连接
echo 4. 查看使用帮助
echo 5. 退出
echo.
set /p choice="请输入选项 (1-5): "

if "%choice%"=="1" goto local
if "%choice%"=="2" goto manual
if "%choice%"=="3" goto test
if "%choice%"=="4" goto help
if "%choice%"=="5" goto exit

echo 无效选项！
pause
goto end

:local
echo.
echo 正在启动客户端，将自动连接到本机服务器...
echo.
set /p username="请输入您的用户名 (直接回车使用'用户'): "
if "%username%"=="" set username=用户
echo.
echo 用户名: %username%
echo 正在连接...
echo.
python client.py <<< 127.0.0.1
goto end

:manual
echo.
echo 请手动输入服务器信息：
echo.
set /p server_ip="请输入服务器IP地址: "
set /p username="请输入您的用户名: "
if "%username%"=="" set username=用户
echo.
echo 服务器: %server_ip%
echo 用户名: %username%
echo 正在连接...
echo.
python client.py <<< %server_ip%
goto end

:test
echo.
echo 正在启动连接测试工具...
echo.
python test_connection.py
goto end

:help
echo.
echo 正在打开使用说明...
echo.
if exist "如何填写服务器IP.txt" (
    notepad "如何填写服务器IP.txt"
) else (
    echo 未找到帮助文件，请查看客户端使用说明.txt
)
goto end

:exit
echo 退出程序。
goto end

:end
echo.
pause