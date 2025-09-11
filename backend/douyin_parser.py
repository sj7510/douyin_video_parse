import re
import requests
from urllib.parse import unquote
from fake_useragent import UserAgent
import os


class DouyinParser:
    def __init__(self):
        self.ua = UserAgent()
        self.session = requests.Session()

        # 为Docker环境优化的请求配置
        self.session.verify = True  # 启用SSL验证
        self.session.timeout = 30   # 增加超时时间

        # 配置代理（如果环境变量中有的话）
        proxy_url = os.getenv('HTTP_PROXY') or os.getenv('http_proxy')
        if proxy_url:
            print(f"使用代理: {proxy_url}")
            self.session.proxies = {
                'http': proxy_url,
                'https': proxy_url
            }

        # 更真实的移动端User-Agent
        self.mobile_headers = {
            'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_1_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.1 Mobile/15E148 Safari/604.1',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0',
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

            # Docker环境优化：使用更真实的请求头
            enhanced_headers = self.mobile_headers.copy()
            enhanced_headers.update({
                'Referer': 'https://www.douyin.com/',
                'Origin': 'https://www.douyin.com',
                'X-Requested-With': 'XMLHttpRequest',
            })

            # 方法1: 使用HEAD请求（更真实的headers）
            try:
                response = self.session.head(
                    short_url,
                    headers=enhanced_headers,
                    allow_redirects=True,
                    timeout=15
                )
                if response.url and 'douyin.com' in response.url and '/home' not in response.url:
                    print(f"HEAD请求成功: {response.url}")
                    return response.url
            except Exception as e:
                print(f"HEAD请求失败: {e}")

            # 方法2: 使用GET请求（添加更多伪装）
            try:
                # 添加随机延迟模拟人类行为
                import time
                import random
                time.sleep(random.uniform(1, 3))

                response = self.session.get(
                    short_url,
                    headers=enhanced_headers,
                    allow_redirects=True,
                    timeout=20
                )
                if response.url and 'douyin.com' in response.url and '/home' not in response.url:
                    print(f"GET请求成功: {response.url}")
                    return response.url
                else:
                    print(f"GET请求重定向到了首页: {response.url}")
            except Exception as e:
                print(f"GET请求失败: {e}")

            # 方法3: 尝试修改User-Agent为桌面版
            try:
                desktop_headers = enhanced_headers.copy()
                desktop_headers['User-Agent'] = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                desktop_headers['Sec-Ch-Ua'] = '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"'
                desktop_headers['Sec-Ch-Ua-Mobile'] = '?0'
                desktop_headers['Sec-Ch-Ua-Platform'] = '"macOS"'

                response = self.session.get(
                    short_url,
                    headers=desktop_headers,
                    allow_redirects=True,
                    timeout=20
                )
                if response.url and 'douyin.com' in response.url and '/home' not in response.url:
                    print(f"桌面User-Agent成功: {response.url}")
                    return response.url
            except Exception as e:
                print(f"桌面User-Agent失败: {e}")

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
            print(f"开始获取网页信息: {video_url}")
            response = self.session.get(
                video_url,
                headers=self.mobile_headers,
                timeout=15
            )

            if response.status_code != 200:
                print(f"网页请求失败，状态码: {response.status_code}")
                return None

            html_content = response.text
            print(f"获取到页面内容，长度: {len(html_content)}")

            # 打印页面内容的一小部分用于调试
            print(f"页面内容预览: {html_content[:500]}...")

            # 方法1: 从script标签中提取视频信息
            print("尝试方法1: 从script标签提取")
            video_info = self._extract_from_script_tags(html_content)
            if video_info:
                print(f"方法1成功: {video_info}")
                return video_info

            # 方法2: 从页面API调用中提取
            print("尝试方法2: 从API调用提取")
            api_info = self._extract_from_api_calls(html_content)
            if api_info:
                print(f"方法2成功: {api_info}")
                return api_info

            # 方法3: 从meta标签中提取
            print("尝试方法3: 从meta标签提取")
            meta_info = self._extract_from_meta_tags(html_content)
            if meta_info:
                print(f"方法3成功: {meta_info}")
                return meta_info

            # 方法4: 尝试查找更多的URL模式
            print("尝试方法4: 查找更多URL模式")
            pattern_info = self._extract_with_more_patterns(html_content)
            if pattern_info:
                print(f"方法4成功: {pattern_info}")
                return pattern_info

            print("所有提取方法都失败")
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

    def _extract_from_meta_tags(self, html_content):
        """从meta标签中提取视频信息"""
        try:
            print("开始从meta标签提取")

            # 查找meta标签中的视频URL
            meta_patterns = [
                r'<meta[^>]*property=["\']og:video["\'][^>]*content=["\']([^"\'>]+)["\']',
                r'<meta[^>]*property=["\']twitter:player:stream["\'][^>]*content=["\']([^"\'>]+)["\']',
                r'<meta[^>]*name=["\']video_src["\'][^>]*content=["\']([^"\'>]+)["\']',
            ]

            for pattern in meta_patterns:
                matches = re.findall(pattern, html_content, re.IGNORECASE)
                print(f"meta模式 {pattern} 找到 {len(matches)} 个匹配")
                for url in matches:
                    if self._is_valid_video_url(url):
                        return {
                            'video_url': url.replace('playwm', 'play'),
                            'title': '抖音视频'
                        }

            return None
        except Exception as e:
            print(f"meta标签提取失败: {e}")
            return None

    def _extract_with_more_patterns(self, html_content):
        """使用更多模式提取视频信息"""
        try:
            print("开始使用更多模式提取")

            # 更多的视频URL模式
            patterns = [
                # 直接匹配aweme域名的视频链接
                r'https://[^\s"\'>]*?aweme[^\s"\'>]*?video_id=[^\s"\'>]*',
                r'https://[^\s"\'>]*?snssdk[^\s"\'>]*?play[^\s"\'>]*',
                # JSON中的视频地址
                r'"video_url"\s*:\s*"([^"]+)"',
                r'"playAddr"\s*:\s*"([^"]+)"',
                r'"play_addr"\s*:\s*{[^}]*"url_list"\s*:\s*\[[^\]]*"([^"]*aweme[^"]*play[^"]*)"',
                # 更宽泛的匹配
                r'"([^"]*aweme[^"]*play[^"]*video_id=[^"]*?)"',
                r'"([^"]*snssdk[^"]*play[^"]*?)"'
            ]

            for i, pattern in enumerate(patterns):
                print(f"尝试模式 {i+1}: {pattern[:50]}...")
                matches = re.findall(pattern, html_content, re.IGNORECASE)
                print(f"模式 {i+1} 找到 {len(matches)} 个匹配")

                for url in matches:
                    # 清理URL
                    clean_url = unquote(url).replace(
                        '\\/', '/').replace('\\u0026', '&')
                    print(f"检查URL: {clean_url[:100]}...")

                    if self._is_valid_video_url(clean_url):
                        print(f"找到有效视频URL: {clean_url}")
                        return {
                            'video_url': clean_url.replace('playwm', 'play'),
                            'title': '抖音视频'
                        }
                    # 如果不满足严格条件，但包含关键字，也尝试使用
                    elif ('aweme' in clean_url or 'snssdk' in clean_url) and 'play' in clean_url:
                        print(f"找到可能的视频URL: {clean_url}")
                        return {
                            'video_url': clean_url.replace('playwm', 'play'),
                            'title': '抖音视频'
                        }

            return None
        except Exception as e:
            print("更多模式提取失败: {e}")
            return None

    def _is_video_page_url(self, url):
        """检查URL是否是有效的视频页面"""
        if not isinstance(url, str):
            return False

        # 检查是否包含视频ID或视频相关路径
        video_indicators = [
            '/video/',
            '/share/video/',
            'video_id=',
            'aweme_id=',
            'modal_id='
        ]

        return any(indicator in url for indicator in video_indicators)

    def _is_valid_page_content(self, html_content):
        """检查页面内容是否正常"""
        if not html_content or len(html_content) < 100:
            return False

        # 检查是否包含HTML标签
        html_indicators = ['<html', '<head', '<body', '<div', '<script']
        has_html = any(indicator in html_content.lower()
                       for indicator in html_indicators)

        if not has_html:
            print("页面内容不包含HTML标签")
            return False

        # 检查是否是错误页面
        error_indicators = ['页面不存在', '404', '网页无法访问', 'page not found']
        has_error = any(indicator in html_content.lower()
                        for indicator in error_indicators)

        if has_error:
            print("检测到错误页面标识")
            return False

        return True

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
