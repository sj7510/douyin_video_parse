#!/bin/bash

# 抖音视频下载工具 Docker 管理脚本

show_help() {
    echo "=========================================="
    echo "抖音视频下载工具 Docker 管理脚本"
    echo "=========================================="
    echo ""
    echo "使用方法: $0 [命令]"
    echo ""
    echo "可用命令:"
    echo "  start     - 启动服务"
    echo "  stop      - 停止服务"
    echo "  restart   - 重启服务"
    echo "  status    - 查看服务状态"
    echo "  logs      - 查看服务日志"
    echo "  build     - 重新构建镜像"
    echo "  clean     - 清理所有容器和镜像"
    echo "  update    - 更新并重启服务"
    echo "  help      - 显示此帮助信息"
    echo ""
    echo "示例:"
    echo "  $0 start    # 启动服务"
    echo "  $0 logs     # 查看日志"
    echo "  $0 status   # 查看状态"
}

check_docker() {
    if ! command -v docker &> /dev/null; then
        echo "❌ 错误：未检测到Docker"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        echo "❌ 错误：未检测到Docker Compose"
        exit 1
    fi
}

case "$1" in
    start)
        echo "🚀 启动抖音视频下载工具..."
        check_docker
        docker-compose up -d
        echo "✅ 服务已启动"
        echo "📱 访问地址: http://localhost"
        ;;
        
    stop)
        echo "🛑 停止抖音视频下载工具..."
        check_docker
        docker-compose down
        echo "✅ 服务已停止"
        ;;
        
    restart)
        echo "🔄 重启抖音视频下载工具..."
        check_docker
        docker-compose restart
        echo "✅ 服务已重启"
        ;;
        
    status)
        echo "📊 服务状态:"
        check_docker
        docker-compose ps --format "table {{.Name}}\t{{.State}}\t{{.Ports}}"
        ;;
        
    logs)
        echo "📋 查看服务日志 (按Ctrl+C退出):"
        check_docker
        docker-compose logs -f
        ;;
        
    build)
        echo "🔨 重新构建镜像..."
        check_docker
        docker-compose build --no-cache
        echo "✅ 镜像构建完成"
        ;;
        
    clean)
        echo "🗑️  清理Docker资源..."
        read -p "⚠️  这将删除所有相关容器和镜像，确定继续？[y/N]: " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            check_docker
            docker-compose down --rmi all --volumes --remove-orphans
            docker system prune -f
            echo "✅ 清理完成"
        else
            echo "❌ 操作已取消"
        fi
        ;;
        
    update)
        echo "📦 更新服务..."
        check_docker
        docker-compose down
        docker-compose build --no-cache
        docker-compose up -d
        echo "✅ 更新完成"
        echo "📱 访问地址: http://localhost"
        ;;
        
    help|--help|-h)
        show_help
        ;;
        
    "")
        show_help
        ;;
        
    *)
        echo "❌ 未知命令: $1"
        echo "使用 '$0 help' 查看帮助信息"
        exit 1
        ;;
esac