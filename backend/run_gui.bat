@echo off
chcp 65001
title 抖音视频下载工具 - GUI模式
echo 正在启动抖音视频下载工具...
echo.
echo 如果看到错误信息，请检查：
echo 1. Python是否正确安装
echo 2. 依赖包是否已安装（运行: pip install -r requirements.txt）
echo 3. 所有文件是否完整
echo.
python main.py --gui
pause