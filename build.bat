@echo off
chcp 65001
title 抖音视频下载工具 - Windows打包脚本

echo ===============================================
echo        抖音视频下载工具 - Windows打包脚本
echo ===============================================
echo.

:: 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请先安装Python 3.8+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [信息] Python版本:
python --version
echo.

:: 检查pip是否可用
pip --version >nul 2>&1
if errorlevel 1 (
    echo [错误] pip不可用，请检查Python安装
    pause
    exit /b 1
)

:: 进入backend目录
cd /d "%~dp0"
if not exist "backend" (
    echo [错误] 未找到backend目录，请在项目根目录运行此脚本
    pause
    exit /b 1
)

cd backend

echo [步骤1] 安装项目依赖...
pip install -r requirements.txt
if errorlevel 1 (
    echo [错误] 依赖安装失败
    pause
    exit /b 1
)

echo [步骤2] 安装PyInstaller...
pip install pyinstaller
if errorlevel 1 (
    echo [错误] PyInstaller安装失败
    pause
    exit /b 1
)

echo [步骤3] 清理旧的构建文件...
if exist "dist" rmdir /s /q dist
if exist "build" rmdir /s /q build

echo [步骤4] 开始打包exe文件...
echo 这可能需要几分钟时间，请耐心等待...
echo.

:: 使用spec文件打包
pyinstaller douyin_downloader.spec

if errorlevel 1 (
    echo [错误] 打包失败，请检查错误信息
    pause
    exit /b 1
)

:: 检查打包结果
if not exist "dist\douyin_downloader.exe" (
    echo [错误] 打包完成但未找到exe文件
    pause
    exit /b 1
)

echo.
echo ===============================================
echo                  打包完成！
echo ===============================================
echo.
echo 可执行文件位置: %cd%\dist\douyin_downloader.exe
echo.
echo 使用说明:
echo   命令行模式: douyin_downloader.exe
echo   GUI界面模式: douyin_downloader.exe --gui
echo.
echo 文件大小:
for %%F in ("dist\douyin_downloader.exe") do echo   %%~zF 字节 (约 %%~zF 字节)
echo.

:: 询问是否要复制到桌面
set /p copy_desktop="是否将程序复制到桌面? (y/n): "
if /i "%copy_desktop%"=="y" (
    copy "dist\douyin_downloader.exe" "%USERPROFILE%\Desktop\抖音视频下载工具.exe"
    if not errorlevel 1 (
        echo [成功] 程序已复制到桌面
    ) else (
        echo [警告] 复制到桌面失败
    )
)

:: 询问是否创建快捷方式
set /p create_shortcut="是否现在测试运行程序? (y/n): "
if /i "%create_shortcut%"=="y" (
    echo.
    echo 启动GUI模式进行测试...
    start "" "dist\douyin_downloader.exe" --gui
)

echo.
echo 打包完成！按任意键退出...
pause >nul