# 抖音视频下载工具

一个简单易用的抖音短视频下载工具，支持解析抖音分享链接并下载无水印视频。

## 功能特点

- ✅ 支持解析抖音分享链接
- ✅ 自动提取视频下载地址
- ✅ 去除视频水印
- ✅ 支持在线预览
- ✅ 一键下载到本地
- ✅ 现代化 Web 界面

## 技术架构

### 后端 (Python + Flask)

- **Flask**: Web 框架
- **requests**: HTTP 请求库
- **BeautifulSoup**: HTML 解析
- **fake-useragent**: 用户代理模拟

### 前端 (React + Vite)

- **React**: 前端框架
- **Ant Design**: UI 组件库
- **Axios**: HTTP 客户端

## 安装和运行

### 1. 启动后端服务

```bash
cd backend
pip install -r requirements.txt
python app.py
```

### 2. 启动前端服务

```bash
cd frontend
npm install
npm run dev
```

## 使用方法

1. 在抖音 APP 中复制分享内容
2. 将分享内容粘贴到工具输入框
3. 点击「解析视频链接」
4. 点击「下载视频」获取无水印视频

### 分享内容示例

```
3.05 HVl:/ W@Z.ZM 02/08 张雪峰老师捐5000万   https://v.douyin.com/vpZ0u92mc0k/ 复制此链接，打开Dou音搜索，直接观看视频！
```

## API 接口

### POST /api/parse

解析抖音分享链接

```json
{
  \"share_text\": \"抖音分享的完整内容\"
}
```

### GET /api/download

下载视频文件

参数: `url`, `filename`

## 注意事项

1. **合法使用**: 仅供学习交流使用
2. **网络环境**: 需要正常访问抖音
3. **解析成功率**: 可能受反爬虫机制影响
