---
name: telegram-trace
description: "Telegram 聊天记录分析助手，用于导入、查询、搜索、统计、导出和可视化 Telegram 聊天数据。支持 Telegram Desktop 导出的 JSON，也支持通过 Telethon 从个人账号或 bot 拉取聊天记录。适用场景：查看特定联系人/群组消息、关键词搜索、活跃度分析、互动趋势、待办提取、周报月报、关系/客户跟进、生成 HTML 报告。触发词：telegram、telethon、tg、聊天记录、分析聊天、导出聊天、生成报告、生成仪表板。"
compatibility: "macOS / Windows / Linux。离线分析依赖 Telegram Desktop JSON 导出；在线抓取依赖 Python 3.10+ 和 telethon。"
---

# Telegram 聊天记录分析助手

查询、分析和导出 Telegram 聊天数据，支持离线 JSON 导出和 Telethon 在线拉取两种模式。

本 Skill 的目标是复刻 WeTrace 的聊天分析能力：除数据来源从微信换成 Telegram 之外，查询、搜索、分析、导出、洞察和可视化报告的工作流保持同构。

## 前置条件

### 模式 A：离线导出分析（推荐起步）

1. Telegram Desktop 打开目标聊天或全量数据导出
2. `Settings -> Advanced -> Export Telegram data`
3. Format 选择 `Machine-readable JSON`
4. 得到 `result.json`

### 模式 B：Telethon 在线拉取

1. 到 https://my.telegram.org/apps 创建应用
2. 获取 `api_id` 和 `api_hash`
3. 安装依赖：

```bash
python -m pip install telethon
```

4. 第一次运行会要求输入手机号、验证码和二步验证密码（如有）

## 核心工作流程

### 1. 理解用户意图

将请求分类为：

- **查询**：查看某个联系人、群组、频道的消息
- **搜索**：关键词搜索，支持全局或限定会话
- **统计**：消息数、发送者排行、媒体类型、活跃时段
- **分析**：聊天摘要、话题变化、互动节奏、待办事项
- **导出**：导出 HTML、PDF、DOCX、CSV、XLSX、JSON、JSONL、TXT
- **可视化**：生成热力图、趋势图、仪表板页面
- **AI 分析**：通过统一 AI 层生成摘要、待办、对话分类、情感和客户健康度建议

### 2. 提取参数

从用户请求中识别关键参数：

- **数据来源**：Telegram Desktop `result.json`、导出目录、或 Telethon dialog
- **联系人/会话名称**：私聊名、群组名、频道名或参与者名称
- **时间范围**：最近一周、上个月、今年、绝对日期等
- **关键词**：搜索词、业务词、客户名、订单名
- **格式**：HTML、PDF、DOCX、CSV、XLSX、JSON、JSONL、TXT
- **报告类型**：摘要、待办、热力图、趋势、周报月报、仪表板、对话摘要、客户健康度

### 3. 确认数据来源

优先寻找用户提供的 Telegram Desktop `result.json`。如果用户要求实时获取或没有导出文件，再使用 Telethon。

### 4. 使用脚本工具

脚本位置：`scripts/telegram_trace.py`

常用命令：

```bash
# 查看导出文件概览
python scripts/telegram_trace.py inspect --input /path/to/result.json

# 列出聊天
python scripts/telegram_trace.py chats --input /path/to/result.json --limit 30
python scripts/telegram_trace.py sessions --input /path/to/result.json --limit 30

# 联系人/参与者
python scripts/telegram_trace.py contacts --input /path/to/result.json --limit 30
python scripts/telegram_trace.py contact --input /path/to/result.json --contact "张磊"
python scripts/telegram_trace.py need-contact --input /path/to/result.json --days 7

# 搜索关键词
python scripts/telegram_trace.py search --input /path/to/result.json --keyword "项目" --limit 50
python scripts/telegram_trace.py search-context --input /path/to/result.json --keyword "项目" --before 5 --after 5

# 查看某个聊天的最近消息
python scripts/telegram_trace.py messages --input /path/to/result.json --chat "产品群" --limit 80

# 生成统计
python scripts/telegram_trace.py stats --input /path/to/result.json --chat "产品群"
python scripts/telegram_trace.py dashboard --input /path/to/result.json
python scripts/telegram_trace.py analysis hourly --input /path/to/result.json
python scripts/telegram_trace.py analysis daily --input /path/to/result.json

# 统一 AI 分析
python scripts/telegram_trace.py ai --input /path/to/result.json --task summary --ai-provider local
python scripts/telegram_trace.py ai --input /path/to/result.json --task todos --ai-provider auto

# 多格式导出
python scripts/telegram_trace.py export --format pdf --input /path/to/result.json --chat "产品群" --output ~/telegram-trace-exports/chat.pdf
python scripts/telegram_trace.py export --format docx --input /path/to/result.json --chat "产品群" --output ~/telegram-trace-exports/chat.docx
python scripts/telegram_trace.py export --format xlsx --input /path/to/result.json --chat "产品群" --output ~/telegram-trace-exports/chat.xlsx

# 生成 HTML 仪表板
python scripts/telegram_trace.py report --type dashboard --input /path/to/result.json --chat "产品群" --output ~/telegram-trace-exports/report.html

# 生成 8 类 WeTrace 对齐报告
python scripts/telegram_trace.py report --type summary --input /path/to/result.json --output ~/telegram-trace-exports/summary.html
python scripts/telegram_trace.py report --type todos --input /path/to/result.json --output ~/telegram-trace-exports/todos.html
python scripts/telegram_trace.py report --type heatmap --input /path/to/result.json --output ~/telegram-trace-exports/heatmap.html
python scripts/telegram_trace.py report --type trend --input /path/to/result.json --output ~/telegram-trace-exports/trend.html
python scripts/telegram_trace.py report --type period --input /path/to/result.json --output ~/telegram-trace-exports/period.html
python scripts/telegram_trace.py report --type dashboard --input /path/to/result.json --output ~/telegram-trace-exports/dashboard.html
python scripts/telegram_trace.py report --type conversation --input /path/to/result.json --output ~/telegram-trace-exports/conversation.html
python scripts/telegram_trace.py report --type health --input /path/to/result.json --output ~/telegram-trace-exports/health.html

# 使用 AI 生成报告内容
python scripts/telegram_trace.py report --type summary --input /path/to/result.json --ai-provider auto --output ~/telegram-trace-exports/summary.html

# 用 Telethon 拉取某个会话
python scripts/telegram_trace.py fetch --api-id 123456 --api-hash abcdef --dialog "Saved Messages" --limit 1000 --output saved_messages.json
```

完整 CLI 参考：查看 [references/api.md](references/api.md)

脚本文档：查看 [scripts/README.md](scripts/README.md)

### 5. 处理和呈现数据

#### 简单查询/搜索

以清晰、结构化的格式呈现消息，包含时间、会话、发送者和内容。

#### 分析任务

1. 从脚本获取结构化统计
2. 使用 [references/analysis-prompts.md](references/analysis-prompts.md) 中的模板生成 AI 总结
3. 明确区分事实统计和推断洞察

#### 导出任务

调用 `export` 或 `report`，告知用户生成文件路径。

#### 洞察任务

1. 从 `messages/search/stats/analysis` 收集数据
2. 综合消息内容、频率、时间和参与者
3. 给出可执行建议
4. 对私人关系和敏感内容保持克制

### 6. 错误处理

- **找不到文件**：确认 Telegram Desktop 导出路径，优先搜索 `Downloads/Telegram Desktop`
- **JSON 解析失败**：检查导出是否仍在进行；如果文件没有正常结尾，等待导出完成后重试
- **无数据返回**：验证 `--chat`、`--since`、`--until` 和关键词
- **联系人/会话不存在**：先运行 `sessions` 或 `contacts` 查找真实名称
- **Telethon 登录失败**：检查 `api_id`、`api_hash`、手机号、验证码和二步验证
- **HTML 图表不显示**：Chart.js 使用 CDN，离线环境可能只有表格和基础内容

## 时间范围

支持参数：

- `--since 2026-01-01`
- `--until 2026-06-30`
- `--limit 1000`

如果用户使用“最近一周”“上个月”等自然语言，需要先换算成绝对日期再传给脚本。

## 高级功能

### 时间范围解析

支持多种表达：

- 中文：最近一周、上个月、今年
- 英文：last week、last month、this year
- 绝对时间：2026-06-01~2026-06-30
- 相对天数：last 7 days、last 30 days

脚本最终使用 `--since YYYY-MM-DD --until YYYY-MM-DD`。

### 联系人名称匹配

1. 首先在会话名中搜索
2. 如未找到，在参与者/发送者中搜索
3. 如有多个匹配，请用户明确
4. 支持 Telegram bridge 文本格式，如 `张三:\n消息内容`

### 分页策略

对于大数据集：

1. 从 `--limit 50` 开始
2. 如用户需要更多，增加 limit
3. 如数据集非常大，建议导出 CSV/XLSX 或生成 HTML 报告

## 隐私和安全

- Telegram session 文件等同登录凭证，不能上传或分享
- 默认只读分析，不删除、不发送、不转发消息
- 对私人关系、敏感身份、健康、财务等内容只做文本内证据支持的温和分析
- 群聊分析要避免暴露无关成员的隐私，报告中可使用昵称或脱敏 ID

## 可视化功能

当用户请求生成可视化页面时，根据触发关键词选择对应功能。每个功能都读取 Telegram 消息、生成统计和洞察输入，并保存为独立 HTML。

1. **智能摘要生成** - 触发词：总结聊天记录、生成摘要、智能总结
   - 详见 [references/01-smart-summary.md](references/01-smart-summary.md)

2. **待办事项提取** - 触发词：提取待办、找出任务、待办事项
   - 详见 [references/02-todo-extraction.md](references/02-todo-extraction.md)

3. **聊天活跃度热力图** - 触发词：活跃度热力图、聊天时间分布
   - 详见 [references/03-activity-heatmap.md](references/03-activity-heatmap.md)

4. **互动趋势分析** - 触发词：趋势分析、互动趋势
   - 详见 [references/04-trend-analysis.md](references/04-trend-analysis.md)

5. **智能周报月报** - 触发词：生成周报、生成月报
   - 详见 [references/05-weekly-monthly-report.md](references/05-weekly-monthly-report.md)

6. **数据仪表板** - 触发词：生成仪表板、数据总览
   - 详见 [references/06-dashboard.md](references/06-dashboard.md)

7. **智能对话摘要** - 触发词：对话摘要、分类摘要、对话分析
   - 详见 [references/07-conversation-summary.md](references/07-conversation-summary.md)

8. **客户关系健康度** - 触发词：客户健康度、CRM 仪表板、客户跟进
   - 详见 [references/08-customer-health.md](references/08-customer-health.md)

### 设计系统

所有 HTML 页面遵循统一设计系统，详见 [references/design-system.md](references/design-system.md)。

## WeTrace 能力映射

| WeTrace 能力 | Telegram Trace 对应 |
| --- | --- |
| 会话查询 | `chats` / `messages --chat` |
| 消息搜索 | `search --keyword` |
| 联系人/群聊分析 | Telegram 私聊、群组、频道按 chat 统一处理 |
| 活跃度统计 | `stats` / `report --type heatmap` |
| 趋势分析 | `report --type trend` |
| 周报月报 | `report --type period` |
| 数据仪表板 | `report --type dashboard` |
| 对话摘要 | `report --type summary` / `conversation` |
| 待办提取 | `report --type todos` |
| 客户健康度 | `report --type health` |
| 数据导出 | `export --format html/pdf/docx/csv/xlsx/json/jsonl/txt` |

## 输出原则

- 先给事实统计，再给可解释的洞察
- 明确数据来源、时间范围、消息数量和样本限制
- 区分“消息内容显示的事实”和“AI 推断”
- 生成 HTML 时保存到 `~/telegram-trace-exports/` 或用户指定目录

## 🐍 Python 脚本工具

### 快速使用

脚本位置：`scripts/telegram_trace.py`

#### 安装依赖

离线 JSON 分析只需要 Python 标准库。XLSX 导出需要 `openpyxl`；Telethon 拉取需要 `telethon`。

```bash
python -m pip install openpyxl telethon
```

### AI 配置

默认 `--ai-provider auto`：如果存在 `OPENAI_API_KEY`，尝试调用 OpenAI-compatible Chat Completions；失败时回退到本地启发式分析。

可选模式：

- `--ai-provider local`：只使用本地启发式分析
- `--ai-provider auto`：优先外部 AI，失败回退本地
- `--ai-provider openai`：必须使用外部 AI，失败则报错

环境变量：

- `OPENAI_API_KEY`
- `OPENAI_MODEL`，默认 `gpt-4.1-mini`
- `OPENAI_BASE_URL`，默认 `https://api.openai.com/v1/chat/completions`

#### 常用命令

```bash
python scripts/telegram_trace.py sessions --input result.json
python scripts/telegram_trace.py messages --input result.json --chat "跟单联络" --limit 50
python scripts/telegram_trace.py search --input result.json --keyword "加急"
python scripts/telegram_trace.py analysis daily --input result.json
python scripts/telegram_trace.py export --format xlsx --input result.json --output messages.xlsx
```

### 在代码中使用

可以直接 import `scripts/telegram_trace.py` 中的 `load_messages`、`filter_messages` 和 `build_stats` 做二次分析。
