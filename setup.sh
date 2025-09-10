#!/bin/bash

# 抖音视频下载工具启动脚本

echo "==================================="
echo "抖音视频下载工具启动脚本"
echo "==================================="

# 检查是否在正确的目录
if [ ! -d "backend" ] || [ ! -d "frontend" ]; then
    echo "错误：请在项目根目录运行此脚本"
    exit 1
fi

# 检查 Python 环境
if ! command -v python3 &> /dev/null; then
    echo "错误：未找到 Python3，请先安装 Python"
    exit 1
fi

# 检查 Node.js 环境
if ! command -v npm &> /dev/null; then
    echo "错误：未找到 npm，请先安装 Node.js"
    exit 1
fi

echo "正在安装后端依赖..."
cd backend
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "后端依赖安装失败"
    exit 1
fi

echo "正在安装前端依赖..."
cd ../frontend
npm install
if [ $? -ne 0 ]; then
    echo "前端依赖安装失败"
    exit 1
fi

echo ""
echo "==================================="
echo "安装完成！"
echo "==================================="
echo ""
echo "使用方法："
echo "1. 启动后端服务："
echo "   cd backend && python app.py"
echo ""
echo "2. 启动前端服务（新开一个终端）："
echo "   cd frontend && npm run dev"
echo ""
echo "3. 打开浏览器访问："
echo "   http://localhost:5173"
echo ""
echo "注意：两个服务都需要同时运行才能正常使用！"
echo "==================================="