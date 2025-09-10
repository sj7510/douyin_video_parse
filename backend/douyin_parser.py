import re
import requests
from urllib.parse import unquote
from fake_useragent import UserAgent


class DouyinParser:
    def __init__(self):
        self.ua = UserAgent()
        self.session = requests.Session()

        # 移动端User-Agent
        self.mobile_headers = {
            'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Mobile/15E148 Safari/604.1',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }

    def extract_url_from_share_text(self, share_text):
        """从分享文本中提取抖音链接"""
        # 匹配各种抖音链接格式，支持更复杂的字符组合
        patterns = [
            # v.douyin.com短链接，支持连字符和下划线
            r'https://v\.douyin\.com/[A-Za-z0-9\-_]+/?',
            r'https://www\.douyin\.com/[\w\d/\-_]+/?',  # www.douyin.com长链接
            r'https://vm\.tiktok\.com/[\w\d\-_]+/?',  # TikTok链接
            r'https://www\.iesdouyin\.com/[\w\d/\-_?=&]+/?',  # iesdouyin.com链接
        ]

        for pattern in patterns:
            match = re.search(pattern, share_text)
            if match:
                url = match.group(0)
                # 确保URL以/结尾，有助于重定向解析
                if not url.endswith('/'):
                    url += '/'
                print(f"提取到URL: {url}")
                return url

        return None

    def resolve_redirect_url(self, short_url):
        """解析短链接重定向获取真实URL"""
        try:
            # 尝试多种方式解析重定向
            print(f"尝试解析重定向: {short_url}")

            # 方法1: 使用HEAD请求
            try:
                response = self.session.head(
                    short_url,
                    headers=self.mobile_headers,
                    allow_redirects=True,
                    timeout=10
                )
                if response.url and 'douyin.com' in response.url and '/home' not in response.url:
                    print(f"HEAD请求成功: {response.url}")
                    return response.url
            except Exception as e:
                print(f"HEAD请求失败: {e}")

            # 方法2: 使用GET请求
            try:
                response = self.session.get(
                    short_url,
                    headers=self.mobile_headers,
                    allow_redirects=True,
                    timeout=15
                )
                if response.url and 'douyin.com' in response.url and '/home' not in response.url:
                    print(f"GET请求成功: {response.url}")
                    return response.url
                else:
                    print(f"GET请求重定向到了首页: {response.url}")
            except Exception as e:
                print(f"GET请求失败: {e}")

            # 方法3: 尝试修改User-Agent
            try:
                desktop_headers = self.mobile_headers.copy()
                desktop_headers['User-Agent'] = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

                response = self.session.get(
                    short_url,
                    headers=desktop_headers,
                    allow_redirects=True,
                    timeout=15
                )
                if response.url and 'douyin.com' in response.url and '/home' not in response.url:
                    print(f"桥面User-Agent成功: {response.url}")
                    return response.url
            except Exception as e:
                print(f"桥面User-Agent失败: {e}")

            print(f"所有重定向方法都失败，返回原始URL")
            return short_url

        except Exception as e:
            print(f"解析重定向失败: {e}")
            return short_url

    def extract_video_id_from_url(self, url):
        """从URL中提取video_id"""
        # 匹配video_id的几种模式
        patterns = [
            r'/video/(\d+)',  # /video/7123456789
            r'modal_id=(\d+)',  # modal_id=7123456789
            r'aweme_id=(\d+)',  # aweme_id=7123456789
        ]

        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)

        return None

    def get_video_info_from_web_page(self, video_url):
        """从网页中获取视频信息"""
        try:
            response = self.session.get(
                video_url,
                headers=self.mobile_headers,
                timeout=15
            )

            if response.status_code != 200:
                return None

            html_content = response.text

            # 方法1: 从script标签中提取视频信息
            video_info = self._extract_from_script_tags(html_content)
            if video_info:
                return video_info

            # 方法2: 从页面API调用中提取
            api_info = self._extract_from_api_calls(html_content)
            if api_info:
                return api_info

            return None

        except Exception as e:
            print(f"获取网页信息失败: {e}")
            return None

    def _extract_from_script_tags(self, html_content):
        """从script标签中提取视频信息"""
        try:
            # 查找包含视频数据的script标签
            script_pattern = r'<script[^>]*>.*?window\._ROUTER_DATA\s*=\s*({.*?})</script>'
            script_match = re.search(script_pattern, html_content, re.DOTALL)

            if script_match:
                import json
                data = json.loads(script_match.group(1))

                # 递归查找视频URL
                video_urls = self._find_video_urls_in_data(data)
                if video_urls:
                    return {
                        'video_url': video_urls[0],
                        'video_urls': video_urls,
                        'title': self._extract_title_from_data(data)
                    }

            # 尝试其他script标签模式
            patterns = [
                r'playAddr["\']:\s*["\']([^"\']+)["\']',
                r'src["\']:\s*["\']([^"\']*aweme[^"\']*)["\']',
                r'video_url["\']:\s*["\']([^"\']+)["\']'
            ]

            for pattern in patterns:
                matches = re.findall(pattern, html_content)
                if matches:
                    for url in matches:
                        if 'aweme' in url and ('play' in url or 'playwm' in url):
                            return {
                                'video_url': url.replace('playwm', 'play'),
                                'title': '抖音视频'
                            }

            return None

        except Exception as e:
            print(f"从script标签提取信息失败: {e}")
            return None

    def _extract_from_api_calls(self, html_content):
        """从API调用中提取视频信息"""
        try:
            # 查找可能的API URL
            api_patterns = [
                r'https://[^"\']*?aweme[^"\']*?play[^"\']*',
                r'https://[^"\']*?video_id=[^"\']*',
            ]

            for pattern in api_patterns:
                matches = re.findall(pattern, html_content)
                if matches:
                    for url in matches:
                        # 清理URL并处理转义字符
                        clean_url = unquote(url).replace('\\/', '/')
                        if self._is_valid_video_url(clean_url):
                            return {
                                'video_url': clean_url.replace('playwm', 'play'),
                                'title': '抖音视频'
                            }

            return None

        except Exception as e:
            print(f"从API调用提取信息失败: {e}")
            return None

    def _find_video_urls_in_data(self, data, depth=0):
        """递归查找数据中的视频URL"""
        if depth > 10:  # 防止无限递归
            return []

        video_urls = []

        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, str) and self._is_valid_video_url(value):
                    video_urls.append(value)
                elif isinstance(value, (dict, list)):
                    video_urls.extend(
                        self._find_video_urls_in_data(value, depth + 1))
        elif isinstance(data, list):
            for item in data:
                if isinstance(item, str) and self._is_valid_video_url(item):
                    video_urls.append(item)
                elif isinstance(item, (dict, list)):
                    video_urls.extend(
                        self._find_video_urls_in_data(item, depth + 1))

        return video_urls

    def _extract_title_from_data(self, data):
        """从数据中提取视频标题"""
        try:
            # 常见的标题字段
            title_keys = ['title', 'desc', 'description', 'content', 'text']

            def search_title(obj, depth=0):
                if depth > 5:
                    return None

                if isinstance(obj, dict):
                    for key in title_keys:
                        if key in obj and isinstance(obj[key], str) and obj[key].strip():
                            return obj[key].strip()

                    for value in obj.values():
                        if isinstance(value, (dict, list)):
                            result = search_title(value, depth + 1)
                            if result:
                                return result

                elif isinstance(obj, list):
                    for item in obj:
                        if isinstance(item, (dict, list)):
                            result = search_title(item, depth + 1)
                            if result:
                                return result

                return None

            return search_title(data) or '抖音视频'

        except Exception:
            return '抖音视频'

    def _is_valid_video_url(self, url):
        """检查是否为有效的视频URL"""
        if not isinstance(url, str):
            return False

        return ('aweme' in url and
                ('play' in url or 'playwm' in url) and
                'video_id=' in url and
                url.startswith('http'))

    def parse_douyin_share(self, share_text):
        """解析抖音分享文本，返回视频下载信息"""
        try:
            # 1. 提取URL
            url = self.extract_url_from_share_text(share_text)
            if not url:
                return {'success': False, 'error': '未找到有效的抖音链接'}

            print(f"提取到URL: {url}")

            # 2. 解析重定向
            real_url = self.resolve_redirect_url(url)
            print(f"重定向后URL: {real_url}")

            # 3. 获取视频信息
            video_info = self.get_video_info_from_web_page(real_url)
            if not video_info:
                return {'success': False, 'error': '无法获取视频信息'}

            print(f"获取到视频信息: {video_info}")

            # 4. 确保视频URL是无水印的
            video_url = video_info['video_url'].replace('playwm', 'play')

            return {
                'success': True,
                'video_url': video_url,
                'title': video_info.get('title', '抖音视频'),
                'original_url': real_url
            }

        except Exception as e:
            print(f"解析失败: {e}")
            return {'success': False, 'error': f'解析过程中出现错误: {str(e)}'}
