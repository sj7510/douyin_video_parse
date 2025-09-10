import re
from urllib.parse import urlparse


def is_valid_douyin_url(url):
    """检查是否为有效的抖音URL"""
    if not url:
        return False

    valid_domains = [
        'v.douyin.com',
        'www.douyin.com',
        'vm.tiktok.com'
    ]

    try:
        parsed = urlparse(url)
        return parsed.netloc in valid_domains
    except:
        return False


def clean_share_text(text):
    """清理分享文本，移除多余的空白字符"""
    if not text:
        return ""

    # 移除多余的空白字符
    cleaned = re.sub(r'\s+', ' ', text.strip())
    return cleaned


def extract_video_title_from_share_text(share_text):
    """从分享文本中提取视频标题"""
    try:
        # 移除URL和一些常见的分享文案
        text = share_text

        # 移除URL
        text = re.sub(r'https?://[^\s]+', '', text)

        # 移除一些常见的分享文案
        remove_patterns = [
            r'复制此链接.*?！',
            r'打开.*?搜索',
            r'直接观看视频',
            r'\d+\.\d+\s+\w+:/',
            r'#\w+',  # 话题标签
        ]

        for pattern in remove_patterns:
            text = re.sub(pattern, '', text, flags=re.IGNORECASE)

        # 清理空白字符
        title = clean_share_text(text)

        # 如果标题太短或为空，返回默认标题
        if len(title.strip()) < 3:
            return "抖音视频"

        return title[:100]  # 限制标题长度

    except Exception:
        return "抖音视频"


def format_file_size(size_bytes):
    """格式化文件大小"""
    if size_bytes == 0:
        return "0B"

    size_names = ["B", "KB", "MB", "GB"]
    import math
    i = int(math.floor(math.log(size_bytes, 1024)))
    p = math.pow(1024, i)
    s = round(size_bytes / p, 2)
    return f"{s} {size_names[i]}"


def validate_video_url(url):
    """验证视频URL的有效性"""
    if not url:
        return False

    # 检查是否包含必要的参数
    required_params = ['video_id']
    for param in required_params:
        if param not in url:
            return False

    # 检查是否为支持的域名
    try:
        parsed = urlparse(url)
        valid_hosts = ['aweme.snssdk.com', 'www.douyin.com']
        return any(host in parsed.netloc for host in valid_hosts)
    except:
        return False
