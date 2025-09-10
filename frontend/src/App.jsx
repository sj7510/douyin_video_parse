import React, { useState } from 'react';
import { Layout, Typography, Card, Input, Button, Alert, Spin, Divider, Space, message } from 'antd';
import { DownloadOutlined, LinkOutlined, PlayCircleOutlined } from '@ant-design/icons';
import axios from 'axios';
import './App.css';

const { Header, Content, Footer } = Layout;
const { Title, Paragraph, Text } = Typography;
const { TextArea } = Input;

const API_BASE_URL = 'http://127.0.0.1:5000';

function App() {
  const [shareText, setShareText] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [downloading, setDownloading] = useState(false);

  const handleParse = async () => {
    if (!shareText.trim()) {
      message.error('请输入抖音分享内容');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await axios.post(`${API_BASE_URL}/api/parse`, {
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
      const downloadUrl = `${API_BASE_URL}/api/download?url=${encodeURIComponent(result.video_url)}&filename=${encodeURIComponent(filename)}`;
      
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

  const handlePreview = () => {
    if (result?.video_url) {
      window.open(result.video_url, '_blank');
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
          <Title level={2} style={{ color: 'white', margin: 0 }}>
            <PlayCircleOutlined style={{ marginRight: 8 }} />
            抖音视频下载工具
          </Title>
        </div>
      </Header>
      
      <Content className="app-content">
        <div className="content-container">
          <Card className="main-card">
            <Space direction="vertical" size="large" style={{ width: '100%' }}>
              <div>
                <Title level={4}>
                  <LinkOutlined style={{ marginRight: 8 }} />
                  粘贴抖音分享内容
                </Title>
                <Paragraph type="secondary">
                  请将抖音分享的完整内容粘贴到下方文本框中，包括链接和描述文字
                </Paragraph>
                <TextArea
                  value={shareText}
                  onChange={(e) => setShareText(e.target.value)}
                  placeholder="例如：3.05 HVl:/ W@Z.ZM 02/08 张雪峰老师捐5000万   https://v.douyin.com/vpZ0u92mc0k/ 复制此链接，打开Dou音搜索，直接观看视频！"
                  rows={4}
                  maxLength={1000}
                  showCount
                />
              </div>

              <div>
                <Space>
                  <Button 
                    type="primary" 
                    size="large"
                    onClick={handleParse}
                    loading={loading}
                    disabled={!shareText.trim()}
                  >
                    解析视频链接
                  </Button>
                  <Button 
                    onClick={handleClear}
                    disabled={loading}
                  >
                    清空内容
                  </Button>
                </Space>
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
                    <div>
                      <Text strong>视频标题：</Text>
                      <Text>{result.title}</Text>
                    </div>
                    
                    <div>
                      <Text strong>下载地址：</Text>
                      <Text 
                        code 
                        copyable={{ text: result.video_url }}
                        style={{ display: 'block', marginTop: 4, wordBreak: 'break-all' }}
                      >
                        {result.video_url}
                      </Text>
                    </div>

                    <Divider />

                    <div>
                      <Space>
                        <Button 
                          type="primary" 
                          icon={<DownloadOutlined />}
                          size="large"
                          onClick={handleDownload}
                          loading={downloading}
                        >
                          下载视频
                        </Button>
                        <Button 
                          icon={<PlayCircleOutlined />}
                          onClick={handlePreview}
                        >
                          在线预览
                        </Button>
                      </Space>
                    </div>

                    <Alert
                      message="下载说明"
                      description="点击「下载视频」将直接下载无水印视频文件到本地。如果下载失败，请尝试「在线预览」然后手动保存。"
                      type="info"
                      showIcon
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
