# 热点捕手 (HotHunter) - 技术方案文档

## 一、项目概述

### 1.1 项目背景

帮助用户高效筛选B站视频和小红书热点内容，解决信息过载问题。

### 1.2 项目目标

- 解析B站视频链接，提取语音并生成AI摘要
- 抓取小红书热点话题，AI总结关键信息
- 飞书机器人定时推送每日汇总

### 1.3 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + Element Plus |
| 后端 | Flask + SQLAlchemy |
| 数据库 | SQLite |
| 部署 | 腾讯云服务器 (Ubuntu) |
| 大模型 | MiniMax API |

---

## 二、系统架构

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Vue前端   │────▶│  Flask后端  │────▶│ MiniMax API │
└─────────────┘     └──────┬──────┘     └─────────────┘
                           │
         ┌─────────────────┼─────────────────┐
         │                 │                 │
         ▼                 ▼                 ▼
   ┌──────────┐     ┌──────────┐     ┌──────────┐
   │ OpenClaw │     │  视频处理  │     │飞书机器人│
   │ 爬虫服务  │     │  服务     │     │ 推送服务  │
   └──────────┘     └──────────┘     └──────────┘
         │                 │
         └─────────────────┼─────────────────┘
                           ▼
              ┌─────────────────────────┐
              │    Multi-Agent 编排层     │
              │  ┌─────┐ ┌─────┐ ┌─────┐  │
              │  │爬虫 │ │分析 │ │写作 │  │
              │  │Agent│ │Agent│ │Agent│  │
              │  └─────┘ └─────┘ └─────┘  │
              │  ┌─────┐ ┌─────┐           │
              │  │审核 │ │路由 │           │
              │  │Agent│ │Agent│           │
              │  └─────┘ └─────┘           │
              └─────────────────────────┘
```

---

## 三、Multi-Agent 架构设计（核心亮点）

### 3.1 Agent 架构图

```
                         ┌─────────────────┐
                         │   Router Agent   │
                         │    (路由Agent)   │
                         │  理解用户意图     │
                         │  分发任务         │
                         └────────┬────────┘
                                  │
           ┌──────────────────────┼──────────────────────┐
           │                      │                      │
           ▼                      ▼                      ▼
   ┌──────────────┐      ┌──────────────┐      ┌──────────────┐
   │  Crawler     │      │   Analyzer    │      │   Writer     │
   │  Agent       │      │   Agent       │      │   Agent       │
   │  (爬虫Agent) │ ──▶  │   (分析Agent) │ ──▶  │   (写作Agent) │
   │              │      │              │      │              │
   │  抓取原始数据 │      │  分类/提取关键 │      │  生成摘要报告 │
   │  数据清洗    │      │  情感分析     │      │  多风格输出   │
   │  去重标准化  │      │  关键词提取   │      │  Markdown格式 │
   └──────────────┘      └──────────────┘      └──────────────┘
           │                      │                      │
           └──────────────────────┼──────────────────────┘
                                  │
                                  ▼
                         ┌─────────────────┐
                         │   Reviewer      │
                         │   Agent         │
                         │   (审核Agent)    │
                         │                 │
                         │  质量检查        │
                         │  格式调整        │
                         │  最终输出        │
                         └─────────────────┘
```

### 3.2 各 Agent 详细设计

#### 3.2.1 Router Agent（路由Agent）

**职责：** 理解用户输入，决定调用哪个处理流程

| 功能 | 描述 |
|------|------|
| 意图识别 | 判断是"视频摘要"还是"热点分析"还是"综合报告" |
| 参数解析 | 提取链接、关键词、时间范围等参数 |
| 任务分发 | 将任务传递给对应的处理Agent |

**Prompt 示例：**

```
你是一个智能路由Agent。用户输入：{user_input}

请判断用户的意图：
1. 如果是B站视频链接 → 返回 {"intent": "video_summary", "url": "xxx"}
2. 如果是询问热点 → 返回 {"intent": "hot_analysis", "source": "xhs"}
3. 如果是综合报告 → 返回 {"intent": "comprehensive_report"}
4. 其他 → 返回 {"intent": "unknown"}

只返回JSON格式。
```

#### 3.2.2 Crawler Agent（爬虫Agent）

**职责：** 通过OpenClaw抓取并清洗原始数据

| 功能 | 描述 |
|------|------|
| 数据抓取 | 通过OpenClaw API获取B站/小红书数据 |
| 数据清洗 | 去重、格式化、异常过滤 |
| 数据标准化 | 统一输出格式 |

**技术方案：**

```
OpenClaw API (部署在服务器上)
    │
    ├── /api/v1/bilibili/video    → 获取视频信息
    ├── /api/v1/bilibili/subtitle → 获取视频字幕
    └── /api/v1/xiaohongshu/hot   → 获取小红书热点
```

**Prompt 示例：**

```
你是一个数据处理Agent。请处理以下从OpenClaw获取的原始数据：

原始数据：{raw_data}

请完成：
1. 去除无效/重复内容
2. 提取关键字段（标题、热度、链接等）
3. 按热度排序
4. 输出JSON数组格式

只返回处理后的JSON数据。
```

#### 3.2.3 Analyzer Agent（分析Agent）

**职责：** 深度分析数据，提取有价值的信息

| 功能 | 描述 |
|------|------|
| 分类分析 | 将内容按类别分类（美妆/美食/数码等） |
| 情感分析 | 判断热点话题的情感倾向 |
| 关键词提取 | 提取核心关键词和趋势 |
| 趋势判断 | 分析热度变化趋势 |

**Prompt 示例：**

```
你是一个数据分析专家。请分析以下小红书热点数据：

数据：{hot_data}

请输出：
1. 热点分类统计（各类别数量和占比）
2. 情感倾向分析（正面/中性/负面）
3. TOP 10 关键词
4. 趋势洞察（哪些话题正在上升）

要求：分析专业、逻辑清晰。
```

#### 3.2.4 Writer Agent（写作Agent）

**职责：** 生成最终输出内容

| 功能 | 描述 |
|------|------|
| 摘要生成 | 根据分析结果生成简洁摘要 |
| 风格选择 | 支持多种风格（专业/轻松/简洁） |
| 格式输出 | Markdown格式，支持飞书卡片 |

**Prompt 示例：**

```
你是一个专业的内容撰写专家。请根据以下分析结果生成报告：

分析结果：{analysis_result}

要求：
1. 标题醒目，吸引读者
2. 内容简洁有条理
3. 使用Markdown格式
4. 适当添加emoji增加可读性
5. 报告长度控制在500字以内
```

#### 3.2.5 Reviewer Agent（审核Agent）

**职责：** 质量把控，确保输出质量

| 功能 | 描述 |
|------|------|
| 质量检查 | 检查内容完整性、逻辑性 |
| 格式校验 | 校验Markdown格式、链接有效性 |
| 优化建议 | 发现问题并修正 |
| 最终确认 | 确认后输出 |

**Prompt 示例：**

```
你是一个内容审核专家。请审核以下内容：

待审核内容：{content}

检查项：
1. 内容是否完整
2. 逻辑是否清晰
3. 格式是否正确
4. 是否有错别字

如果有问题，请直接修改。如果没问题，返回"审核通过"。
```

### 3.3 Agent 通信协议

```python
# Agent 消息格式
class AgentMessage:
    def __init__(self):
        self.role: str = "assistant"  # agent名称
        self.content: str = ""        # 消息内容
        self.metadata: dict = {}      # 元数据
        self.status: str = "pending"  # pending/running/completed/failed

# Agent 响应格式
{
    "agent": "analyzer",
    "status": "completed",
    "result": {
        "categories": ["美妆", "数码", "美食"],
        "keywords": ["iPhone16", "春季穿搭"],
        "sentiment": "positive"
    },
    "next_agent": "writer",
    "metadata": {
        "tokens_used": 1500,
        "process_time": "2.3s"
    }
}
```

### 3.4 Agent 编排流程

```python
# Agent 编排器
class AgentOrchestrator:
    def __init__(self):
        self.agents = {
            'router': RouterAgent(),
            'crawler': CrawlerAgent(),
            'analyzer': AnalyzerAgent(),
            'writer': WriterAgent(),
            'reviewer': ReviewerAgent()
        }

    async def process(self, user_input: str) -> dict:
        """主处理流程"""

        # 1. 路由
        route_result = await self.agents['router'].process(user_input)

        # 2. 爬虫
        raw_data = await self.agents['crawler'].process(route_result)

        # 3. 分析
        analysis = await self.agents['analyzer'].process(raw_data)

        # 4. 写作
        content = await self.agents['writer'].process(analysis)

        # 5. 审核（可循环多次）
        for _ in range(2):  # 最多审核2次
            review_result = await self.agents['reviewer'].process(content)
            if review_result['status'] == 'approved':
                break
            content = review_result['revised_content']

        return content
```

### 3.5 多Agent优势

| 方面 | 单Agent | 多Agent |
|------|---------|---------|
| 职责划分 | 所有任务一人完成 | 专人专事，质量更高 |
| 可扩展性 | 难以扩展 | 轻松添加新Agent |
| 容错性 | 一个环节出错全失败 | 单个Agent失败不影响其他 |
| 输出质量 | 质量不稳定 | 审核机制保证质量 |
| 维护性 | 代码耦合严重 | 模块解耦，易维护 |
| 面试亮点 | 一般 | 突出（展示Agent架构理解） |

### 3.6 技术亮点

1. **Agent编排** — 使用Flask + asyncio实现异步Agent调用
2. **状态管理** — 每个Agent有独立状态，便于调试
3. **错误处理** — 单个Agent失败可重试，不影响整体
4. **可扩展** — 新增Agent只需注册到编排器
5. **成本控制** — 可根据需求选择调用哪些Agent

---

## 四、功能模块详细设计

### 3.1 B站视频摘要模块

#### 3.1.1 处理流程

```
用户输入B站链接 (av/bv号)
      │
      ▼
1. 链接解析 ──▶ 提取BV号
      │
      ▼
2. OpenClaw调用 ──▶ 获取视频信息 + 字幕/音频
      │
      ▼
3. 语音转文字 ──▶ MiniMax ASR（如有字幕直接使用）
      │
      ▼
4. AI摘要生成 ──▶ MiniMax 大模型
      │
      ▼
返回结果 + 存储历史
```

#### 3.1.2 核心技术点

| 步骤 | 技术方案 | 具体工具/接口 |
|------|----------|----------------|
| 链接解析 | 正则表达式 | Python re模块 |
| 数据采集 | OpenClaw API | 获取视频信息、字幕、评论 |
| 语音转文字 | MiniMax ASR API | `https://api.minimax.chat/v1/asr` |
| 生成摘要 | MiniMax 大模型 | `https://api.minimax.chat/v1/text/chatcompletion_v2` |

#### 3.1.2.1 OpenClaw 配置

```
OpenClaw API 端点: http://<openclaw-server>:8000/api/v1
支持的平台: Bilibili, Xiaohongshu, Douyin, Weibo 等

调用示例:
- 获取B站视频信息: POST /bilibili/video -d {"bvid": "BVxxx"}
- 获取视频字幕: POST /bilibili/subtitle -d {"bvid": "BVxxx"}
- 获取小红书热点: POST /xiaohongshu/hot
```

#### 3.1.3 核心代码逻辑

```python
# 1. 链接解析
def parse_bilibili_url(url: str) -> str:
    """提取B站视频BV号"""
    bv_pattern = r'BV[\w]+'
    match = re.search(bv_pattern, url)
    return match.group(0) if match else None

# 2. OpenClaw 调用封装
class OpenClawClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url

    def get_bilibili_video(self, bvid: str) -> dict:
        """获取B站视频信息"""
        resp = requests.post(
            f"{self.base_url}/api/v1/bilibili/video",
            json={"bvid": bvid},
            timeout=30
        )
        return resp.json()

    def get_bilibili_subtitle(self, bvid: str) -> dict:
        """获取B站视频字幕"""
        resp = requests.post(
            f"{self.base_url}/api/v1/bilibili/subtitle",
            json={"bvid": bvid},
            timeout=30
        )
        return resp.json()

    def get_xhs_hot(self) -> dict:
        """获取小红书热点"""
        resp = requests.post(
            f"{self.base_url}/api/v1/xiaohongshu/hot",
            timeout=30
        )
        return resp.json()

# 3. 视频摘要处理流程
def process_video_summary(bv_id: str) -> dict:
    """B站视频摘要处理流程"""

    # 获取视频信息
    video_data = openclaw.get_bilibili_video(bv_id)
    video_info = video_data.get('data', {})

    # 获取字幕（优先使用）
    subtitle_data = openclaw.get_bilibili_subtitle(bv_id)
    subtitles = subtitle_data.get('data', {}).get('subtitles', [])

    # 合并字幕文本
    full_text = ""
    if subtitles:
        for sub in subtitles:
            full_text += sub.get('content', '') + " "
    else:
        # 无字幕则返回提示
        return {
            'success': False,
            'message': '该视频无字幕，无法生成摘要'
        }

    # 调用MiniMax生成摘要
    summary = minimax_client.chat(
        f"请用简洁的语言总结以下视频内容，保留关键信息：\n{full_text[:5000]}"
    )

    return {
        'success': True,
        'video_info': {
            'title': video_info.get('title'),
            'author': video_info.get('author'),
            'duration': video_info.get('duration')
        },
        'summary': summary
    }
```

#### 3.1.4 边界情况处理

| 情况 | 解决方案 |
|------|----------|
| 视频太长 (>1小时) | 分段处理，每10分钟为一段，分别ASR后拼接 |
| 视频无语音 | 返回提示"该视频无语音内容" |
| BV号不存在 | 返回错误"视频不存在" |
| 下载失败 | 重试3次，失败返回错误信息 |
| 付费/大会员视频 | 返回提示"不支持付费视频" |

---

### 3.2 小红书热点模块

#### 3.2.1 处理流程

```
定时任务触发 / 用户手动刷新
      │
      ▼
1. OpenClaw调用 ──▶ 获取小红书热点数据
      │
      ▼
2. 数据清洗 ──▶ 去重、格式化
      │
      ▼
3. AI总结 ──▶ 分类、提取关键信息
      │
      ▼
存储 + 返回前端
```

#### 3.2.2 核心技术点

| 步骤 | 技术方案 | 说明 |
|------|----------|------|
| 热点获取 | OpenClaw API | 统一的数据采集服务 |
| 数据字段 | 话题、热度、关联笔记 | 标题、封面图、作者、点赞数 |
| 缓存机制 | SQLite | 每日热点快照，1小时更新一次 |
| 反爬处理 | OpenClaw内置 | 无需关心 |

#### 3.2.3 核心代码逻辑

```python
# 1. 通过OpenClaw获取小红书热点
def get_xhs_hot() -> list:
    """通过OpenClaw获取小红书热搜数据"""
    # 使用已定义的OpenClawClient
    resp = openclaw.get_xhs_hot()
    return parse_hot_data(resp)

# 2. 解析热点数据
def parse_hot_data(data: dict) -> list:
    """解析OpenClaw返回的数据"""
    hot_list = []
    items = data.get('data', [])[:20]  # 取前20条

    for item in items:
        hot_list.append({
            'id': item.get('id'),
            'title': item.get('title'),
            'heat': item.get('heat', 0),
            'cover': item.get('cover', ''),
            'link': item.get('link', '')
        })

    return hot_list

# 3. AI总结热点
def summarize_hot(hot_list: list) -> str:
    """调用AI总结热点"""
    prompt = f"""请分析以下小红书热搜话题，进行分类总结：

    {json.dumps(hot_list, ensure_ascii=False)}

    请按以下格式输出：
    1. 热门话题分类（美妆/美食/数码/生活/情感等）
    2. 近期热点趋势分析
    3. 最值得关注的内容（3-5条）

    要求：语言简洁，分析专业"""

    return minimax_client.chat(prompt)
```

#### 3.2.4 边界情况处理

| 情况 | 解决方案 |
|------|----------|
| API请求失败 | 降级到备用数据源或返回缓存数据 |
| 反爬限制 | 使用代理IP池、降低请求频率 |
| 数据为空 | 返回提示"暂无热点数据" |
| Cookie过期 | 提示用户重新配置（可选功能） |

---

### 3.3 飞书推送模块

#### 3.3.1 处理流程

```
定时任务 (每天9:00)
      │
      ▼
1. 组装推送内容 ──▶ 获取最新数据 + AI润色
      │
      ▼
2. 飞书消息格式 ──▶ 构建卡片消息
      │
      ▼
3. 调用WebHook ──▶ 发送到飞书群
```

#### 3.3.2 核心技术点

| 功能 | 技术方案 |
|------|----------|
| 定时任务 | APScheduler |
| 消息推送 | 飞书机器人 WebHook |
| 消息格式 | 富文本卡片 (interactive card) |
| 推送控制 | 开启/关闭、推送时间可配置 |

#### 3.3.3 核心代码逻辑

```python
from apscheduler.schedulers.background import BackgroundScheduler

# 1. 配置飞书机器人
FEISHU_WEBHOOK = "https://open.feishu.cn/open-apis/bot/v2/hook/{webhook_id}"

# 2. 定时任务管理
scheduler = BackgroundScheduler()

def setup_feishu_scheduler(enabled: bool, hour: int = 9, minute: int = 0):
    """配置定时任务"""
    # 先移除已有任务
    if scheduler.get_job('daily_feishu_push'):
        scheduler.remove_job('daily_feishu_push')

    if enabled:
        scheduler.add_job(
            send_daily_summary,
            'cron',
            hour=hour,
            minute=minute,
            id='daily_feishu_push'
        )

# 3. 发送飞书消息
def send_feishu_message(content: str, webhook_url: str):
    """发送富文本卡片消息"""
    headers = {'Content-Type': 'application/json'}

    card = {
        "msg_type": "interactive",
        "card": {
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": "🕸️ 热点捕手 - 每日简报"
                },
                "template": "blue"
            },
            "elements": [
                {
                    "tag": "div",
                    "text": {
                        "tag": "lark_md",
                        "content": content
                    }
                },
                {
                    "tag": "div",
                    "text": {
                        "tag": "lark_md",
                        "content": f"🕐 更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
                    },
                    "mode": "right"
                }
            ]
        }
    }

    requests.post(webhook_url, json=card, headers=headers, timeout=10)

# 4. 每日汇总生成
def send_daily_summary():
    """生成并发送每日汇总"""
    # 获取小红书热点
    xhs_data = get_xhs_hot()

    # AI润色
    ai_summary = minimax_client.chat(
        f"请用友好的语气总结以下小红书热点内容，用Markdown格式呈现：\n{xhs_data}"
    )

    # 发送飞书
    send_feishu_message(ai_summary, FEISHU_WEBHOOK)
```

#### 3.3.4 消息卡片示例

```
┌─────────────────────────────────────┐
│  🕸️ 热点捕手 - 今日热点             │
├─────────────────────────────────────┤
│  📈 小红书热点                      │
│  ────────────────────────────────  │
│  1. #春季穿搭#        🔥 52万       │
│  2. #懒人美食#        🔥 35万       │
│  3. #iPhone16#       🔥 28万       │
│                                     │
│  💡 趋势分析                        │
│  近期美妆、数码话题热度上升...       │
│                                     │
│  🕐 更新时间: 2024-01-15 09:00     │
└─────────────────────────────────────┘
```

---

### 3.4 热点趋势可视化模块（Web大屏）

#### 3.4.1 功能描述

通过可视化大屏实时展示热点趋势数据，支持多种图表类型，让数据更加直观。

#### 3.4.2 可视化图表类型

| 图表类型 | 用途 | 技术栈 |
|----------|------|--------|
| 热点词云 | 展示高频热点话题 | ECharts wordcloud |
| 趋势折线图 | 展示热度随时间变化 | ECharts line |
| 分类饼图 | 展示热点分类占比 | ECharts pie |
| 排行榜 | 实时TOP10热点 | ECharts bar |
| 热力图 | 展示热点时间段分布 | ECharts heatmap |

#### 3.4.3 处理流程

```
定时任务 / 用户访问大屏
      │
      ▼
1. 数据获取 ──▶ 从数据库获取历史热点数据
      │
      ▼
2. 数据处理 ──▶ 按时间聚合、分类统计
      │
      ▼
3. 前端渲染 ──▶ ECharts 图表渲染
      │
      ▼
展示大屏
```

#### 3.4.4 核心代码逻辑

```python
# 后端：获取趋势数据
def get_trend_data(days: int = 7) -> dict:
    """获取热点趋势数据"""

    # 获取最近N天的热点数据
    hot_data = XhsHotCache.query.filter(
        XhsHotCache.created_at >= datetime.now() - timedelta(days=days)
    ).all()

    # 数据处理
    trend_data = {
        'timeline': [],           # 时间线
        'category_dist': {},     # 分类分布
        'top_keywords': [],      # TOP关键词
        'heat_trend': []         # 热度趋势
    }

    for record in hot_data:
        data = json.loads(record.hot_data)
        date_str = record.created_at.strftime('%m-%d')

        # 按日期聚合
        if date_str not in trend_data['timeline']:
            trend_data['timeline'].append(date_str)
            trend_data['heat_trend'].append(0)

        trend_data['heat_trend'][-1] += len(data)

        # 分类统计
        for item in data:
            category = item.get('category', '其他')
            trend_data['category_dist'][category] = \
                trend_data['category_dist'].get(category, 0) + 1

    # 获取TOP关键词
    all_keywords = []
    for record in hot_data:
        data = json.loads(record.hot_data)
        for item in data:
            all_keywords.append(item.get('title', ''))

    # 词频统计
    from collections import Counter
    keyword_counts = Counter(all_keywords)
    trend_data['top_keywords'] = [
        {'name': k, 'value': v} for k, v in keyword_counts.most_common(50)
    ]

    return trend_data
```

#### 3.4.5 前端大屏展示

```vue
<!-- TrendDashboard.vue -->
<template>
  <div class="dashboard">
    <!-- 顶部标题 -->
    <div class="header">
      <h1>🕸️ 热点捕手 - 趋势大屏</h1>
      <span class="update-time">更新时间: {{ updateTime }}</span>
    </div>

    <!-- 图表区域 -->
    <div class="charts-grid">
      <!-- 词云 -->
      <div class="chart-item">
        <h3>热点词云</h3>
        <div ref="wordCloudRef" class="chart"></div>
      </div>

      <!-- 趋势折线图 -->
      <div class="chart-item">
        <h3>热度趋势</h3>
        <div ref="trendLineRef" class="chart"></div>
      </div>

      <!-- 分类饼图 -->
      <div class="chart-item">
        <h3>分类分布</h3>
        <div ref="categoryPieRef" class="chart"></div>
      </div>

      <!-- TOP排行榜 -->
      <div class="chart-item">
        <h3>TOP10 热点</h3>
        <div ref="topBarRef" class="chart"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import * as echarts from 'echarts'
import 'echarts-wordcloud'
import { onMounted, ref } from 'vue'
import { getTrendData } from '@/api'

const wordCloudRef = ref(null)
const trendLineRef = ref(null)
const categoryPieRef = ref(null)
const topBarRef = ref(null)
const updateTime = ref('')

// 初始化图表
onMounted(async () => {
  const data = await getTrendData(7)
  updateTime.value = new Date().toLocaleString()

  // 词云
  echarts.init(wordCloudRef.value).setOption({
    series: [{
      type: 'wordCloud',
      data: data.top_keywords,
      sizeRange: [12, 60],
      rotationRange: [0, 90]
    }]
  })

  // 趋势折线图
  echarts.init(trendLineRef.value).setOption({
    xAxis: { type: 'category', data: data.timeline },
    yAxis: { type: 'value' },
    series: [{
      data: data.heat_trend,
      type: 'line',
      smooth: true,
      areaStyle: {}
    }]
  })

  // 分类饼图
  const pieData = Object.entries(data.category_dist).map(([k, v]) => ({ name: k, value: v }))
  echarts.init(categoryPieRef.value).setOption({
    series: [{ type: 'pie', radius: '50%', data: pieData }]
  })

  // TOP排行榜
  echarts.init(topBarRef.value).setOption({
    xAxis: { type: 'value' },
    yAxis: { type: 'category', data: data.top_keywords.slice(0, 10).map(i => i.name) },
    series: [{
      type: 'bar',
      data: data.top_keywords.slice(0, 10).map(i => i.value)
    }]
  })
})
</script>
```

#### 3.4.6 大屏效果预览

```
┌─────────────────────────────────────────────────────────────────┐
│                     🕸️ 热点捕手 - 趋势大屏                      │
│                                          更新时间: 2024-01-15 14:30│
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   ┌──────────────┐    ┌──────────────┐    ┌──────────────┐    │
│   │   热点词云    │    │   热度趋势    │    │   分类分布    │    │
│   │              │    │              │    │              │    │
│   │  春季穿搭    │    │    /\        │    │    美妆       │    │
│   │   懒人美食   │    │   /  \       │    │     30%      │    │
│   │  iPhone16   │    │  /    \      │    │              │    │
│   │   数码测评   │    │ /------\     │    │    美食       │    │
│   │              │    │ 7天趋势      │    │     25%      │    │
│   └──────────────┘    └──────────────┘    └──────────────┘    │
│                                                                 │
│   ┌──────────────────────────────────────────────────────────┐  │
│   │                        TOP10 热点排行                     │  │
│   │  #春季穿搭#    ████████████████████  52万              │  │
│   │  #懒人美食#    █████████████████     35万              │  │
│   │  #iPhone16#   ██████████████        28万              │  │
│   │  #数码测评#   ███████████           20万              │  │
│   └──────────────────────────────────────────────────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

#### 3.4.7 技术亮点

| 亮点 | 描述 |
|------|------|
| 实时刷新 | 每5分钟自动更新数据 |
| 多种图表 | 词云、折线、饼图、条形图等多种展示 |
| 响应式布局 | 适配不同屏幕尺寸 |
| 动画效果 | 图表加载动画，提升视觉效果 |
| 数据聚合 | 多天数据聚合分析 |

---

## 五、API 设计

### 4.1 后端API列表

| 接口 | 方法 | 功能 | 参数 |
|------|------|------|------|
| `/api/video/summary` | POST | B站视频摘要 | `{url: string}` |
| `/api/video/history` | GET | 视频摘要历史 | `page, size` |
| `/api/xhs/hot` | GET | 获取小红书热点 | 无 |
| `/api/xhs/summary` | GET | 获取AI总结 | 无 |
| `/api/feishu/send` | POST | 手动触发推送 | 无 |
| `/api/feishu/config` | POST | 配置飞书推送 | `{enabled, time, webhook_url}` |
| `/api/feishu/config` | GET | 获取推送配置 | 无 |
| `/api/trend/data` | GET | 获取趋势数据 | `days` |
| `/api/trend/wordcloud` | GET | 获取词云数据 | `days` |

### 4.2 响应格式

```json
// 成功响应
{
  "code": 0,
  "message": "success",
  "data": {}
}

// 错误响应
{
  "code": 1,
  "message": "错误信息",
  "data": null
}
```

---

## 六、数据库设计

### 5.1 表结构

```python
# 视频历史记录
class VideoHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    bv_id = db.Column(db.String(20), unique=True)
    title = db.Column(db.String(200))
    summary = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)

# 小红书热点缓存
class XhsHotCache(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hot_data = db.Column(db.Text)  # JSON存储
    ai_summary = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)

# 飞书配置
class FeishuConfig(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    webhook_url = db.Column(db.String(500))
    push_enabled = db.Column(db.Boolean, default=False)
    push_hour = db.Column(db.Integer, default=9)
    push_minute = db.Column(db.Integer, default=0)
    updated_at = db.Column(db.DateTime, default=datetime.now)
```

---

## 七、前端设计

### 6.1 页面结构

```
src/
├── views/
│   ├── HomeView.vue          # 首页/功能选择
│   ├── VideoSummary.vue     # B站视频摘要
│   ├── XhsHot.vue          # 小红书热点
│   ├── TrendDashboard.vue  # 热点趋势大屏 ← 新增
│   └── Settings.vue        # 设置/飞书配置
├── components/
│   ├── UrlInput.vue         # 链接输入组件
│   ├── ResultCard.vue      # 结果展示卡片
│   ├── HotList.vue         # 热点列表
│   ├── TrendChart.vue      # 趋势图表组件 ← 新增
│   └── Loading.vue         # 加载状态
└── api/
    └── index.js            # API封装
```

### 6.2 页面设计

#### 首页
- 两个功能入口卡片：「B站视频摘要」和「小红书热点」
- 底部：飞书推送设置入口

#### B站视频摘要页
- 输入框：B站链接输入，支持回车提交
- 按钮：「生成摘要」，加载状态显示
- 进度展示：下载中 → 转写中 → 生成摘要中
- 结果展示：视频封面、标题、信息 + AI摘要

#### 小红书热点页
- 热搜列表：序号、标题、热度
- 分类标签：美妆、美食、数码、生活等
- AI总结面板：关键趋势分析

---

## 八、目录结构

```
hot-hunter/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # Flask应用
│   │   ├── config.py            # 配置
│   │   ├── models.py            # 数据库模型
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   ├── video.py         # 视频API
│   │   │   ├── xhs.py           # 小红书API
│   │   │   └── feishu.py       # 飞书API
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── openclaw.py     # OpenClaw客户端
│   │       ├── minimax.py      # MiniMax封装
│   │       └── feishu.py       # 飞书服务
│   ├── utils/
│   │   └── helpers.py
│   ├── requirements.txt
│   └── run.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── views/
│   │   ├── api/
│   │   ├── App.vue
│   │   └── main.js
│   ├── package.json
│   └── vite.config.js
└── README.md
```

---

## 九、MiniMax API 封装

```python
# services/minimax.py
import requests
from typing import Optional

class MiniMaxClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.minimax.chat/v1"

    def chat(
        self,
        prompt: str,
        model: str = "abab6.5s-chat",
        temperature: float = 0.7
    ) -> str:
        """文本对话"""
        url = f"{self.base_url}/text/chatcompletion_v2"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature
        }

        resp = requests.post(url, json=data, headers=headers, timeout=60)
        result = resp.json()

        if 'choices' in result and len(result['choices']) > 0:
            return result['choices'][0]['message']['content']
        else:
            raise Exception(f"MiniMax API error: {result}")

    def asr(self, audio_path: str) -> str:
        """语音转文字 - 需查阅最新API文档"""
        # TODO: 实现ASR功能
        pass

    def tts(self, text: str) -> str:
        """文字转语音 - 需查阅最新API文档"""
        # TODO: 实现TTS功能
        pass
```

---

## 十、部署方案

### 9.1 服务器信息

| 项目 | 值 |
|------|-----|
| 服务器 | 腾讯云服务器 |
| IP | 43.139.112.45 |
| 系统 | Ubuntu |
| 用户 | ubuntu |

### 9.2 环境要求

| 软件 | 版本 |
|------|------|
| Ubuntu | 20.04 LTS |
| Python | 3.10+ |
| Node.js | 18+ |
| Nginx | 1.18+ |

### 9.3 部署步骤

```bash
# 1. 安装系统依赖
sudo apt update && sudo apt install -y python3.10 python3-pip nginx git

# 2. 克隆项目
cd /var/www
sudo git clone https://github.com/your-repo/hot-hunter.git
cd hot-hunter

# 3. 安装后端依赖
cd backend
pip install -r requirements.txt

# 4. 安装前端依赖
cd ../frontend
npm install

# 5. 构建前端
npm run build

# 6. 配置Nginx
sudo cp nginx.conf /etc/nginx/sites-available/hot-hunter
sudo ln -s /etc/nginx/sites-available/hot-hunter /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx

# 7. 配置Systemd服务（后端）
sudo cp hot-hunter.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable hot-hunter
sudo systemctl start hot-hunter
```

### 9.4 Nginx 配置

```nginx
server {
    listen 80;
    server_name 43.139.112.45;

    # 前端静态文件
    location / {
        root /var/www/hot-hunter/frontend/dist;
        index index.html;
        try_files $uri $uri/ /index.html;
    }

    # 后端API代理
    location /api {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

---

## 十一、环境变量配置

```bash
# backend/.env
FLASK_APP=app.main
FLASK_ENV=production
SECRET_KEY=your-secret-key

# OpenClaw配置
OPENCLAW_BASE_URL=http://localhost:8000

# MiniMax配置
MINIMAX_API_KEY=sk-xxx

# 飞书配置（可选）
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/xxx
```

---

## 十二、项目时间估算

| 阶段 | 功能 | 预估时间 |
|------|------|----------|
| Phase 1 | 项目搭建 + B站视频摘要 | 3-4天 |
| Phase 2 | 小红书热点抓取 | 2-3天 |
| Phase 3 | 飞书推送 | 1-2天 |
| Phase 4 | 部署 + 优化 | 2-3天 |
| **总计** | | **8-12天** |

---

## 十三、注意事项

1. **B站视频下载**：需遵守B站服务条款，仅用于个人学习
2. **小红书爬虫**：注意反爬策略，避免频繁请求被封IP
3. **API安全**：MiniMax API密钥妥善保管，不要提交到公开仓库
4. **飞书Webhook**：创建机器人后获取Webhook URL，注意保密
5. **视频长度**：长视频处理时间较长，建议设置超时机制

---

## 附录

### A. 依赖列表

**后端 (requirements.txt)**
```
flask==3.0.0
flask-cors==4.0.0
sqlalchemy==2.0.23
requests==2.31.0
apscheduler==3.10.4
python-dotenv==1.0.0
```

**前端 (package.json)**
```
vue@3.4.0
vite@5.0.0
element-plus@2.5.0
axios@1.6.0
vue-router@4.2.0
echarts@5.4.0
echarts-wordcloud@2.1.0
```

### B. 参考资源

- MiniMax API文档：https://platform.minimaxi.com/document
- Flask文档：https://flask.palletsprojects.com/
- Vue 3文档：https://vuejs.org/
- yt-dlp：https://github.com/yt-dlp/yt-dlp
- 飞书机器人：https://open.feishu.cn/document/client-docs/bot-v3/add-custom-bot
