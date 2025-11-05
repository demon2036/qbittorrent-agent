# qBittorrent Agent - 动漫自动下载工具

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.x](https://img.shields.io/badge/python-3.x-blue.svg)](https://www.python.org/downloads/)

一个专为动漫爱好者设计的自动化下载工具，支持从 Nyaa.si 和 Mikanani.me (MioBT) 搜索并下载高质量动漫资源。

## 📖 项目简介

qBittorrent Agent 是一个智能的动漫资源搜索和下载自动化工具包，旨在简化从多个动漫资源站点发现、选择和下载最新动漫剧集的流程。

### 核心特性

- 🔍 **双源搜索策略**：结合 Nyaa.si（全球最大动漫种子站）和 MioBT（优质中文字幕源）
- 🇨🇳 **中文优先**：默认优先选择中文字幕和 Bilibili 压制资源
- 🤖 **自动化抓取**：使用 Playwright 实现异步浏览器自动化
- 📊 **详细信息展示**：显示文件大小、画质、字幕组、做种数等关键信息
- ✅ **用户确认机制**：下载前展示多个候选资源供用户选择
- 🔗 **灵活下载方式**：支持 CLI 和 WebUI API 两种下载方式

## 🛠️ 系统要求

### 必需软件

- **Python 3.x**
- **qBittorrent** (支持 qbittorrent-nox 或桌面版带 WebUI)
- **Chromium 浏览器** (Playwright 依赖)

### Python 依赖库

```bash
pip install playwright qbittorrent-api
playwright install chromium
```

## 📦 安装步骤

1. **克隆仓库**

```bash
git clone git@github.com:demon2036/qbittorrent-agent.git
cd qbittorrent-agent
```

2. **安装 Python 依赖**

```bash
pip install playwright qbittorrent-api
```

3. **安装 Playwright 浏览器**

```bash
playwright install chromium
```

4. **配置 qBittorrent WebUI**

**⚠️ 重要：必须启用 WebUI 才能使用脚本下载功能**

qBittorrent WebUI 是脚本与 qBittorrent 通信的唯一方式。无论使用 GUI 版本还是 NOX 版本，都必须启用 WebUI。

**启用步骤：**

1. 打开 qBittorrent 客户端
2. 前往 `工具` → `选项` → `Web UI`
3. 勾选 `启用 Web 用户界面（远程控制）`
4. **身份验证设置**：
   - 设置用户名（例如：`admin`）
   - 设置密码（建议使用强密码）
5. **连接设置**：
   - 端口：`8080`（默认，可自定义）
   - IP 地址：`*`（允许所有接口访问）
   - 如果仅本机使用，可设置为 `127.0.0.1`
6. **安全建议**：
   - 勾选 `对本地主机上的客户端跳过身份验证`（可选，方便本机使用）
   - 不要将 WebUI 暴露到公网，避免安全风险
7. 点击 `应用` 保存设置

**验证 WebUI 是否启用：**
打开浏览器访问 `http://localhost:8080`，如果能看到登录页面则说明配置成功。

5. **配置环境变量**

复制 `.env.example` 并重命名为 `.env`：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的 qBittorrent WebUI 连接信息：

```bash
QBIT_HOST=localhost
QBIT_PORT=8080
QBIT_USERNAME=your_username
QBIT_PASSWORD=your_password
DOWNLOAD_PATH=/home/john/ftpfiles/qbit/downloads/
```

**注意：** `.env` 文件包含敏感信息，已被添加到 `.gitignore` 中，不会被提交到 Git 仓库。

## 🚀 使用方法

### 核心工具说明

| 工具 | 功能 | 用法示例 |
|------|------|----------|
| `nyaa_scraper.py` | 搜索 Nyaa.si | `python nyaa_scraper.py "One Piece"` |
| `scraper.py` | 搜索 MioBT | `python scraper.py "海贼王"` |
| `download.py` | CLI 下载工具 | `python download.py <infohash>` |
| `download_torrents.py` | WebUI API 下载 | `python download_torrents.py` |

### 完整工作流程

详细的最佳实践工作流程请参考 [AGENTS.md](AGENTS.md)，以下是简化版本：

#### 第一步：在 Nyaa 上搜索最新剧集

使用**罗马音**搜索动漫名称：

```bash
python nyaa_scraper.py "One Piece"
```

**输出示例：**
```csv
Category,Name,Details Link,Download Link,Magnet,Size,Date,Seeders,Leechers,Completed
Anime - English-translated,[SubsPlease] One Piece - 1150 (1080p) [12345678].mkv,https://nyaa.si/view/1234567,...
```

记录最新剧集编号和常见字幕组。

#### 第二步：在 MioBT 上寻找中文资源

使用**中文名称**搜索：

```bash
python scraper.py "海贼王"
```

优先选择包含 **Bilibili** 字样的资源（通常质量较好）。

#### 第三步：提取 Infohash

复制目标资源的详情链接，提取 hash：

**从 MioBT 提取：**
```bash
python scraper.py "https://mikanani.me/Home/Episode/xxxxxxxx"
```

**从 Nyaa 提取：**
```bash
python nyaa_scraper.py "https://nyaa.si/view/xxxxxxx"
```

#### 第四步：执行下载

**方法 1：使用 WebUI API（推荐）**

1. 编辑 `download_torrents.py`，添加 magnet 链接：
```python
magnets = [
    "magnet:?xt=urn:btih:<INFOHASH1>",
    "magnet:?xt=urn:btih:<INFOHASH2>",
]
```

2. 执行脚本：
```bash
python download_torrents.py
```

**方法 2：使用 CLI 工具**

```bash
python download.py <infohash>
```

下载文件将保存到 `downloads/` 目录。

## 📋 高级用法

### 指定字幕组搜索

当需要下载特定字幕组的资源时：

```bash
# 先在 Nyaa 侦察
python nyaa_scraper.py "Spy x Family"

# 在 MioBT 中文检索
python scraper.py "间谍过家家"

# 锁定字幕组
python scraper.py "间谍过家家 幻樱字幕组"
```

### 批量下载

编辑 `download_torrents.py`，添加多个 magnet 链接到 `magnets` 列表，然后执行脚本即可批量添加到 qBittorrent。

## ⚙️ 配置说明

### qBittorrent 连接配置

在 `download_torrents.py` 中：

```python
qbt_client = qbittorrentapi.Client(
    host='localhost:8080',  # qBittorrent WebUI 地址
    username='john',        # WebUI 用户名
    password='john2036'     # WebUI 密码
)
```

### 下载路径配置

在 `download.py` 中：

```python
save_path = "/home/john/ftpfiles/qbit/downloads/"
```

## 📁 项目结构

```
qbittorrent-agent/
├── README.md                 # 项目说明文档
├── AGENTS.md                 # 详细工作流程指南
├── nyaa_scraper.py          # Nyaa.si 爬虫脚本
├── scraper.py               # MioBT 爬虫脚本
├── download.py              # CLI 下载工具
├── download_torrents.py     # WebUI API 下载工具
├── downloads/               # 下载文件保存目录
└── .gitignore              # Git 忽略配置
```

## 🎯 推荐资源优先级

根据 `AGENTS.md` 中的最佳实践：

1. **优先来源**：Mikanani.me (MioBT) - 中文字幕质量更高
2. **备选来源**：Nyaa.si - 资源更快、更全
3. **推荐字幕组/压制组**：
   - Bilibili 官方源
   - 幻樱字幕组
   - 喵萌奶茶屋
   - Lilith-Raws
   - LoliHouse
4. **推荐画质**：1080p（兼顾质量和体积）

## 🔧 常见问题

### Q: 爬虫脚本运行失败？

**A:** 确保已安装 Playwright 并下载 Chromium：
```bash
playwright install chromium
```

### Q: qBittorrent WebUI 连接失败？

**A:** 检查以下项目：
1. qBittorrent WebUI 是否已启用
2. 端口是否为 8080
3. 用户名和密码是否正确
4. 防火墙是否允许连接

### Q: 搜索无结果？

**A:** 尝试以下方法：
- 使用罗马音名称搜索 Nyaa
- 使用中文名称搜索 MioBT
- 检查网络连接是否正常
- 确认目标网站是否可访问

### Q: 下载速度慢？

**A:**
- 选择做种数（Seeders）较多的资源
- 检查 qBittorrent 的连接设置
- 考虑使用 VPN 或代理

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建新分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## ⚠️ 免责声明

本工具仅供学习和研究使用。使用者需遵守当地法律法规，尊重版权所有者的权益。请勿用于商业用途或非法传播版权内容。

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 🙏 致谢

- [Nyaa.si](https://nyaa.si) - 全球最大的动漫种子索引站
- [Mikanani.me](https://mikanani.me) - 优质中文动漫资源站
- [qBittorrent](https://www.qbittorrent.org/) - 开源 BitTorrent 客户端
- [Playwright](https://playwright.dev/) - 现代化浏览器自动化工具

## 📞 联系方式

如有问题或建议，请通过以下方式联系：

- GitHub Issues: [提交 Issue](https://github.com/demon2036/qbittorrent-agent/issues)
- 仓库主页: [qbittorrent-agent](https://github.com/demon2036/qbittorrent-agent)

---

⭐ 如果这个项目对你有帮助，请给个 Star！
