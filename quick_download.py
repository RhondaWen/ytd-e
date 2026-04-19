#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YouTube视频下载器 - 快速命令行版本
支持直接指定质量和文件名，支持自定义下载路径
优化版本：集成 aria2 多线程下载器，大幅提升下载速度
"""

import sys
import ssl
import certifi

# 修复 SSL 证书验证问题（必须在导入其他模块之前）
# 使用 certifi 提供的证书包，比禁用验证更安全
try:
    ssl_context = ssl.create_default_context(cafile=certifi.where())
    ssl._create_default_https_context = lambda: ssl_context
except Exception:
    # 如果 certifi 方式失败，使用不验证方式作为备用
    ssl._create_default_https_context = ssl._create_unverified_context

import yt_dlp
from pathlib import Path
import os
import shutil

# 代理配置 - 从环境变量读取，未设置则不使用代理
PROXY = os.environ.get('YTD_PROXY', '')  # 例如: http://127.0.0.1:7897

# Cookie配置 - 从浏览器导出cookies，用于绕过机器人验证
# 格式: 浏览器名称，如 'chrome', 'firefox', 'edge', 'safari' 等
# 设置环境变量 YTD_COOKIES_BROWSER=chrome 即可
COOKIES_BROWSER = os.environ.get('YTD_COOKIES_BROWSER', '')  # 例如: chrome

# aria2 线程数配置 - 默认16线程，可通过环境变量调整
ARIA2_THREADS = int(os.environ.get('YTD_ARIA2_THREADS', '16'))


def find_aria2c():
    """查找 aria2c 可执行文件路径"""
    # 首先检查 PATH
    aria2c_path = shutil.which('aria2c')
    if aria2c_path:
        return aria2c_path

    # 如果不在 PATH，检查常见的 MSYS2 安装位置
    common_paths = [
        '/mingw64/bin/aria2c.exe',
        '/ucrt64/bin/aria2c.exe',
        '/clang64/bin/aria2c.exe',
        'C:/msys64/mingw64/bin/aria2c.exe',
    ]

    for path in common_paths:
        if Path(path).exists():
            return path

    return None


def quick_download(url, quality='best', filename=None, download_path=None):
    """快速下载视频（使用 aria2 多线程加速）"""
    # 使用自定义路径或默认的 downloads 目录
    if download_path:
        download_dir = Path(download_path)
    else:
        download_dir = Path('downloads')

    download_dir.mkdir(parents=True, exist_ok=True)

    # 配置选项
    ydl_opts = {
        'progress_hooks': [lambda d: print(f'\r下载进度: {d.get("_percent_str", "N/A")}', end='', flush=True) if d['status'] == 'downloading' else None],
    }

    if PROXY:
        ydl_opts['proxy'] = PROXY

    # 添加Cookie配置
    if COOKIES_BROWSER:
        ydl_opts['cookiesfrombrowser'] = (COOKIES_BROWSER,)

    # 检查并配置 aria2 多线程下载
    aria2c_path = find_aria2c()
    if aria2c_path:
        ydl_opts['external_downloader'] = 'aria2c'
        ydl_opts['external_downloader_args'] = [
            '-x', str(ARIA2_THREADS),
            '-k', '1M',
            '-s', str(ARIA2_THREADS),
            '--file-allocation=none',
            '--check-certificate=false',  # 禁用SSL证书验证（Windows兼容性）
        ]
        if not shutil.which('aria2c'):
            ydl_opts['external_downloader'] = aria2c_path

    # 文件名设置
    if filename:
        ydl_opts['outtmpl'] = str(download_dir / f'{filename}.%(ext)s')
    else:
        ydl_opts['outtmpl'] = str(download_dir / '%(title)s.%(ext)s')

    # 质量设置
    if quality == 'best':
        ydl_opts['format'] = 'bestvideo+bestaudio/best'
    elif quality == 'medium':
        ydl_opts['format'] = 'bestvideo[height<=720]+bestaudio/best[height<=720]/best'
    elif quality == 'low':
        ydl_opts['format'] = 'worstvideo+worstaudio/worst'
    elif quality == 'audio':
        ydl_opts['format'] = 'bestaudio/best'
        ydl_opts['postprocessors'] = [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }]

    print(f'开始下载: {url}')
    print(f'质量: {quality}')
    if aria2c_path:
        print(f'使用 aria2 多线程下载 ({ARIA2_THREADS} 线程)')
    else:
        print('警告: aria2 未安装，使用单线程下载')
    if filename:
        print(f'文件名: {filename}')

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    print(f'\n✓ 下载完成！文件保存在: {download_dir.absolute()}')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('使用方法:')
        print('python quick_download.py <URL> [质量] [文件名] [下载路径]')
        print('\n质量选项:')
        print('  best   - 最佳质量（默认）')
        print('  medium - 中等质量（720p）')
        print('  low    - 低质量')
        print('  audio  - 仅音频（MP3）')
        print('\n示例:')
        print('  python quick_download.py "https://youtube.com/watch?v=xxx"')
        print('  python quick_download.py "https://youtube.com/watch?v=xxx" best')
        print('  python quick_download.py "https://youtube.com/watch?v=xxx" best "我的视频"')
        print('  python quick_download.py "https://youtube.com/watch?v=xxx" best "我的视频" "/path/to/save"')
        sys.exit(1)

    url = sys.argv[1]
    quality = sys.argv[2] if len(sys.argv) > 2 else 'best'
    filename = sys.argv[3] if len(sys.argv) > 3 else None
    download_path = sys.argv[4] if len(sys.argv) > 4 else None

    quick_download(url, quality, filename, download_path)