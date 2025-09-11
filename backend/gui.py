#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
抖音视频下载工具 - GUI界面
使用tkinter实现的图形界面
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import requests
import json
import threading
import os
import tempfile
from urllib.parse import quote


class DouyinDownloaderGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.setup_window()
        self.setup_widgets()
        self.api_base = "http://127.0.0.1:5000"
        
    def setup_window(self):
        """设置窗口属性"""
        self.root.title("抖音视频下载工具 v1.0")
        self.root.geometry("600x700")
        self.root.resizable(True, True)
        
        # 设置窗口居中
        self.center_window()
        
        # 设置窗口图标（如果有的话）
        try:
            self.root.iconbitmap('icon.ico')
        except:
            pass  # 如果没有图标文件，忽略错误
    
    def center_window(self):
        """将窗口居中显示"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # 标题
        title_label = ttk.Label(main_frame, text="抖音视频下载工具", 
                               font=("Microsoft YaHei", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # 分享内容输入区域
        ttk.Label(main_frame, text="粘贴抖音分享内容:", 
                 font=("Microsoft YaHei", 10)).grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        
        # 输入文本框
        self.share_text = scrolledtext.ScrolledText(main_frame, height=8, width=60,
                                                   font=("Microsoft YaHei", 9))
        self.share_text.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        main_frame.rowconfigure(2, weight=1)
        
        # 按钮区域
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=(0, 20))
        
        # 解析按钮
        self.parse_button = ttk.Button(button_frame, text="解析视频", 
                                      command=self.parse_video, width=15)
        self.parse_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # 下载按钮
        self.download_button = ttk.Button(button_frame, text="下载视频", 
                                         command=self.download_video, width=15,
                                         state=tk.DISABLED)
        self.download_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # 清空按钮
        clear_button = ttk.Button(button_frame, text="清空", 
                                 command=self.clear_all, width=10)
        clear_button.pack(side=tk.LEFT)
        
        # 结果显示区域
        ttk.Label(main_frame, text="解析结果:", 
                 font=("Microsoft YaHei", 10)).grid(row=4, column=0, sticky=tk.W, pady=(0, 5))
        
        # 结果信息框架
        result_frame = ttk.LabelFrame(main_frame, text="视频信息", padding="10")
        result_frame.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        result_frame.columnconfigure(1, weight=1)
        
        # 视频标题
        ttk.Label(result_frame, text="标题:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.title_var = tk.StringVar()
        title_entry = ttk.Entry(result_frame, textvariable=self.title_var, state="readonly")
        title_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=2, padx=(10, 0))
        
        # 视频URL
        ttk.Label(result_frame, text="视频URL:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.url_var = tk.StringVar()
        url_entry = ttk.Entry(result_frame, textvariable=self.url_var, state="readonly")
        url_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=2, padx=(10, 0))
        
        # 文件大小
        ttk.Label(result_frame, text="文件大小:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.size_var = tk.StringVar()
        size_entry = ttk.Entry(result_frame, textvariable=self.size_var, state="readonly")
        size_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=2, padx=(10, 0))
        
        # 进度条
        ttk.Label(main_frame, text="下载进度:", 
                 font=("Microsoft YaHei", 10)).grid(row=6, column=0, sticky=tk.W, pady=(0, 5))
        
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=7, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 状态标签
        self.status_var = tk.StringVar(value="就绪")
        status_label = ttk.Label(main_frame, textvariable=self.status_var, 
                                font=("Microsoft YaHei", 9))
        status_label.grid(row=8, column=0, columnspan=2)
        
        # 存储解析结果
        self.parsed_data = None
    
    def clear_all(self):
        """清空所有内容"""
        self.share_text.delete(1.0, tk.END)
        self.title_var.set("")
        self.url_var.set("")
        self.size_var.set("")
        self.status_var.set("就绪")
        self.download_button.config(state=tk.DISABLED)
        self.parsed_data = None
        self.progress.stop()
    
    def parse_video(self):
        """解析视频"""
        share_content = self.share_text.get(1.0, tk.END).strip()
        
        if not share_content:
            messagebox.showwarning("警告", "请先粘贴抖音分享内容")
            return
        
        # 在后台线程中执行解析
        threading.Thread(target=self._parse_video_thread, 
                        args=(share_content,), daemon=True).start()
    
    def _parse_video_thread(self, share_content):
        """解析视频的后台线程"""
        try:
            # 更新UI状态
            self.root.after(0, lambda: [
                self.parse_button.config(state=tk.DISABLED),
                self.status_var.set("正在解析..."),
                self.progress.start()
            ])
            
            # 发送解析请求
            response = requests.post(
                f"{self.api_base}/api/parse",
                json={"share_text": share_content},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                if data['success']:
                    self.parsed_data = data
                    
                    # 获取视频信息
                    self._get_video_info(data['video_url'])
                    
                    # 更新UI
                    self.root.after(0, lambda: [
                        self.title_var.set(data.get('title', '未知标题')),
                        self.url_var.set(data['video_url'][:50] + '...' if len(data['video_url']) > 50 else data['video_url']),
                        self.download_button.config(state=tk.NORMAL),
                        self.status_var.set("解析成功！"),
                        self.progress.stop()
                    ])
                else:
                    self.root.after(0, lambda: [
                        self.status_var.set(f"解析失败: {data['error']}"),
                        self.progress.stop()
                    ])
                    messagebox.showerror("错误", f"解析失败: {data['error']}")
            else:
                error_msg = f"请求失败，状态码: {response.status_code}"
                self.root.after(0, lambda: [
                    self.status_var.set(error_msg),
                    self.progress.stop()
                ])
                messagebox.showerror("错误", error_msg)
                
        except requests.exceptions.ConnectionError:
            error_msg = "无法连接到后端服务，请确保程序正常启动"
            self.root.after(0, lambda: [
                self.status_var.set(error_msg),
                self.progress.stop()
            ])
            messagebox.showerror("连接错误", error_msg)
        except Exception as e:
            error_msg = f"解析出错: {str(e)}"
            self.root.after(0, lambda: [
                self.status_var.set(error_msg),
                self.progress.stop()
            ])
            messagebox.showerror("错误", error_msg)
        finally:
            self.root.after(0, lambda: self.parse_button.config(state=tk.NORMAL))
    
    def _get_video_info(self, video_url):
        """获取视频信息"""
        try:
            response = requests.get(
                f"{self.api_base}/api/video-info",
                params={"url": video_url},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data['success'] and 'size_formatted' in data:
                    self.root.after(0, lambda: self.size_var.set(data['size_formatted']))
        except:
            pass  # 获取文件大小失败不影响主流程
    
    def download_video(self):
        """下载视频"""
        if not self.parsed_data:
            messagebox.showwarning("警告", "请先解析视频")
            return
        
        # 选择保存位置
        filename = self.parsed_data.get('title', '抖音视频') + '.mp4'
        # 清理文件名中的非法字符
        filename = self._clean_filename(filename)
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".mp4",
            filetypes=[("MP4 视频文件", "*.mp4"), ("所有文件", "*.*")],
            initialname=filename
        )
        
        if not file_path:
            return
        
        # 在后台线程中执行下载
        threading.Thread(target=self._download_video_thread, 
                        args=(self.parsed_data['video_url'], file_path), 
                        daemon=True).start()
    
    def _download_video_thread(self, video_url, file_path):
        """下载视频的后台线程"""
        try:
            # 更新UI状态
            self.root.after(0, lambda: [
                self.download_button.config(state=tk.DISABLED),
                self.status_var.set("正在下载..."),
                self.progress.start()
            ])
            
            # 发送下载请求
            response = requests.get(
                f"{self.api_base}/api/download",
                params={"url": video_url, "filename": os.path.basename(file_path)},
                stream=True,
                timeout=60
            )
            
            if response.status_code == 200:
                # 写入文件
                with open(file_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                
                # 更新UI
                self.root.after(0, lambda: [
                    self.status_var.set(f"下载完成: {file_path}"),
                    self.progress.stop()
                ])
                
                # 询问是否打开文件夹
                result = messagebox.askyesno("下载完成", 
                                           f"视频已下载到:\n{file_path}\n\n是否打开文件所在文件夹?")
                if result:
                    self._open_file_location(file_path)
            else:
                error_msg = f"下载失败，状态码: {response.status_code}"
                self.root.after(0, lambda: [
                    self.status_var.set(error_msg),
                    self.progress.stop()
                ])
                messagebox.showerror("错误", error_msg)
                
        except Exception as e:
            error_msg = f"下载出错: {str(e)}"
            self.root.after(0, lambda: [
                self.status_var.set(error_msg),
                self.progress.stop()
            ])
            messagebox.showerror("错误", error_msg)
        finally:
            self.root.after(0, lambda: self.download_button.config(state=tk.NORMAL))
    
    def _clean_filename(self, filename):
        """清理文件名中的非法字符"""
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        return filename
    
    def _open_file_location(self, file_path):
        """打开文件所在文件夹"""
        try:
            import platform
            system = platform.system()
            if system == 'Windows':
                os.startfile(os.path.dirname(file_path))
            elif system == 'Darwin':  # macOS
                os.system(f'open "{os.path.dirname(file_path)}"')
            elif system == 'Linux':
                os.system(f'xdg-open "{os.path.dirname(file_path)}"')
        except:
            pass  # 打开失败不影响主流程
    
    def run(self):
        """运行GUI"""
        # 检查后端服务
        try:
            response = requests.get(f"{self.api_base}/", timeout=5)
            if response.status_code != 200:
                raise Exception("后端服务响应异常")
        except:
            messagebox.showerror("错误", 
                               "无法连接到后端服务！\n\n请确保:\n1. 程序正常启动\n2. 端口5000未被占用\n3. 没有防火墙阻止")
            return
        
        self.status_var.set("后端服务连接正常，就绪")
        self.root.mainloop()


if __name__ == '__main__':
    gui = DouyinDownloaderGUI()
    gui.run()