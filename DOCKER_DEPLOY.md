# 🐳 抖音视频下载工具 Docker 部署指南

## 📋 系统架构

### 技术栈组成

- **后端**: Python 3.11 + Flask
- **前端**: React + Vite + Nginx
- **容器化**: Docker + Docker Compose
- **反向代理**: Nginx (生产环境)

### 架构设计

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   用户请求      │───▶│  Nginx前端      │───▶│  Flask后端      │
│  http://localhost │    │  (端口80)      │    │  (端口5000)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │                        │
                       ┌─────────────────┐    ┌─────────────────┐
                       │  静态文件服务    │    │   API接口       │
                       │  React构建产物   │    │   视频解析      │
                       └─────────────────┘    └─────────────────┘
```

## 🚀 快速部署

### 前置要求

- Docker 20.10+
- Docker Compose 2.0+
- 系统内存 ≥ 2GB
- 磁盘空间 ≥ 5GB

### 一键部署

```bash
# 克隆项目（如果还没有）
git clone <项目地址>
cd douyin_video_parse

# 执行一键部署脚本
./docker-deploy.sh
```

### 手动部署

```bash
# 1. 构建镜像
docker-compose build

# 2. 启动服务
docker-compose up -d

# 3. 查看状态
docker-compose ps
```

## 🛠️ 服务管理

### 使用管理脚本

```bash
# 启动服务
./docker-manage.sh start

# 停止服务
./docker-manage.sh stop

# 重启服务
./docker-manage.sh restart

# 查看状态
./docker-manage.sh status

# 查看日志
./docker-manage.sh logs

# 更新服务
./docker-manage.sh update
```

### 直接使用 Docker Compose

```bash
# 启动服务
docker-compose up -d

# 停止服务
docker-compose down

# 查看日志
docker-compose logs -f

# 重新构建
docker-compose build --no-cache
```

## 📊 服务信息

### 端口映射

| 服务 | 容器端口 | 主机端口 | 说明         |
| ---- | -------- | -------- | ------------ |
| 前端 | 80       | 80       | Web 界面访问 |
| 后端 | 5000     | 5000     | API 接口     |

### 容器列表

| 容器名称        | 镜像            | 功能               |
| --------------- | --------------- | ------------------ |
| douyin-frontend | douyin-frontend | Nginx + React 前端 |
| douyin-backend  | douyin-backend  | Flask 后端 API     |

### 数据卷

| 卷名称     | 挂载路径       | 说明           |
| ---------- | -------------- | -------------- |
| logs       | /app/logs      | 后端应用日志   |
| nginx-logs | /var/log/nginx | Nginx 访问日志 |

## 🔧 配置说明

### 环境变量

```yaml
# 后端环境变量
FLASK_ENV: production # 生产环境模式
FLASK_APP: app.py # Flask应用入口

# 前端环境变量
NODE_ENV: production # 构建模式
```

### 网络配置

```yaml
# Docker网络
networks:
  douyin-network:
    driver: bridge
    subnet: 172.20.0.0/16
```

### 健康检查

- **后端**: HTTP GET http://localhost:5000/
- **检查间隔**: 30 秒
- **超时时间**: 10 秒
- **重试次数**: 3 次

## 🏗️ 自定义构建

### 修改后端配置

```python
# backend/app.py
if env == 'production':
    app.run(host='0.0.0.0', port=5000, debug=False)
```

### 修改前端 API 地址

```javascript
// frontend/src/App.jsx
const API_BASE_URL =
  process.env.NODE_ENV === "production"
    ? "/api" // 通过Nginx代理
    : "http://127.0.0.1:5000/api";
```

### 修改 Nginx 配置

```nginx
# frontend/nginx.conf
location /api/ {
    proxy_pass http://backend:5000/api/;
    # 其他代理配置...
}
```

## 🔄 开机自启配置

### 设置 Docker 开机自启

```bash
# 启用Docker服务自启
sudo systemctl enable docker

# 容器自动重启（已配置）
restart: always
```

### 系统服务方式（可选）

```bash
# 创建systemd服务文件
sudo tee /etc/systemd/system/douyin-video.service > /dev/null <<EOF
[Unit]
Description=Douyin Video Download Tool
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/path/to/douyin_video_parse
ExecStart=/usr/local/bin/docker-compose up -d
ExecStop=/usr/local/bin/docker-compose down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
EOF

# 启用服务
sudo systemctl enable douyin-video.service
sudo systemctl start douyin-video.service
```

## 📊 监控和日志

### 查看实时日志

```bash
# 所有服务日志
docker-compose logs -f

# 指定服务日志
docker-compose logs -f backend
docker-compose logs -f frontend
```

### 性能监控

```bash
# 容器资源使用
docker stats

# 系统资源监控
docker-compose top
```

### 日志文件位置

- **后端日志**: `./logs/`
- **Nginx 日志**: `./nginx-logs/`
- **Docker 日志**: `/var/lib/docker/containers/`

## 🛡️ 安全配置

### 网络安全

- 容器间通过内部网络通信
- 仅暴露必要端口（80, 5000）
- Nginx 配置安全头

### 容器安全

- 使用非 root 用户运行
- 最小化镜像体积
- 定期更新基础镜像

## 🚨 故障排除

### 常见问题

#### 1. 端口占用

```bash
# 检查端口占用
sudo lsof -i :80
sudo lsof -i :5000

# 解决方案
docker-compose down
# 停止占用端口的服务
docker-compose up -d
```

#### 2. 构建失败

```bash
# 清理Docker缓存
docker system prune -f
docker-compose build --no-cache
```

#### 3. 服务无法访问

```bash
# 检查容器状态
docker-compose ps

# 查看错误日志
docker-compose logs backend
docker-compose logs frontend
```

#### 4. 内存不足

```bash
# 检查系统资源
free -h
df -h

# 清理无用镜像
docker image prune -f
```

### 调试命令

```bash
# 进入容器调试
docker-compose exec backend bash
docker-compose exec frontend sh

# 查看容器详细信息
docker inspect douyin-backend
docker inspect douyin-frontend
```

## 📈 性能优化

### 镜像优化

- 使用多阶段构建
- 最小化层数
- 使用 Alpine 基础镜像

### 运行时优化

- 配置适当的内存限制
- 启用 Nginx 缓存
- 使用生产环境配置

### 网络优化

- 启用 Gzip 压缩
- 配置静态资源缓存
- 使用 CDN（生产环境）

## 🔄 更新和备份

### 更新应用

```bash
# 拉取最新代码
git pull

# 重新构建和部署
./docker-manage.sh update
```

### 备份数据

```bash
# 备份日志
tar -czf backup-$(date +%Y%m%d).tar.gz logs/ nginx-logs/

# 导出镜像
docker save douyin-backend > douyin-backend.tar
docker save douyin-frontend > douyin-frontend.tar
```

## 📞 技术支持

### 日志收集

运行出现问题时，请收集以下信息：

1. `docker-compose ps` 输出
2. `docker-compose logs` 输出
3. 系统环境信息 `uname -a`
4. Docker 版本 `docker --version`

### 性能指标

- 容器启动时间: < 30 秒
- 内存使用: < 512MB
- CPU 使用: < 10%（空闲时）
- 响应时间: < 2 秒

现在您的抖音视频下载工具已经完整 Docker 化，支持一键部署和开机自启！🎉
