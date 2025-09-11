from flask import Flask, request, jsonify, Response, send_file
from flask_cors import CORS
import requests
import os
import tempfile
from douyin_parser import DouyinParser
from utils import is_valid_douyin_url, extract_video_title_from_share_text, format_file_size
import threading
import time
from urllib.parse import quote

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 创建解析器实例
parser = DouyinParser()

# 存储下载任务的状态
download_tasks = {}


@app.route('/', methods=['GET'])
def index():
    """首页"""
    return jsonify({
        'message': '抖音视频下载工具API',
        'version': '1.0.0',
        'endpoints': {
            '/api/parse': 'POST - 解析抖音分享链接',
            '/api/download': 'GET - 下载视频文件',
            '/api/video-info': 'GET - 获取视频信息'
        }
    })


@app.route('/api/parse', methods=['POST'])
def parse_douyin():
    """解析抖音分享链接"""
    try:
        data = request.get_json()

        if not data or 'share_text' not in data:
            return jsonify({
                'success': False,
                'error': '请提供分享文本内容'
            }), 400

        share_text = data['share_text'].strip()

        if not share_text:
            return jsonify({
                'success': False,
                'error': '分享文本不能为空'
            }), 400

        print(f"收到解析请求: {share_text[:100]}...")

        # 使用解析器解析
        result = parser.parse_douyin_share(share_text)

        if result['success']:
            # 尝试从分享文本中提取更好的标题
            extracted_title = extract_video_title_from_share_text(share_text)
            if extracted_title and extracted_title != "抖音视频":
                result['title'] = extracted_title

            print(f"解析成功: {result['title']}")
            return jsonify(result)
        else:
            print(f"解析失败: {result['error']}")
            return jsonify(result), 400

    except Exception as e:
        print(f"API解析出错: {e}")
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500


@app.route('/api/video-info', methods=['GET'])
def get_video_info():
    """获取视频信息（不下载）"""
    try:
        video_url = request.args.get('url')

        if not video_url:
            return jsonify({
                'success': False,
                'error': '请提供视频URL'
            }), 400

        # 发送HEAD请求获取文件信息
        headers = {
            'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Mobile/15E148 Safari/604.1',
            'Referer': 'https://www.douyin.com/'
        }

        response = requests.head(video_url, headers=headers, timeout=10)

        if response.status_code == 200:
            content_length = response.headers.get('content-length')
            content_type = response.headers.get('content-type', '')

            info = {
                'success': True,
                'url': video_url,
                'content_type': content_type,
                'status_code': response.status_code
            }

            if content_length:
                info['size'] = int(content_length)
                info['size_formatted'] = format_file_size(int(content_length))

            return jsonify(info)
        else:
            return jsonify({
                'success': False,
                'error': f'无法访问视频URL，状态码: {response.status_code}'
            }), 400

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'获取视频信息失败: {str(e)}'
        }), 500


@app.route('/api/download', methods=['GET'])
def download_video():
    """下载视频文件"""
    try:
        video_url = request.args.get('url')
        filename = request.args.get('filename', '抖音视频.mp4')

        if not video_url:
            return jsonify({
                'success': False,
                'error': '请提供视频URL'
            }), 400

        print(f"开始下载视频: {video_url}")

        # 设置移动端请求头
        headers = {
            'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Mobile/15E148 Safari/604.1',
            'Referer': 'https://www.douyin.com/',
            'Accept': 'video/webm,video/ogg,video/*;q=0.9,application/ogg;q=0.7,audio/*;q=0.6,*/*;q=0.5',
            'Accept-Encoding': 'identity',
            'Range': 'bytes=0-'
        }

        # 发送流式请求
        response = requests.get(
            video_url, headers=headers, stream=True, timeout=30)

        if response.status_code in [200, 206]:
            # 设置响应头
            def generate():
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        yield chunk

            # 确保文件名安全
            safe_filename = quote(filename.encode('utf-8'))

            flask_response = Response(
                generate(),
                content_type='video/mp4',
                headers={
                    'Content-Disposition': f'attachment; filename*=UTF-8\'\'{safe_filename}',
                    'Content-Length': response.headers.get('content-length', ''),
                    'Accept-Ranges': 'bytes'
                }
            )

            print(f"下载开始，文件名: {filename}")
            return flask_response

        else:
            print(f"下载失败，状态码: {response.status_code}")
            return jsonify({
                'success': False,
                'error': f'下载失败，状态码: {response.status_code}'
            }), 400

    except requests.exceptions.Timeout:
        return jsonify({
            'success': False,
            'error': '下载超时，请稍后重试'
        }), 504

    except Exception as e:
        print(f"下载出错: {e}")
        return jsonify({
            'success': False,
            'error': f'下载失败: {str(e)}'
        }), 500


@app.route('/api/download-async', methods=['POST'])
def download_video_async():
    """异步下载视频文件"""
    try:
        data = request.get_json()
        video_url = data.get('url')
        filename = data.get('filename', '抖音视频.mp4')

        if not video_url:
            return jsonify({
                'success': False,
                'error': '请提供视频URL'
            }), 400

        # 生成任务ID
        task_id = f"download_{int(time.time() * 1000)}"

        # 初始化任务状态
        download_tasks[task_id] = {
            'status': 'starting',
            'progress': 0,
            'filename': filename,
            'error': None,
            'file_path': None
        }

        # 启动下载线程
        thread = threading.Thread(
            target=_download_video_background,
            args=(task_id, video_url, filename)
        )
        thread.daemon = True
        thread.start()

        return jsonify({
            'success': True,
            'task_id': task_id,
            'message': '下载任务已开始'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'创建下载任务失败: {str(e)}'
        }), 500


@app.route('/api/download-status/<task_id>', methods=['GET'])
def get_download_status(task_id):
    """获取下载任务状态"""
    if task_id not in download_tasks:
        return jsonify({
            'success': False,
            'error': '任务不存在'
        }), 404

    task = download_tasks[task_id]
    return jsonify({
        'success': True,
        'task_id': task_id,
        'status': task['status'],
        'progress': task['progress'],
        'filename': task['filename'],
        'error': task['error']
    })


@app.route('/api/download-file/<task_id>', methods=['GET'])
def download_completed_file(task_id):
    """下载已完成的文件"""
    if task_id not in download_tasks:
        return jsonify({
            'success': False,
            'error': '任务不存在'
        }), 404

    task = download_tasks[task_id]

    if task['status'] != 'completed':
        return jsonify({
            'success': False,
            'error': '文件尚未下载完成'
        }), 400

    if not task['file_path'] or not os.path.exists(task['file_path']):
        return jsonify({
            'success': False,
            'error': '文件不存在'
        }), 404

    try:
        return send_file(
            task['file_path'],
            as_attachment=True,
            download_name=task['filename'],
            mimetype='video/mp4'
        )
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'文件下载失败: {str(e)}'
        }), 500


def _download_video_background(task_id, video_url, filename):
    """后台下载视频文件"""
    try:
        download_tasks[task_id]['status'] = 'downloading'

        headers = {
            'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Mobile/15E148 Safari/604.1',
            'Referer': 'https://www.douyin.com/'
        }

        response = requests.get(
            video_url, headers=headers, stream=True, timeout=60)

        if response.status_code not in [200, 206]:
            raise Exception(f"下载失败，状态码: {response.status_code}")

        # 创建临时文件
        temp_dir = tempfile.gettempdir()
        file_path = os.path.join(temp_dir, f"{task_id}_{filename}")

        total_size = int(response.headers.get('content-length', 0))
        downloaded_size = 0

        with open(file_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded_size += len(chunk)

                    if total_size > 0:
                        progress = int((downloaded_size / total_size) * 100)
                        download_tasks[task_id]['progress'] = progress

        download_tasks[task_id]['status'] = 'completed'
        download_tasks[task_id]['progress'] = 100
        download_tasks[task_id]['file_path'] = file_path

    except Exception as e:
        download_tasks[task_id]['status'] = 'error'
        download_tasks[task_id]['error'] = str(e)


if __name__ == '__main__':
    print("抖音视频下载工具 API 服务启动中...")
    print("API地址: http://127.0.0.1:5000")
    print("支持的接口:")
    print("  POST /api/parse - 解析抖音分享链接")
    print("  GET  /api/download - 下载视频文件")
    print("  GET  /api/video-info - 获取视频信息")

    # 根据环境变量决定运行模式
    import os
    env = os.getenv('FLASK_ENV', 'development')

    if env == 'production':
        # 生产环境配置
        port = int(os.getenv('PORT', 5000))  # 优先使用环境变量，默认5000
        print(f"生产模式启动，监听 0.0.0.0:{port}")
        app.run(host='0.0.0.0', port=port, debug=False)
    else:
        # 开发环境配置
        print(f"开发模式启动，监听 127.0.0.1:5000")
        app.run(host='127.0.0.1', port=5000, debug=True)
