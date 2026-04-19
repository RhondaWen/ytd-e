#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YouTube视频下载器
简单易用的命令行工具，支持多种视频质量选择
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


def get_video_info(url):
    """获取视频信息"""
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
    }
    if PROXY:
        ydl_opts['proxy'] = PROXY
    if COOKIES_BROWSER:
        ydl_opts['cookiesfrombrowser'] = (COOKIES_BROWSER,)
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        return info


def download_video(url, quality='best', custom_name=None):
    """下载视频（使用 aria2 多线程加速）"""
    # 创建下载目录
    download_dir = Path('downloads')
    download_dir.mkdir(exist_ok=True)

    # 配置下载选项
    ydl_opts = {}

    if custom_name:
        # 使用自定义文件名
        ydl_opts = {
            'outtmpl': str(download_dir / f'{custom_name}.%(ext)s'),
            'progress_hooks': [progress_hook],
        }
    else:
        # 使用视频原标题
        ydl_opts = {
            'outtmpl': str(download_dir / '%(title)s.%(ext)s'),
            'progress_hooks': [progress_hook],
        }

    # 添加代理配置
    if PROXY:
        ydl_opts['proxy'] = PROXY

    # 添加Cookie配置
    if COOKIES_BROWSER:
        ydl_opts['cookiesfrombrowser'] = (COOKIES_BROWSER,)

    # 检查并配置 aria2 多线程下载
    aria2c_path = find_aria2c()
    if aria2c_path:
        print(f'✓ 使用 aria2 多线程下载 ({ARIA2_THREADS} 线程)')
        ydl_opts['external_downloader'] = 'aria2c'
        ydl_opts['external_downloader_args'] = [
            '-x', str(ARIA2_THREADS),  # 每个服务器最大连接数
            '-k', '1M',  # 最小分片大小 1MB
            '-s', str(ARIA2_THREADS),  # 单文件最大连接数
            '--file-allocation=none',  # 不预分配文件空间，节省时间
            '--check-certificate=false',  # 禁用SSL证书验证（Windows兼容性）
        ]
        # 如果 aria2c 不在 PATH，需要指定完整路径
        if not shutil.which('aria2c'):
            ydl_opts['external_downloader'] = aria2c_path
    else:
        print('⚠️  aria2c 未找到，使用单线程下载（速度较慢）')
        print('提示：安装 aria2 后可大幅提升下载速度')

    # 根据质量设置格式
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

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])


def progress_hook(d):
    """显示下载进度"""
    if d['status'] == 'downloading':
        percent = d.get('_percent_str', 'N/A')
        speed = d.get('_speed_str', 'N/A')
        print(f'\r下载进度: {percent} | 速度: {speed}', end='', flush=True)
    elif d['status'] == 'finished':
        print('\n下载完成！正在处理...')


def main():
    print('=' * 60)
    print('          YouTube 视频下载器 (优化版)')
    print('=' * 60)
    if PROXY:
        print(f'代理配置: {PROXY}')
    else:
        print('未配置代理 (直接连接)')

    aria2c_path = find_aria2c()
    if aria2c_path:
        print(f'aria2 状态: 已启用 ({ARIA2_THREADS} 线程)')
    else:
        print('aria2 状态: 未安装 (单线程下载)')
        print('提示: 安装 aria2 可提升 2-5 倍下载速度')

    while True:
        print('\n请输入YouTube视频链接 (输入 q 退出):')
        url = input('> ').strip()

        if url.lower() == 'q':
            print('感谢使用，再见！')
            break

        if not url:
            print('链接不能为空！')
            continue

        # 验证链接
        if 'youtube.com' not in url and 'youtu.be' not in url:
            print('⚠️  警告: 这可能不是有效的YouTube链接')
            print('继续尝试下载...')

        try:
            # 获取视频信息
            print('\n正在获取视频信息...')
            info = get_video_info(url)
            print(f'\n视频标题: {info.get("title", "未知")}')
            print(f'时长: {info.get("duration_string", "未知")}')
            print(f'上传者: {info.get("uploader", "未知")}')

            # 选择质量
            print('\n请选择下载质量:')
            print('1. 最佳质量 (推荐)')
            print('2. 中等质量 (720p)')
            print('3. 低质量 (节省空间)')
            print('4. 仅音频 (MP3)')
            print('5. 返回')

            choice = input('\n请选择 (1-5): ').strip()

            quality_map = {
                '1': 'best',
                '2': 'medium',
                '3': 'low',
                '4': 'audio',
            }

            if choice == '5':
                continue

            if choice not in quality_map:
                print('无效选择，使用最佳质量')
                choice = '1'

            quality = quality_map.get(choice, 'best')

            # 自定义文件名
            print('\n是否要自定义文件名？')
            print('当前视频标题:', info.get("title", "未知"))
            print('y. 使用自定义文件名')
            print('n. 使用视频原标题（默认）')

            name_choice = input('\n请选择 (y/n): ').strip().lower()

            custom_name = None
            if name_choice == 'y':
                print('\n请输入自定义文件名（不需要扩展名）：')
                custom_name = input('> ').strip()
                if not custom_name:
                    print('文件名不能为空，使用原标题')
                    custom_name = None

            # 开始下载
            print(f'\n开始下载 ({quality} 质量)...')
            if custom_name:
                print(f'保存为: {custom_name}')
            download_video(url, quality, custom_name)

            download_dir = Path('downloads')
            print(f'\n✓ 视频已保存到: {download_dir.absolute()}')

        except KeyboardInterrupt:
            print('\n\n下载已取消')
            break
        except Exception as e:
            print(f'\n✗ 错误: {str(e)}')
            print('请检查链接是否正确，或尝试其他链接')


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\n\n程序已退出')
        sys.exit(0)