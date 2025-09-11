#!/bin/bash

# 抖音视频下载工具 Docker 启动脚本

echo "=========================================="
echo "抖音视频下载工具 Docker 部署脚本"
echo "=========================================="

# 检查Docker是否安装
if ! command -v docker &> /dev/null; then
    echo "❌ 错误：未检测到Docker，请先安装Docker"
    echo "安装指南: https://docs.docker.com/get-docker/"
    exit 1
fi

# 检查Docker Compose是否安装
if ! command -v docker-compose &> /dev/null; then
    echo "❌ 错误：未检测到Docker Compose，请先安装Docker Compose"
    echo "安装指南: https://docs.docker.com/compose/install/"
    exit 1
fi

# 检查是否在项目根目录
if [ ! -f "docker-compose.yml" ]; then
    echo "❌ 错误：请在项目根目录运行此脚本"
    exit 1
fi

echo "✅ Docker环境检查通过"

# 创建必要的目录
echo "📁 创建日志目录..."
mkdir -p logs nginx-logs

# 停止并删除现有容器（如果存在）
echo "🛑 停止现有容器..."
docker-compose down --remove-orphans

# 删除旧镜像（可选）
read -p "是否删除旧的Docker镜像？[y/N]: " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🗑️  删除旧镜像..."
    docker-compose down --rmi all --volumes --remove-orphans
fi

# 构建并启动服务
echo "🔨 构建Docker镜像..."
docker-compose build --no-cache

echo "🚀 启动服务..."
docker-compose up -d

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 10

# 检查服务状态
echo "📊 检查服务状态..."
docker-compose ps

# 显示服务URL
echo ""
echo "=========================================="
echo "🎉 部署完成！"
echo "=========================================="
echo ""
echo "📱 访问地址："
echo "  前端应用: http://localhost"
echo "  后端API:  http://localhost:5000"
echo ""
echo "🔧 管理命令："
echo "  查看日志: docker-compose logs -f"
echo "  重启服务: docker-compose restart"
echo "  停止服务: docker-compose down"
echo ""
echo "📋 容器状态："
docker-compose ps --format "table {{.Name}}\t{{.State}}\t{{.Ports}}"
echo ""

# 设置开机自启
read -p "是否设置Docker开机自启？[y/N]: " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "⚙️  设置Docker开机自启..."
    sudo systemctl enable docker
    echo "✅ Docker已设置为开机自启"
    echo "ℹ️  容器将在Docker启动时自动运行（restart: always）"
fi

echo "🎊 安装完成！请访问 http://localhost 使用应用"