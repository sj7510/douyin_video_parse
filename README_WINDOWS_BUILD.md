# 抖音视频下载工具 - Windows可执行程序构建指南

## 🎯 概述

本项目现已支持构建Windows可执行程序（exe文件），无需安装Python环境即可在Windows系统上运行。

## 📁 新增文件说明

### 核心文件
```
backend/
├── main.py              # 主程序入口，支持命令行和GUI两种模式
├── gui.py               # GUI界面程序，使用tkinter实现
├── douyin_downloader.spec # PyInstaller配置文件
├── version_info.txt     # Windows程序版本信息
├── requirements-build.txt # 构建时需要的依赖包
└── run_gui.bat          # GUI模式快速启动脚本

根目录/
├── build.bat            # 一键构建脚本
├── WINDOWS_GUIDE.md     # Windows用户使用说明
└── README_WINDOWS_BUILD.md # 本文件
```

## 🚀 快速构建

### 自动构建（推荐）
1. 确保系统已安装Python 3.8+
2. 在项目根目录运行：
   ```cmd
   build.bat
   ```
3. 等待构建完成，可执行文件将生成在 `backend/dist/` 目录

### 构建过程说明
自动构建脚本将执行以下步骤：
1. ✅ 检查Python环境
2. ✅ 安装项目依赖包
3. ✅ 安装PyInstaller打包工具
4. ✅ 清理旧的构建文件
5. ✅ 使用spec配置文件打包exe
6. ✅ 验证构建结果
7. ✅ 可选：复制到桌面和测试运行

## 💻 使用方式

### GUI界面模式（推荐）
```cmd
douyin_downloader.exe --gui
```
- 图形化操作界面
- 实时状态显示和进度条
- 自动文件大小检测
- 错误提示对话框

### 命令行API模式
```cmd
douyin_downloader.exe
```
- 启动后端API服务
- 通过 http://127.0.0.1:5000 访问
- 适合集成到其他应用

## 🛠️ 技术实现

### 打包配置
- **工具**: PyInstaller 6.3.0
- **模式**: 单文件打包（--onefile）
- **平台**: Windows 64位
- **界面**: 支持控制台和GUI模式

### 依赖处理
打包时自动包含以下依赖：
- Flask web框架
- tkinter GUI库
- requests HTTP客户端
- beautifulsoup4 HTML解析
- fake-useragent 用户代理模拟

### 文件结构
```
douyin_downloader.exe    # 可执行文件（约30-50MB）
├── 内嵌Python解释器
├── 所有依赖包
├── 项目源代码
└── GUI资源文件
```

## 📋 系统要求

### 运行环境
- Windows 7/8/10/11 (64位推荐)
- 最少2GB RAM
- 100MB可用存储空间
- 互联网连接

### 构建环境
- Python 3.8或更高版本
- pip包管理器
- Windows SDK（通常随Python安装）

## 🔧 故障排除

### 构建失败
1. **Python版本过低**: 确保使用Python 3.8+
2. **依赖安装失败**: 检查网络连接或使用国内镜像源
3. **权限不足**: 以管理员身份运行构建脚本

### 运行问题
1. **程序无法启动**: 安装Microsoft Visual C++ Redistributable
2. **杀毒软件报警**: 将程序添加到白名单
3. **GUI界面异常**: 调整Windows显示缩放为100%

### 网络问题
1. **解析失败**: 检查网络连接和防火墙设置
2. **下载中断**: 使用稳定的网络环境
3. **API无响应**: 确认端口5000未被占用

## 🎨 自定义配置

### 修改程序图标
1. 准备ICO格式图标文件
2. 将图标文件命名为 `icon.ico`
3. 放置在backend目录
4. 重新运行构建脚本

### 调整内存使用
在 `douyin_downloader.spec` 文件中可以调整：
- UPX压缩选项
- 排除不需要的模块
- 优化打包大小

## 📈 版本信息

- **当前版本**: v1.0.0
- **构建日期**: 2024年
- **支持平台**: Windows x64
- **Python版本**: 3.8+

## 🔄 更新流程

1. 更新源代码
2. 修改版本信息（version_info.txt）
3. 运行构建脚本
4. 测试新版本功能
5. 分发可执行文件

## 📞 技术支持

遇到问题时请检查：
1. 控制台输出的错误信息
2. Windows事件查看器
3. 程序运行日志
4. 网络连接状态

---

**🎉 享受在Windows上使用抖音视频下载工具！**

通过一键构建脚本，您可以轻松创建独立的Windows可执行程序，无需复杂的环境配置即可分发和使用。