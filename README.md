# trending-words-scraper

面向广告口播、素材标题和内容运营团队的中文流行表达调研 Skill。帮你从近期真实内容里找到**已经被带出原视频、换了场景仍有人用的话**，同时把**观众自发借用**与**批量共用的商业推广口播**分清楚。

> **极简依赖说明**：本仓库纯本地运行，**不包含任何内部网关、代理服务或付费 API 配置**，也不需要 `pip install` 第三方 Python 包。实时采集只需安装 **OpenCLI** 一个外部工具；如果你需要额外对本地视频做抽帧和提取音轨，再按需选装 **FFmpeg** 即可。

---

## 一、功能介绍：它能帮你解决什么问题

明天要写一批信息流广告标题和视频口播，但你这周没怎么刷抖音。直接看热榜往往只能看到一堆剧名、明星事件或爆款动作挑战，很难判断：

- **大家到底记住了哪几个字？** 是原声里的某句反问、画面字幕里的改词，还是评论区接出来的下句？
- **换了场景怎么说？** 离开原视频以后，别人把这句话拿去聊职场、日常还是消费体验时，保留了哪几个字、换掉了哪几个字？
- **是真的流行，还是共用广告脚本？** 十几个账号反复念同一句话，评论区整齐刷同一条留言，是大众自然玩梗，还是统一推广话术或主播口令？

`trending-words-scraper` 是一套面向 AI Agent 的调研指引与轻量本地脚本：它指导 Agent 按问题分流、顺着线索追查、核对原声与字幕、比对跨场景真实用法，并把结论严格限制在证据能支持的范围内。

### 产出效果示意（脱敏演示）

> 以下为**输出结构演示**（仅展示字段组织、证据区分与边界口径，不代表某期真实调研数据；实际运行时每条用例均附真实原帖链接、作者、发布日期与视频时间码）。

**正文条目示例｜跨场景表达**
- **核心词**：`班味儿`（按原文照录「班味 / 班味儿」）
- **它在替人说什么**：把下班后仍甩不掉的疲惫与紧绷具象成一种沾在身上的「气味」——一旦说成气味，就能写成「洗不掉」「甩掉」「跳掉」这类眼前可感知的动作。
- **跨场景用例（结构示意）**：职场/日常自嘲（「班味太重洗不掉」「没有班味」的穿搭，来源：发布正文）→ 线下体验借用（舞蹈课「把今天的班味跳掉」、游乐园口播「在过山车上甩掉一身班味」，来源：原声回听＋画面字幕，附时间码与链接）。
- **证据边界**：可确认多场景复用及动词搭配变化；单批定向检索无法推算全站认知率，不代表广告投放效果。

**单列栏目示例｜推广口播**
- **复用结构（结构示意）**：多条开头主题各不相同的视频，讲到清单第二项时切入同一句转折话术，随后分别引导至比价工具或商城红包。
- **核验要点**：标题与标签常只写生活攻略外壳，真实话术藏在中段原声；计数时分别列出作品数、账号数与同音轨重复情况，并明确标注 **「投放未核实」**。

---

## 二、零基础安装教程（从 0 到跑通）

如果你电脑上此前没有配置过任何相关环境，按下面 **5 步** 即可完成全部安装。

### 第 1 步：准备基础环境（Node.js + Python 3）

- **Python 3**：macOS / Linux 通常已自带；终端运行 `python3 --version` 能看到 `Python 3.x` 即可（本仓库脚本仅用 Python 标准库，无需装任何包）。
- **Node.js（v20 及以上，用于安装 OpenCLI）**：终端运行 `node -v` 检查版本。如未安装：
  - macOS（推荐使用 [Homebrew](https://brew.sh/)）：`brew install node`
  - Windows / macOS 图形化安装包：前往 [Node.js 官网](https://nodejs.org/) 下载安装 LTS 版本。

### 第 2 步：安装唯一核心外部依赖 —— OpenCLI

`scripts/collect.py` 通过本机 [OpenCLI](https://github.com/jackwener/opencli) 复用你浏览器已登录的页面进行只读采集（不传出账号密码或 Cookie）。

```bash
npm install -g @jackwener/opencli
```

安装完成后运行 `opencli --version` 确认命令可用。

### 第 3 步：安装 OpenCLI 浏览器扩展并登录目标平台

OpenCLI 需要配合 Chrome / Chromium 的 **Browser Bridge** 扩展工作：

1. **安装扩展**（二选一）：
   - 前往 [OpenCLI GitHub Releases](https://github.com/jackwener/opencli/releases) 下载最新版 `opencli-extension.zip` 并解压；
   - 打开 Chrome 地址栏输入 `chrome://extensions/` → 打开右上角 **开发者模式** → 点击 **加载已解压的扩展程序** → 选择刚解压的文件夹（也可直接在 Chrome 应用商店搜索安装 OpenCLI Browser Bridge）。
2. **登录站点**：
   - 在同一个 Chrome 浏览器中打开并登录 [抖音网页版](https://www.douyin.com/)（如需拉取创作者热点词 `dy-hot`，同时登录 [抖音创作者中心](https://creator.douyin.com/)）。
   - 如后续需要跨平台交叉核验，按需在同一浏览器登录微博或小红书即可。

### 第 4 步：按需选装 FFmpeg（仅本地视频抽帧/提音时需要）

如果你只做榜单与图文/正文/评论调研，**可以跳过这一步**。只有在你需要调用 `scripts/media.py` 对本地视频做抽帧和提取音轨时，才需要安装 FFmpeg（含 `ffprobe`）：

- **macOS**：`brew install ffmpeg`
- **Windows**：`winget install Gyan.FFmpeg`

安装后运行 `ffmpeg -version` 确认生效。

### 第 5 步：获取本仓库并验证环境

1. **克隆本仓库到本机**：

```bash
git clone https://github.com/RazerberryLee/trending-words-scraper.git
cd trending-words-scraper
```

2. **检查安装是否就绪**：

```bash
# 检查脚本可用（无需联网）
python3 scripts/collect.py --help
python3 scripts/media.py --help

# 检查 OpenCLI 守护进程、浏览器扩展与站点连接（返回退出码 0 即表示实时采集就绪）
python3 scripts/collect.py doctor
```

3. **接入你的 AI Agent 开始使用**：
   - 本仓库不绑定某一家模型或客户端，遵循标准 Skill 目录结构。把整个 `trending-words-scraper` 文件夹放入你常用 AI Agent 的本地 Skill 目录，或在对话中直接告诉 Agent 读取本仓库根目录的 [`SKILL.md`](SKILL.md) 即可。
   - 接入后，直接用自然语言向 Agent 发起调研，例如：

> 请按 `trending-words-scraper` 的流程，帮我调研最近 7 天（填写具体日期）抖音上已经跨场景复用的中文流行词、原句和外部推广口播。优先抖音，按需用微博或小红书交叉核实。正文只放有跨场景真实用例的表达，推广口播单独成节，并注明哪些只读了文字、哪些回听了原声。

离线环境下也可直接用任意本地 JSON 快照体验回放功能（无需 OpenCLI 和联网）：

```bash
python3 scripts/collect.py replay /path/to/snapshot.json --out ./trending-words
```

---

## 三、仓库结构

本仓库采用**渐进式披露**设计，把「入口分流」「调研方法」和「工具脚本」拆分清楚：

| 路径 | 职责 |
|---|---|
| [`SKILL.md`](SKILL.md) | 入口指令：按用户问题分流（只看原榜、自主发现、核对原话、查推广口播、复查旧材料） |
| [`references/discovery.md`](references/discovery.md) | **下一步搜什么**：如何从榜单、高分享视频、改词版本和品牌用法顺藤摸瓜，以及何时停止 |
| [`references/extraction.md`](references/extraction.md) | **怎样从作品里取句**：如何区分正文/标签/评论/原声/字幕，以及本地视频抽帧复核方法 |
| [`references/verification.md`](references/verification.md) | **怎样比对真实用法**：如何判定跨场景复用、续查旧词、单列「推广口播」及写清证据边界 |
| [`scripts/collect.py`](scripts/collect.py) | 只读采集与离线回放：封装单次 OpenCLI 查询、`doctor` 连接诊断和历史 JSON `replay`，不做打分过滤 |
| [`scripts/media.py`](scripts/media.py) | 本地视频切片工具：调用 `ffmpeg` / `ffprobe` 按时间抽帧、提取 16 kHz 单声道音轨并生成 `index.json` |
| [`docs/使用说明.md`](docs/使用说明.md) | 完整实战指南：演示如何根据线索决策下一步检索、常见任务话术、输出目录解读与排错手册 |

---

## 四、能力边界与外部配套说明

本仓库**不是**「一条命令全自动产出整份周报」的黑盒工具，各环节边界明确如下：

| 环节 | 仓库是否内置 | 说明 |
|---|---|---|
| 单次站内检索 / 榜单抓取 / 历史回放 | 已内置（`scripts/collect.py`） | 依赖本机 **OpenCLI** 与浏览器登录态（`replay` 完全离线） |
| 本地视频按时间抽帧与提取单声道音轨 | 已内置（`scripts/media.py`） | 依赖选装的 **FFmpeg / ffprobe** 及已有本地视频 |
| 视频下载、语音转写（ASR）、多模态听看、批量音轨查重、写入飞书 | 未内置 | 需按需由运行环境、本机工具或人工配合完成 |

业务规则底线：
1. **不代写广告文案**，只提供带出处的原话、语境与改词机制；
2. **不预测爆款、不自创评分模型或凑数配额**，无新增如实说明；
3. **不把整条视频点赞/分享归给单句台词**，评论区整齐刷屏先核查是否为主播或脚本指令；
4. **无投放后台数据时一律标注「投放未核实」**，不将共用推广脚本混同为跑量验证。

---

## 五、详细使用与排错

准备独立跑完第一次调研，请继续阅读 **[docs/使用说明.md](docs/使用说明.md)**。
