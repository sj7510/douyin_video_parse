import React, { useState, useEffect } from 'react';
import { Layout, Typography, Card, Input, Button, Alert, Spin, Divider, Space, message } from 'antd';
import { DownloadOutlined, LinkOutlined, PlayCircleOutlined, CopyOutlined } from '@ant-design/icons';
import axios from 'axios';
import './App.css';

const { Header, Content, Footer } = Layout;
const { Title, Paragraph, Text } = Typography;
const { TextArea } = Input;

// API基础URL配置 - 智能检测环境
const getApiBaseUrl = () => {
  // 如果环境变量中指定了API地址，优先使用
  if (import.meta.env.VITE_API_BASE_URL) {
    return import.meta.env.VITE_API_BASE_URL;
  }
  
  // 检测当前端口，如果是3000说明Docker环境，使用主机的5001端口
  if (window.location.port === '3000') {
    return 'http://localhost:5001/api';
  }
  
  // 本地开发环境（通常是5173或其他Vite端口）
  return 'http://127.0.0.1:5000/api';
};

const API_BASE_URL = getApiBaseUrl();

// 响应式Hook
const useResponsive = () => {
  const [isMobile, setIsMobile] = useState(window.innerWidth <= 768);
  const [isSmallMobile, setIsSmallMobile] = useState(window.innerWidth <= 480);

  useEffect(() => {
    const handleResize = () => {
      setIsMobile(window.innerWidth <= 768);
      setIsSmallMobile(window.innerWidth <= 480);
    };

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  return { isMobile, isSmallMobile };
};

function App() {
  const [shareText, setShareText] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [downloading, setDownloading] = useState(false);
  
  // 响应式状态
  const { isMobile, isSmallMobile } = useResponsive();

  const handleParse = async () => {
    if (!shareText.trim()) {
      message.error('请输入抖音分享内容');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await axios.post(`${API_BASE_URL}/parse`, {
        share_text: shareText
      });

      if (response.data.success) {
        setResult(response.data);
        message.success('解析成功！');
      } else {
        setError(response.data.error);
        message.error('解析失败');
      }
    } catch (err) {
      const errorMsg = err.response?.data?.error || '解析失败，请检查网络连接或稍后重试';
      setError(errorMsg);
      message.error(errorMsg);
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = async () => {
    if (!result?.video_url) {
      message.error('没有可下载的视频');
      return;
    }

    setDownloading(true);

    try {
      const filename = `${result.title}.mp4`;
      const downloadUrl = `${API_BASE_URL}/download?url=${encodeURIComponent(result.video_url)}&filename=${encodeURIComponent(filename)}`;
      
      // 创建下载链接
      const link = document.createElement('a');
      link.href = downloadUrl;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      
      message.success('开始下载...');
    } catch (err) {
      message.error('下载失败，请稍后重试');
    } finally {
      setDownloading(false);
    }
  };

  // 复制视频链接到剪贴板
  const handleCopyVideoUrl = async () => {
    if (result?.video_url) {
      try {
        await navigator.clipboard.writeText(result.video_url);
        message.success('视频链接已复制到剪贴板，可在浏览器中打开预览');
      } catch (err) {
        // 兼容较老的浏览器
        const textArea = document.createElement('textarea');
        textArea.value = result.video_url;
        document.body.appendChild(textArea);
        textArea.select();
        document.execCommand('copy');
        document.body.removeChild(textArea);
        message.success('视频链接已复制到剪贴板，可在浏览器中打开预览');
      }
    }
  };

  const handleClear = () => {
    setShareText('');
    setResult(null);
    setError(null);
  };

  return (
    <Layout className="app-layout">
      <Header className="app-header">
        <div className="header-content">
          <Title level={isMobile ? 3 : 2} style={{ color: 'white', margin: 0 }}>
            <PlayCircleOutlined style={{ marginRight: 8 }} />
            {isSmallMobile ? '抖音下载' : '抖音视频下载工具'}
          </Title>
        </div>
      </Header>
      
      <Content className="app-content">
        <div className="content-container">
          <Card className="main-card">
            <Space direction="vertical" size="large" style={{ width: '100%' }}>
              <div className="input-section">
                <Title level={4} className="section-title">
                  <LinkOutlined style={{ marginRight: 8 }} />
                  粘贴抖音分享内容
                </Title>
                <Paragraph type="secondary" style={{ marginBottom: 16 }}>
                  请将抖音分享的完整内容粘贴到下方文本框中，包括链接和描述文字
                </Paragraph>
                <TextArea
                  value={shareText}
                  onChange={(e) => setShareText(e.target.value)}
                  placeholder="例如：3.05 HVl:/ W@Z.ZM 02/08 张雪峰老师捐5000万   https://v.douyin.com/vpZ0u92mc0k/ 复制此链接，打开Dou音搜索，直接观看视频！"
                  rows={isMobile ? 3 : 4}
                  maxLength={1000}
                  showCount
                  size="large"
                  style={{ resize: 'none', fontSize: isSmallMobile ? '14px' : '16px' }}
                />
              </div>

              <div className="button-section">
                <Button 
                  type="primary" 
                  size="large"
                  onClick={handleParse}
                  loading={loading}
                  disabled={!shareText.trim()}
                  block={isMobile}
                >
                  解析视频链接
                </Button>
                <Button 
                  onClick={handleClear}
                  disabled={loading}
                  size="large"
                  block={isMobile}
                  style={{ minWidth: isMobile ? 'auto' : '100px' }}
                >
                  清空内容
                </Button>
              </div>

              {loading && (
                <div className="loading-container">
                  <Spin size="large" />
                  <Text type="secondary" style={{ marginTop: 16, display: 'block', textAlign: 'center' }}>
                    正在解析视频链接，请稍候...
                  </Text>
                </div>
              )}

              {error && (
                <Alert
                  message="解析失败"
                  description={error}
                  type="error"
                  showIcon
                  closable
                  onClose={() => setError(null)}
                />
              )}

              {result && (
                <Card 
                  title={<span><PlayCircleOutlined style={{ marginRight: 8 }} />解析结果</span>}
                  className="result-card"
                >
                  <Space direction="vertical" size="middle" style={{ width: '100%' }}>
                    <div className="result-info">
                      <Text strong>视频标题：</Text>
                      <Text style={{ display: 'block', marginTop: 4, fontSize: '16px', fontWeight: 500 }}>
                        {result.title}
                      </Text>
                    </div>
                    
                    <div className="result-info">
                      <Text strong>下载地址：</Text>
                      <Text 
                        code 
                        copyable={{ text: result.video_url, tooltips: ['点击复制', '复制成功'] }}
                        style={{ 
                          display: 'block', 
                          marginTop: 8, 
                          wordBreak: 'break-all',
                          fontSize: '12px',
                          lineHeight: '1.4'
                        }}
                      >
                        {result.video_url}
                      </Text>
                    </div>

                    <Divider style={{ margin: '16px 0' }} />

                    <div className="result-actions">
                      <Button 
                        type="primary" 
                        icon={<DownloadOutlined />}
                        size="large"
                        onClick={handleDownload}
                        loading={downloading}
                        block={isMobile}
                        style={{ flex: isMobile ? 'none' : 1, minWidth: '140px', marginBottom: isMobile ? '8px' : '0', marginRight: isMobile ? '0' : '8px' }}
                      >
                        下载视频
                      </Button>
                      <Button 
                        icon={<CopyOutlined />}
                        onClick={handleCopyVideoUrl}
                        size="large"
                        block={isMobile}
                        style={{ flex: isMobile ? 'none' : 1, minWidth: '140px' }}
                      >
                        复制链接预览
                      </Button>
                    </div>

                    <Alert
                      message="使用说明"
                      description="点击「下载视频」直接下载无水印视频到本地。点击「复制链接预览」可复制视频链接，然后在浏览器中打开进行预览。若下载失败，请尝试在浏览器中打开视频链接手动保存。"
                      type="info"
                      showIcon
                      style={{ fontSize: '14px' }}
                    />
                  </Space>
                </Card>
              )}
            </Space>
          </Card>
        </div>
      </Content>
      
      <Footer className="app-footer">
        <div className="footer-content">
          <Paragraph style={{ margin: 0, textAlign: 'center', color: '#666' }}>
            抖音视频下载工具 - 支持无水印视频下载 | 仅供学习交流使用
          </Paragraph>
        </div>
      </Footer>
    </Layout>
  );
}

export default App;
