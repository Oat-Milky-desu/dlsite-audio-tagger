# DLsite音频标签管理器

[![Docker Image](https://img.shields.io/badge/ghcr.io-dlsite--audio--tagger-blue?logo=docker)](https://github.com/Oat-Milky-desu/dlsite-audio-tagger/pkgs/container/dlsite-audio-tagger)
[![GitHub release](https://img.shields.io/github/v/release/Oat-Milky-desu/dlsite-audio-tagger)](https://github.com/Oat-Milky-desu/dlsite-audio-tagger/releases)
[![License](https://img.shields.io/github/license/Oat-Milky-desu/dlsite-audio-tagger)](LICENSE)

自动为DLsite音声作品添加元数据标签的Docker应用。

## 🚀 快速开始

```bash
# 拉取镜像
docker pull ghcr.io/Oat-Milky-desu/dlsite-audio-tagger:latest

# 复制配置模板
cp config/config.yaml.example config/config.yaml

# 编辑配置（添加你的 OpenAI API 密钥）
nano config/config.yaml

# 启动服务
docker-compose up -d
```

访问 http://localhost:8080

## 功能特性

- 自动识别RJ号命名的音频文件
- 从DLsite爬取作品信息（标题、声优、社团等）
- AI翻译日文标题
- 自动写入音频元数据：
  - 标题（翻译后）
  - 歌手/艺术家（声优）
  - 专辑（日文原标题）
- 实时监控文件夹自动处理新文件
- Web界面浏览和手动编辑
- 支持MP3、FLAC、M4A、WAV等格式

## 目录结构

```
.
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── config/
│   └── config.yaml          # 配置文件
├── app/
│   ├── main.py              # FastAPI主程序
│   ├── api/
│   │   ├── routes.py        # API路由
│   │   └── models.py        # 数据模型
│   ├── core/
│   │   ├── config.py        # 配置管理
│   │   ├── dlsite_scraper.py # DLsite爬虫
│   │   ├── translator.py    # AI翻译
│   │   ├── audio_tagger.py  # 音频标签编辑
│   │   ├── file_watcher.py  # 文件监控
│   │   └── database.py      # 数据库
│   └── static/
│       └── index.html       # Web前端
└── data/
    └── audio/               # 音频文件目录（挂载）
```

## 快速开始

### 1. 配置

编辑 `config/config.yaml`：

```yaml
# AI翻译配置
translation:
  enabled: true
  api_url: "https://api.openai.com/v1/chat/completions"
  api_key: "your-api-key"
  model: "gpt-3.5-turbo"
  prompt: "将以下日文标题翻译成中文，保持简洁："

# 文件监控配置
watcher:
  enabled: true
  interval: 5  # 扫描间隔（秒）

# 音频目录
audio_dir: "/app/data/audio"

# 支持的音频格式
supported_formats:
  - ".mp3"
  - ".flac"
  - ".m4a"
  - ".wav"
  - ".ogg"
```

### 2. 运行

#### 方法一：使用预构建镜像（推荐）

创建 `docker-compose.yml`：

```yaml
version: '3.8'

services:
  dlsite-tagger:
    image: ghcr.io/Oat-Milky-desu/dlsite-audio-tagger:latest
    container_name: dlsite-audio-tagger
    ports:
      - "8080:8000"
    volumes:
      - ./data/audio:/app/data/audio
      - ./config:/app/config
    environment:
      - CONFIG_PATH=/app/config/config.yaml
      - PYTHONUNBUFFERED=1
    restart: unless-stopped
```

启动服务：
```bash
docker-compose up -d
```

#### 方法二：本地构建

```bash
docker-compose -f docker-compose.yml up -d --build
```

### 3. 访问

打开浏览器访问：`http://localhost:8080`

## API文档

启动后访问：`http://localhost:8080/docs`

## 环境变量

- `CONFIG_PATH`: 配置文件路径（默认：/app/config/config.yaml）

## 数据持久化

- `./data/audio`: 音频文件存放目录
- `./config/config.yaml`: 配置文件

## 元数据映射规则

| 音频标签 | 数据来源 |
|---------|---------|
| Title | AI翻译后的中文标题 |
| Artist | DLsite声优信息 |
| Album | 日文原标题 |
| Comment | RJ号 |

## License

MIT