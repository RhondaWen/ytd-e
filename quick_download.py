#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YouTube视频下载器 - 快速命令行版本
支持直接指定质量和文件名，支持自定义下载路径
"""

import sys
import yt_dlp
from pathlib import Path
import os

# 代理配置 - 从环境变量读取，未设置则不使用代理
PROXY = os.environ.get('YTD_PROXY', '')  # 例如: http://127.0.0.1:7897

# Cookie配置 - 从浏览器导出cookies，用于绕过机器人验证
# 格式: 浏览器名称，如 'chrome', 'firefox', 'edge', 'safari' 等
# 设置环境变量 YTD_COOKIES_BROWSER=chrome 即可
COOKIES_BROWSER = os.environ.get('YTD_COOKIES_BROWSER', '')  # 例如: chrome


def quick_download(url, quality='best', filename=None, download_path=None):
    """快速下载视频"""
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