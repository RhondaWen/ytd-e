# YouTube 视频下载器（优化版）

一个简单易用的 YouTube 视频下载工具，**集成 aria2 多线程下载器，下载速度提升 2-5 倍**。

## 功能特性

- **多线程高速下载** - 使用 aria2 加速，16线程并行下载大文件
- 支持多种视频质量选择
  - 最佳质量（推荐）
  - 中等质量（720p）
  - 低质量（节省空间）
  - 仅音频（MP3格式）
- 支持自定义文件名
- 支持代理配置
- 支持Cookie认证（绕过机器人验证）
- 实时显示下载进度
- 提供两种使用模式
  - 交互式模式：适合新手，逐步引导
  - 快速模式：适合高级用户，一行命令完成下载

## 环境要求

- Python 3.6+
- FFmpeg（用于音频转换）

## 安装

1. 克隆或下载本项目

```bash
git clone <repository-url>
cd ytd-e
```

2. 安装依赖

```bash
pip install -r requirements.txt
```

或手动安装：

```bash
pip install yt-dlp
```

3. 安装 FFmpeg

**Windows:**
```bash
# 使用 Chocolatey
choco install ffmpeg

# 或从官网下载: https://ffmpeg.org/download.html
```

**macOS:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt install ffmpeg  # Ubuntu/Debian
sudo yum install ffmpeg  # CentOS/RHEL
```

4. 安装 aria2（**强烈推荐，用于高速下载**）

**Windows (MSYS2/MINGW64):**
```bash
pacman -S mingw-w64-x86_64-aria2
```

**Windows (Chocolatey):**
```bash
choco install aria2
```

**macOS:**
```bash
brew install aria2
```

**Linux:**
```bash
sudo apt install aria2  # Ubuntu/Debian
sudo yum install aria2  # CentOS/RHEL
```

**⚠️ 重要：添加 aria2 到 PATH（MSYS2 用户）**

如果你使用 MSYS2/MINGW64 环境，需要将 aria2 添加到 PATH：

```bash
# 在 ~/.zshrc 或 ~/.bashrc 中添加：
export PATH="/mingw64/bin:$PATH"

# 然后执行：
source ~/.zshrc  # 或 source ~/.bashrc
```

## 使用方法

### 方式一：交互式模式（推荐新手）

直接运行主程序：

```bash
python youtube_downloader.py
```

或使用启动脚本（Linux/macOS）：

```bash
bash youtube_dl.sh
# 然后选择 1
```

按照提示操作：
1. 输入 YouTube 视频链接
2. 选择视频质量
3. 选择是否自定义文件名
4. 等待下载完成

### 方式二：快速命令行模式（适合高级用户）

使用快速下载脚本：

```bash
# 基本用法
python quick_download.py <URL>

# 指定质量
python quick_download.py <URL> best      # 最佳质量
python quick_download.py <URL> medium     # 中等质量
python quick_download.py <URL> low        # 低质量
python quick_download.py <URL> audio      # 仅音频

# 自定义文件名
python quick_download.py <URL> best "我的视频"

# 指定下载路径
python quick_download.py <URL> best "我的视频" "/path/to/save"
```

**示例：**
```bash
# 下载最佳质量
python quick_download.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# 下载为 MP3 音频
python quick_download.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" audio

# 自定义文件名
python quick_download.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" best "教程视频"
```

### 方式三：使用启动脚本（Linux/macOS）

```bash
bash youtube_dl.sh
```

脚本会显示菜单，可选择：
1. 交互式模式
2. 快速模式
3. 查看使用说明
4. 查看下载文件夹

## 代理配置

如果需要使用代理访问 YouTube，可以通过环境变量配置：

**Windows (PowerShell):**
```powershell
$env:YTD_PROXY = "http://127.0.0.1:7897"
python youtube_downloader.py
```

**Windows (Command Prompt):**
```cmd
set YTD_PROXY=http://127.0.0.1:7897
python youtube_downloader.py
```

**Linux/macOS:**
```bash
export YTD_PROXY="http://127.0.0.1:7897"
python youtube_downloader.py
```

或者设置为空/不设置环境变量以禁用代理：
```bash
export YTD_PROXY=""  # Linux/macOS
set YTD_PROXY=       # Windows
```

**永久设置（推荐）：**

在 shell 配置文件中添加（Linux/macOS）：
```bash
echo 'export YTD_PROXY="http://127.0.0.1:7897"' >> ~/.bashrc
# 或 ~/.zshrc
```

Windows 系统环境变量设置：
1. 搜索"环境变量"
2. 添加用户变量 `YTD_PROXY`，值为你的代理地址

## Cookie 配置

如果遇到 "Sign in to confirm you're not a bot" 错误，需要配置Cookie来绕过机器人验证。

**Windows (PowerShell):**
```powershell
$env:YTD_COOKIES_BROWSER = "chrome"
python youtube_downloader.py
```

**Windows (Command Prompt):**
```cmd
set YTD_COOKIES_BROWSER=chrome
python youtube_downloader.py
```

**Linux/macOS:**
```bash
export YTD_COOKIES_BROWSER="chrome"
python youtube_downloader.py
```

**支持的浏览器：**
- chrome
- firefox
- edge
- safari
- opera
- brave
- chromium

**注意事项：**
- 需要在对应浏览器中已登录YouTube
- Cookie会自动从浏览器中读取
- 推荐使用Chrome或Firefox

更多配置示例请参考 `CONFIG.example` 文件。

## aria2 配置（可选）

aria2 默认使用 16 线程下载，可以通过环境变量调整：

**调整线程数（根据网络情况）：**
```bash
# 32 线程（适合网络较好的情况）
export YTD_ARIA2_THREADS=32

# 8 线程（适合网络不稳定的情况）
export YTD_ARIA2_THREADS=8
```

**永久设置：**
在 shell 配置文件中添加：
```bash
export YTD_ARIA2_THREADS=32
```

## 下载位置

默认情况下，视频会下载到 `downloads` 文件夹中。如果该文件夹不存在，程序会自动创建。

使用快速模式时，可以通过命令行参数指定自定义下载路径。

## 支持的网站

除了 YouTube，本工具还支持众多视频网站（由 yt-dlp 提供）：

- YouTube
- Bilibili
- Twitter/X
- Vimeo
- Facebook
- Instagram
- TikTok
- 以及更多...

完整支持列表请查看：https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md

## 常见问题

### 1. SSL证书验证错误？

如果遇到 `[SSL: CERTIFICATE_VERIFY_FAILED]` 错误，这是因为 Windows 系统缺少 Python SSL 证书配置。

**✅ 已修复！本工具已集成 SSL 证书绕过方案，无需手动处理。**

如果仍然遇到问题，可以尝试：
- 更新 Python 到最新版本
- 安装 certifi 包：`pip install certifi`
- 检查系统代理设置

### 2. 下载速度慢？

**✅ 已优化！本工具集成 aria2 多线程下载器，速度提升 2-5 倍。**

性能对比（1GB 视频下载）：
- 单线程下载：约 35 分钟（假设 500KB/s）
- aria2 16线程：约 5-8 分钟（通常 2-4MB/s）

如果下载速度仍然慢：
- 检查 aria2 是否正确安装并添加到 PATH
- 尝试调整线程数：设置环境变量 `YTD_ARIA2_THREADS=32`
- 检查网络连接和代理配置
- 选择较低的视频质量

### 3. 提示找不到 FFmpeg？

安装 FFmpeg 并确保其已添加到系统 PATH 环境变量中。

### 4. 下载失败？

- 检查视频链接是否正确
- 确认视频是否可以公开访问
- 尝试更新 yt-dlp：`pip install -U yt-dlp`

### 5. 音频下载失败？

确保已安装 FFmpeg，音频下载需要 FFmpeg 进行格式转换。

### 6. 遇到 "Sign in to confirm you're not a bot" 错误？

这是YouTube的机器人验证机制，需要配置Cookie：
1. 在浏览器（如Chrome）中登录YouTube
2. 设置环境变量 `YTD_COOKIES_BROWSER` 为你的浏览器名称
3. 重新运行下载命令

详见上方"Cookie 配置"章节。

## 更新 yt-dlp

YouTube 经常更新其接口，建议定期更新 yt-dlp：

```bash
pip install -U yt-dlp
```

## 注意事项

- 请遵守 YouTube 的服务条款
- 仅下载你有权下载的内容
- 不要用于商业用途或大规模下载
- 尊重内容创作者的版权

## 许可证

本项目采用 MIT 许可证开源。详见 [LICENSE](LICENSE) 文件。

这意味着你可以自由地使用、复制、修改、合并、出版发行、散布、再授权及贩售本软件的副本，但需保留版权声明。

## 致谢

本工具基于 [yt-dlp](https://github.com/yt-dlp/yt-dlp) 开发，感谢 yt-dlp 团队的杰出工作。