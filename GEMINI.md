# 动漫下载最佳实践策略

本策略旨在提供一个高效的工作流，以利用 `nyaa_scraper.py` 和 `scraper.py` (MioBT) 寻找并下载最新的动漫剧集。

默认假设用户偏好中文字幕或汉化熟肉资源，如未另行说明，请在整个流程中优先选择中文资源。

## 重要说明：下载脚本

**⚠️ 唯一使用的下载脚本：`download_torrents.py`**

- 所有下载操作必须使用 `download_torrents.py` 脚本
- 该脚本通过 qBittorrent WebUI API 工作，兼容 GUI 版本和 NOX 版本
- 不要使用已废弃的 `download.py` 脚本（该脚本已被删除）
- 连接配置：`localhost:8080`，用户名：`john`，密码：`john2036`

## 核心流程

最佳流程分为"发现"和"精确下载"两个阶段，优先考虑资源最丰富的 Nyaa 和字幕质量更高的 MioBT。

### 第零步：检查已下载记录（避免重复下载）

**在开始搜索和下载之前，必须先检查 `DOWNLOADED_ANIME.md` 文件，确认是否已经下载过相关剧集。**

1. **查阅已下载记录**：打开 `/home/john/ftpfiles/qbit/DOWNLOADED_ANIME.md` 文件，查找目标动漫的已下载集数。

2. **智能过滤**：
   - 如果用户要下载的动漫已在记录中，对比最新剧集编号和已下载集数
   - **自动排除已下载的集数**，只向用户展示未下载的新剧集
   - 例如：海贼王已下载到第 1147 集，如果搜索到第 1148、1149、1150 集，则只展示这三集给用户选择，不再询问是否下载 1147 及之前的集数

3. **更新记录**：
   - 每次成功下载新剧集后，**必须更新** `DOWNLOADED_ANIME.md` 文件
   - 添加新下载的集数和字幕组信息
   - 更新"最后更新"时间戳

**检查逻辑示例：**
```
用户请求: "下载海贼王最新几集"
1. 检查 DOWNLOADED_ANIME.md -> 已有第 1147 集
2. 搜索 Nyaa/MioBT -> 发现第 1148, 1149, 1150 集
3. 自动过滤 -> 只展示 1148, 1149, 1150 给用户
4. 用户确认下载 -> 下载完成后更新记录文件
```

### 第一步：在 Nyaa 上发现最新剧集

由于 Nyaa.si 是全球最大的动漫种子索引站，资源最快、最全，我们首先用它来确定最新的剧集信息。

1.  **使用罗马音进行搜索**：为了获得最广泛的结果，请使用动漫的罗马音名称进行搜索。

    **命令格式:**
    ```bash
    python scripts/nyaa_scraper.py "动漫罗马音名称"
    ```

    **示例：查找《海贼王》(One Piece) 最新一集**
    ```bash
    python scripts/nyaa_scraper.py "One Piece"
    ```

2.  **分析结果**：查看返回的列表，确认当前最新的剧集编号、标题以及发布组。这一步主要是为了“侦察”，而不是直接下载。

### 第二步：在 MioBT 上寻找高质量中文资源

在确认最新剧集后，我们尝试在 Mikanani.me (MioBT) 上寻找高质量的中文熟肉资源，特别是 Bilibili 压制的版本，符合默认的中文优先偏好。

#### 方法一：快速定位指定字幕组（推荐）

**⭐ 最高效的方法：使用"动漫名 + 字幕组名"组合搜索**

这是最快速、最精准的定位方法，可以直接找到特定字幕组的所有集数。

**命令格式:**
```bash
python scripts/scraper.py "动漫中文名 字幕组名"
```

**示例：**
```bash
# 查找桜都字幕组的《弹珠汽水瓶里的千岁同学》
python scripts/scraper.py "弹珠汽水瓶里的千岁同学 桜都"

# 查找喵萌奶茶屋的《间谍过家家》
python scripts/scraper.py "间谍过家家 喵萌"

# 查找澄空学园的资源
python scripts/scraper.py "弹珠汽水瓶里的千岁同学 澄空"
```

**优点：**
- ✅ 精准定位：只显示该字幕组的资源，不会混杂其他字幕组
- ✅ 一目了然：可以立即看到该字幕组已更新到哪一集
- ✅ 节省时间：不需要在大量结果中手动筛选
- ✅ 避免遗漏：可以确认字幕组是否有完整的集数

**常用字幕组关键词：**
- 桜都、喵萌、澄空、LoliHouse、动漫国、Prejudice-Studio
- 幻樱、悠哈璃羽、爱恋、绿茶、沸班亚马
- ANi、Sakurato、Lilith-Raws

#### 方法二：广泛搜索后筛选

如果不确定哪个字幕组在做这部动漫，可以先用动漫名进行广泛搜索：

**命令格式:**
```bash
python scripts/scraper.py "动漫中文名"
```
**注意：** MioBT 不是搜索引擎，请使用准确的中文动漫名称，不要添加"动画"等无关词语。

**示例：查找《海贼王》**
```bash
python scripts/scraper.py "海贼王"
```

**筛选结果**：
*   **优先选择**：在返回的结果中，优先寻找标题中包含 **"Bilibili"** 或相关字样的资源，这类资源通常质量较好。
*   **观察字幕组**：确认哪些字幕组在更新这部动漫
*   **再次精确搜索**：选定字幕组后，使用"方法一"进行精确搜索，确认完整集数

### 第三步：收集候选资源并提取 Infohash

在前两步搜索过程中，应该收集**多个**符合条件的资源（建议 3-5 个），以便用户对比选择。对每个候选资源，提取其详细信息：

**示例 (假设从 MioBT 找到了目标):**
```bash
# 1. 复制详情链接，例如: https://mikanani.me/Home/Episode/xxxxxxxx
# 2. 运行命令提取 hash
python scripts/scraper.py "https://mikanani.me/Home/Episode/xxxxxxxx"
```

**示例 (从 Nyaa 提取):**
```bash
python scripts/nyaa_scraper.py "https://nyaa.si/view/xxxxxxx"
```

脚本将输出每个资源的 `infohash` 和相关信息。

### 第四步：向用户展示选项并确认

**在执行任何下载操作之前，必须向用户展示所有候选资源的详细信息，并等待用户确认。**

应向用户清晰展示以下信息，并以字幕组为单位进行组织：

**展示格式示例：**

```
找到以下资源，请选择要下载的字幕组：

[1] 幻樱字幕组
    - 【幻樱字幕组】海贼王 One Piece 1150 [GB_MP4][1920x1080]
        文件大小: 456.7 MB
        质量: 1080p
        发布时间: 2024-01-15
        做种数: 234

[2] 喵萌奶茶屋
    - 【喵萌奶茶屋】海贼王 / One Piece - 1150 [1080p][简繁日内封]
        文件大小: 512.3 MB
        质量: 1080p
        发布时间: 2024-01-15
        做种数: 189

[3] Lilith-Raws (Bilibili 源)
    - 【Lilith-Raws】海贼王 One Piece - 1150 [Baha][WEB-DL][1080p][AVC AAC][CHT][MP4]
        文件大小: 389.1 MB
        质量: 1080p WEB-DL
        发布时间: 2024-01-15
        做种数: 156

请输入要下载的字幕组序号 (1-3)，或输入 'q' 取消：
```

**等待用户输入并确认选择后，再进入下一步。**

### 第五步：调用 Python 脚本执行下载

用户确认选择后，使用 `download_torrents.py` 脚本将所选资源添加到 qBittorrent 进行下载。

**执行流程：**

1. **检查 qBittorrent 服务状态**（重要！）：
   在执行下载之前，必须先检查 qBittorrent WebUI 是否正在运行。

   ```bash
   ps aux | grep qbittorrent | grep -v grep
   ```

   **注意**：此命令会检查所有 qBittorrent 进程，包括 GUI 版本 (`qbittorrent`) 和命令行版本 (`qbittorrent-nox`)。

   - **如果 qBittorrent 未运行**：
     - 告知用户 qBittorrent 未启动
     - 询问用户是否需要启动 qBittorrent
     - 如果用户同意，执行以下命令启动（使用命令行版本）：
       ```bash
       nohup qbittorrent-nox --webui-port=8080 > /tmp/qbittorrent.log 2>&1 &
       ```
     - 如果用户已经在运行 GUI 版本，或者希望手动启动，则告知用户可以手动启动
     - 等待 3-5 秒让服务完全启动

   - **如果 qBittorrent 已运行**：直接进入下一步

2. **修改脚本中的 magnet 链接**：根据用户选择的资源，将对应的 `infohash` 构造成 magnet 链接，并更新 `download_torrents.py` 中的 `magnets` 列表。

   **Magnet 链接格式：**
   ```
   magnet:?xt=urn:btih:<INFOHASH>
   ```

3. **执行下载脚本**：
   ```bash
   python3 scripts/download_torrents.py "magnet:?xt=urn:btih:<INFOHASH>"
   ```

4. **确认下载状态**：脚本执行后会输出添加结果，确认种子已成功添加到 qBittorrent 队列。

**注意事项：**
- **必须使用 `download_torrents.py` 脚本**，不要使用已废弃的 `download.py`
- 确保已安装 `qbittorrent-api` 库：
  ```bash
  pip install qbittorrent-api
  ```
- `download_torrents.py` 通过 qBittorrent WebUI API 工作，兼容 GUI 和 NOX 版本
- 脚本从 `.env` 文件读取连接配置，请确保已正确配置 `.env` 文件
- 默认连接信息（如未配置 `.env`）：
  - 主机: `localhost:8080`
  - 用户名: `john`
  - 密码: `john2036`

### 第六步：备选方案

如果通过中文名在 MioBT 上没有找到想要的剧集（例如，某些冷门动漫或剧集更新延迟），则应告知用户此情况，并建议返回第一步，直接在 Nyaa 的搜索结果中选择一个合适的资源（如知名字幕组发布的版本），并提取其 `infohash` 进行下载。

**示例 (从 Nyaa 提取):**
```bash
python scripts/nyaa_scraper.py "https://nyaa.si/view/xxxxxxx"
```

通过这个流程，可以最大化地保证你能既快又好地获取到想要的动漫资源。

## 流程总结

完整的下载流程如下：

```
0. 【新增】检查 DOWNLOADED_ANIME.md
   ↓ 确认已下载的集数
   ↓ 自动过滤已下载剧集，只处理新剧集
1. Nyaa 搜索（罗马音） -> 确认最新剧集编号
2. MioBT 搜索
   ↓ 方法一（推荐）："动漫名 字幕组名" -> 快速定位特定字幕组的所有集数
   ↓ 方法二："动漫名" -> 广泛搜索后筛选字幕组
3. 收集候选资源 -> 提取每个资源的 infohash 和详细信息
4. 【重要】向用户展示所有选项（按字幕组分类）
   ↓ 包含：标题、字幕组、大小、质量、做种数等
   ↓ 仅展示未下载的新剧集
   ↓ 等待用户确认选择
5. 【新增】检查 qBittorrent 服务状态
   ↓ 如果未运行，告知用户并询问是否启动
   ↓ 用户同意后启动 qBittorrent WebUI
6. 修改 download_torrents.py
   ↓ 添加用户选择的 magnet 链接
   ↓ 执行 Python 脚本下载
7. 确认下载成功
   ↓ 更新 DOWNLOADED_ANIME.md 记录文件
```

## 重要提醒

⚠️ **下载前必须确认**：无论何时，在调用 `download_torrents.py` 执行实际下载之前，都必须：
1. **检查 `DOWNLOADED_ANIME.md`**：确认是否已下载过目标剧集，自动过滤已下载的集数
2. 向用户展示多个候选资源（仅展示未下载的新剧集）
3. 详细列出每个资源的信息（字幕组、文件大小、质量等）
4. 等待用户明确选择要下载的资源
5. **检查 qBittorrent 服务状态**：确认 qBittorrent WebUI 是否运行，未运行时需告知用户并获得启动许可
6. 获得用户确认后才能执行下载
7. **下载成功后更新 `DOWNLOADED_ANIME.md`**：记录新下载的集数和字幕组

这样可以确保下载的资源符合用户的实际需求，避免浪费带宽和存储空间，同时防止重复下载已有的剧集。