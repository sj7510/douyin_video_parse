# 多阶段构建：构建阶段
FROM node:20-alpine AS builder

# 设置工作目录
WORKDIR /app

# 复制package文件
COPY package*.json ./

# 安装所有依赖（包括开发依赖）
RUN npm ci

# 复制源代码
COPY . .

# 接收构建参数
ARG VITE_API_BASE_URL
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL

# 构建应用
RUN npm run build

# 生产阶段：使用简单的静态文件服务器
FROM node:20-alpine

# 全局安装serve包
RUN npm install -g serve

# 设置工作目录
WORKDIR /app

# 从构建阶段复制构建好的应用
COPY --from=builder /app/dist ./dist

# 暴露端口
EXPOSE 3000

# 启动serve，配置CORS和SPA支持
CMD ["serve", "-s", "dist", "-l", "3000", "--cors"]