#!/bin/bash
# YouTube下载器启动脚本
# 支持交互式模式和快速模式

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 打印标题
echo -e "${BLUE}============================================================${NC}"
echo -e "${GREEN}          YouTube 视频下载器${NC}"
echo -e "${BLUE}============================================================${NC}"
echo ""

# 检查Python和yt-dlp
if ! command -v python &> /dev/null; then
    echo -e "${RED}错误: Python未安装${NC}"
    exit 1
fi

if ! python -c "import yt_dlp" 2>/dev/null; then
    echo -e "${RED}错误: yt-dlp未安装${NC}"
    echo -e "${YELLOW}请运行: python -m pip install yt-dlp${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Python已就绪${NC}"
echo -e "${GREEN}✓ yt-dlp已就绪${NC}"
echo ""

# 显示菜单
echo -e "${YELLOW}请选择模式:${NC}"
echo "  1) 交互式模式（逐步引导，适合新手）"
echo "  2) 快速模式（一行命令，适合高级用户）"
echo "  3) 查看使用说明"
echo "  4) 查看下载文件夹"
echo "  q) 退出"
echo ""

read -p "请选择 (1-4/q): " mode

case "$mode" in
    1)
        echo -e "${GREEN}启动交互式模式...${NC}"
        echo ""
        python youtube_downloader.py
        ;;
    2)
        echo -e "${GREEN}快速模式使用方法:${NC}"
        echo ""
        echo -e "${YELLOW}格式:${NC} python quick_download.py <URL> [质量] [文件名]"
        echo ""
        echo -e "${BLUE}质量选项:${NC}"
        echo "  best   - 最佳质量（默认）"
        echo "  medium - 中等质量（720p）"
        echo "  low    - 低质量"
        echo "  audio  - 仅音频（MP3）"
        echo ""
        echo -e "${YELLOW}示例:${NC}"
        echo "  python quick_download.py \"https://youtube.com/watch?v=xxx\""
        echo "  python quick_download.py \"https://youtube.com/watch?v=xxx\" best"
        echo "  python quick_download.py \"https://youtube.com/watch?v=xxx\" best \"我的视频\""
        echo ""
        read -p "请输入YouTube URL: " url

        if [ -z "$url" ]; then
            echo -e "${RED}URL不能为空${NC}"
            exit 1
        fi

        read -p "请选择质量 (best/medium/low/audio, 默认best): " quality
        quality=${quality:-best}

        read -p "请输入文件名 (可选，不需要扩展名): " filename

        echo ""
        echo -e "${GREEN}开始下载...${NC}"

        if [ -z "$filename" ]; then
            python quick_download.py "$url" "$quality"
        else
            python quick_download.py "$url" "$quality" "$filename"
        fi
        ;;
    3)
        echo -e "${GREEN}使用说明:${NC}"
        echo ""
        cat USAGE_GUIDE.md
        ;;
    4)
        echo -e "${GREEN}下载文件夹内容:${NC}"
        echo ""

        if [ -d "downloads" ]; then
            ls -lh downloads/
            echo ""
            echo -e "${YELLOW}文件总数: $(ls downloads/ | wc -l)${NC}"
            echo -e "${YELLOW}总大小: $(du -sh downloads/ | cut -f1)${NC}"
        else
            echo -e "${RED}downloads文件夹不存在${NC}"
        fi
        ;;
    q|Q)
        echo -e "${GREEN}感谢使用，再见！${NC}"
        exit 0
        ;;
    *)
        echo -e "${RED}无效选择${NC}"
        exit 1
        ;;
esac