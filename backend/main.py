#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
抖音视频下载工具 - 主程序入口
支持命令行和GUI两种模式
"""

import sys
import os
import threading
import time
from flask import Flask
from app import app, parser

def start_flask_server():
    """启动Flask服务器"""
    print("正在启动后端服务...")
    app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)

def main():
    """主程序入口"""
    # 检查命令行参数
    if len(sys.argv) > 1 and sys.argv[1] == '--gui':
        # GUI模式
        print("启动GUI模式...")
        
        # 在后台线程启动Flask服务器
        flask_thread = threading.Thread(target=start_flask_server, daemon=True)
        flask_thread.start()
        
        # 等待服务器启动
        time.sleep(2)
        
        # 启动GUI界面
        try:
            from gui import DouyinDownloaderGUI
            gui = DouyinDownloaderGUI()
            gui.run()
        except ImportError as e:
            print(f"GUI模块导入失败: {e}")
            print("请确保所有依赖都已安装")
            sys.exit(1)
    else:
        # 命令行模式
        print("启动命令行模式...")
        print("抖音视频下载工具 API 服务启动中...")
        print("API地址: http://127.0.0.1:5000")
        print("按 Ctrl+C 停止服务")
        print("\n要使用GUI界面，请使用参数: --gui")
        
        try:
            app.run(host='127.0.0.1', port=5000, debug=False)
        except KeyboardInterrupt:
            print("\n服务已停止")
            sys.exit(0)

if __name__ == '__main__':
    main()