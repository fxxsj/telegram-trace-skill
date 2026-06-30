# Telegram Trace Skill - Telegram 聊天记录分析助手

<div align="center">

![Telegram Trace](https://img.shields.io/badge/Telegram-聊天分析-26A5E4)
![Codex](https://img.shields.io/badge/Codex-AI%20Skill-blue)
![License](https://img.shields.io/badge/license-MIT-green)

**为 Codex 提供强大的 Telegram 聊天记录分析能力**

[功能特性](#-功能特性) • [快速开始](#-快速开始) • [使用示例](#-使用示例) • [可视化功能](#-可视化功能) • [文档](#-文档)

</div>

---

## 📖 简介

Telegram Trace Skill 是一个专为 Codex 设计的技能包，让 AI 助手能够查询、分析和可视化 Telegram 聊天记录。通过自然语言交互，轻松完成复杂的数据分析任务，并生成精美的可视化报告。

> **⚠️ 重要提示**
> - 本 Skill 支持两种数据来源：Telegram Desktop 导出的 `result.json`，或通过 Telethon 拉取的聊天记录
> - 离线分析不需要登录 Telegram，只需要本地 JSON 导出
> - Telethon 在线拉取需要 `api_id`、`api_hash` 和本地 session 文件
> - 本 Skill 默认只读分析，不删除、不发送、不转发消息

### 核心能力

- 🔍 **智能查询**：通过自然语言查询聊天记录、联系人、群组、频道
- 📊 **数据分析**：分析聊天模式、活跃度趋势、关系动态
- 🎨 **可视化报告**：生成 8 种精美的 HTML 可视化页面
- 💾 **多格式导出**：支持 HTML、PDF、DOCX、CSV、XLSX、JSON、JSONL、TXT 等格式
- 🤖 **AI 洞察**：统一 AI 层提供智能总结、待办提取、情感/话题分析、客户健康度建议
- 📈 **客户管理**：CRM 健康度分析、跟进提醒、客户互动趋势

---

## ✨ 功能特性

### 基础功能

| 功能 | 描述 | 触发词示例 |
|------|------|-----------|
| 📝 查询消息 | 查看与特定联系人、群组或频道的聊天记录 | "查看我和 Alice 最近一个月的 Telegram 聊天" |
| 🔎 搜索消息 | 通过关键词搜索跨会话消息 | "搜索包含'项目'的 Telegram 消息" |
| 📊 数据统计 | 分析聊天频率、活跃时段、发送者排行 | "统计 Telegram 最活跃的时间段" |
| 💾 导出数据 | 导出多种格式的聊天记录 | "导出 Telegram 聊天记录为 PDF" |
| 💡 智能洞察 | 综合分析并提供建议 | "总结我的 Telegram 社交情况" |

### 可视化功能（8 种）

| 功能 | 描述 | 触发词 |
|------|------|--------|
| 🤖 智能摘要 | AI 总结聊天记录 | "总结 Telegram 聊天记录" |
| ✅ 待办提取 | 自动提取任务清单 | "从 Telegram 提取待办事项" |
| 🔥 活跃度热力图 | 24×7 时间分布热力图 | "生成 Telegram 活跃度热力图" |
| 📈 趋势分析 | 多层级时间趋势图 | "分析 Telegram 互动趋势" |
| 📋 周报月报 | 自动生成周报/月报 | "生成 Telegram 本周周报" |
| 📊 数据仪表板 | 综合数据可视化面板 | "生成 Telegram 数据仪表板" |
| 💬 对话摘要 | 智能分类对话内容 | "生成 Telegram 对话摘要" |
| 💼 客户健康度 | CRM 关系健康度分析 | "分析 Telegram 客户健康度" |

---

## 🚀 快速开始

### 系统要求

- **操作系统**：macOS / Windows / Linux
- **Python**：Python 3.10+
- **离线数据源**：Telegram Desktop `Machine-readable JSON` 导出
- **在线数据源**：Telethon（可选）

### 前置要求

1. **Telegram Desktop 导出**（推荐起步）
   ```text
   Settings -> Advanced -> Export Telegram data -> Machine-readable JSON
   ```
   导出后获得 `result.json`。

2. **Codex**：已安装 Codex，并把本目录放到 `~/.codex/skills/telegram-trace`

3. **Telethon 在线拉取**（可选）
   ```bash
   python -m pip install telethon
   ```
   并在 https://my.telegram.org/apps 获取 `api_id` 和 `api_hash`。

### 安装步骤

#### 从本地源码安装

```bash
mkdir -p ~/.codex/skills/telegram-trace
rsync -a telegram-trace-skill/ ~/.codex/skills/telegram-trace/
chmod +x ~/.codex/skills/telegram-trace/scripts/telegram_trace.py
```

安装后重启 Codex，让新 skill 进入技能列表。

### 验证安装

在 Codex 中输入：

```text
分析我的 Telegram 聊天记录
```

或者直接运行脚本：

```bash
python ~/.codex/skills/telegram-trace/scripts/telegram_trace.py inspect --input /path/to/result.json
```

如果 skill 正常工作，Codex 会要求你提供 Telegram 导出的 `result.json`，或引导你用 Telethon 拉取数据。

---

## 💡 使用示例

### 示例 1：查询聊天记录

**用户输入：**
```text
查看我和 Alice 最近一个月的 Telegram 聊天
```

**Codex 响应：**
```text
正在读取 Telegram 数据...
✓ 已获取 156 条消息
✓ 时间范围：2026-06-01 至 2026-06-30

## 查询结果：与 Alice 的 Telegram 聊天记录

**消息总数：** 156 条
**活跃天数：** 28 天
**日均消息：** 5.6 条

### 最近消息
1. [2026-06-30 14:23] Alice: 明天见
2. [2026-06-30 10:15] 我: 好的，明天下午2点
...
```

### 示例 2：生成可视化报告

**用户输入：**
```text
生成我和 Alice 的 Telegram 聊天活跃度热力图
```

**Codex 响应：**
```text
正在分析 Telegram 数据...
✓ 已分析 1,234 条消息
✓ 覆盖 31 天

正在生成热力图...
✓ 24×7 热力图生成完成

---

✅ 热力图已生成！

🌟 最活跃时段：周三 14:00（89 条消息）

💡 洞察：工作日上午和下午是较高频沟通时间

📄 查看完整热力图：
~/telegram-trace-exports/heatmap_alice_20260630.html
```

### 示例 3：智能待办提取

**用户输入：**
```text
提取 Telegram 项目组最近的待办事项
```

**Codex 响应：**
```text
正在分析聊天记录...
✓ 已分析 256 条消息
✓ 提取到 12 个待办事项

---

✅ 待办事项提取完成！

📊 统计：12 个任务（3 个高优先级，8 个有截止日期）

🔥 高优先级任务预览：
1. 完成项目文档 - ⏰ 2026-06-30
2. 提交季度报告 - ⏰ 2026-07-05
3. 修复线上 Bug - 🚨 紧急

📄 完整清单：~/telegram-trace-exports/todos_project_20260630.html
```

---

## 🎨 可视化功能

所有生成的 HTML 页面都具有以下特点：

- ✅ **独立运行**：无需服务器，双击即可在浏览器打开
- ✅ **响应式设计**：适配桌面、平板、手机
- ✅ **现代化样式**：统一卡片、指标、表格和图表样式
- ✅ **交互式图表**：使用 Chart.js 实现数据可视化
- ✅ **统一设计系统**：一致的颜色、组件、布局
- ✅ **易于分享**：可直接发送给他人查看

### 1. 智能摘要生成

将聊天记录转换为简洁的智能摘要输入页，包含统计、关键要点和发送者排行。

**触发词：** 总结聊天记录、生成摘要、智能总结

**示例输出：**
- 📊 消息总数、活跃天数、日均消息
- 🤖 AI 智能总结输入
- 💡 关键要点列表
- 👥 发送者排行

### 2. 待办事项提取

自动从聊天记录中提取待办事项，生成结构化的任务清单。

**触发词：** 提取待办、找出任务、待办事项

**示例输出：**
- 🔥 高优先级任务
- ⚡ 中优先级任务
- ⏰ 截止日期和负责人线索
- ✅ 可交互的复选框
- 📌 来源消息

### 3. 聊天活跃度热力图

生成 24×7 活跃度热力图，直观展示最佳沟通时间。

**触发词：** 活跃度热力图、聊天时间分布

**示例输出：**
- 🔥 24×7 热力图矩阵
- 🌟 最活跃时段排名
- 📊 活跃度统计
- 💡 沟通建议输入

### 4. 互动趋势分析

生成时间趋势图，展示聊天活跃度变化。

**触发词：** 趋势分析、互动趋势

**示例输出：**
- 📈 每日趋势图
- 📊 峰值、平均值、增长率
- 💡 趋势洞察和建议

### 5. 智能周报月报

自动生成周报或月报，包含数据统计、趋势分析和 Top 会话。

**触发词：** 生成周报、生成月报

**示例输出：**
- 📊 核心数据统计
- 🤖 AI 智能总结输入
- 📈 消息趋势图
- 👥 Top 10 会话排名
- 💡 关键洞察

### 6. 数据仪表板

生成交互式数据仪表板，集成多个可视化组件。

**触发词：** 生成仪表板、数据总览

**示例输出：**
- 📊 核心指标卡片（消息总数、会话数、参与者、日均消息）
- 🍩 消息类型分布
- 📊 每小时活跃度
- 👥 Top 会话排名
- 💡 快速洞察面板

### 7. 智能对话摘要

对聊天记录进行智能分类和总结，自动提取关键信息。

**触发词：** 对话摘要、智能总结、分类摘要

**示例输出：**
- 💼 工作讨论分类
- 🏠 日常闲聊分类
- ⚡ 重要决策记录
- ✅ 待办事项清单
- 📌 关键信息提取输入

### 8. 客户关系健康度

生成客户关系健康度仪表板，帮助管理客户关系。

**触发词：** 客户健康度、CRM 仪表板

**示例输出：**
- 💚 健康客户列表
- 💛 需要关注客户
- ❤️ 紧急跟进客户
- 📊 健康度评分算法（0-100）
- 💬 跟进建议输入
- ⏰ 未联系天数

---

## 📚 文档

### 核心文档

- **[SKILL.md](SKILL.md)** - Skill 主文档，包含核心工作流程
- **[CLI/API 文档](references/api.md)** - Telegram Trace CLI 完整参考
- **[设计系统](references/design-system.md)** - HTML 页面设计规范
- **[分析提示](references/analysis-prompts.md)** - AI 分析模板

### 可视化功能文档

- [智能摘要生成](references/01-smart-summary.md)
- [待办事项提取](references/02-todo-extraction.md)
- [活跃度热力图](references/03-activity-heatmap.md)
- [互动趋势分析](references/04-trend-analysis.md)
- [智能周报月报](references/05-weekly-monthly-report.md)
- [数据仪表板](references/06-dashboard.md)
- [智能对话摘要](references/07-conversation-summary.md)
- [客户关系健康度](references/08-customer-health.md)

---

## 🔧 高级配置

### Telegram Desktop 导出路径

默认需要用户提供 `result.json`。可以指定任意本地路径：

```bash
python scripts/telegram_trace.py inspect --input ~/Downloads/Telegram/result.json
```

### Telethon Session

默认 session 名称为 `.telegram-trace`，可自定义：

```bash
python scripts/telegram_trace.py fetch \
  --api-id 123456 \
  --api-hash your_api_hash \
  --dialog "Saved Messages" \
  --session ~/.telegram-trace/main \
  --output saved_messages.json
```

### 自定义导出目录

默认建议导出目录为 `~/telegram-trace-exports/`，可以指定其他目录：

```bash
python scripts/telegram_trace.py report \
  --type dashboard \
  --input result.json \
  --output ~/Documents/telegram-reports/dashboard.html
```

### 多格式导出

```bash
python scripts/telegram_trace.py export --format html --input result.json --output chat.html
python scripts/telegram_trace.py export --format pdf --input result.json --output chat.pdf
python scripts/telegram_trace.py export --format docx --input result.json --output chat.docx
python scripts/telegram_trace.py export --format csv --input result.json --output chat.csv
python scripts/telegram_trace.py export --format xlsx --input result.json --output chat.xlsx
python scripts/telegram_trace.py export --format json --input result.json --output chat.json
python scripts/telegram_trace.py export --format jsonl --input result.json --output chat.jsonl
python scripts/telegram_trace.py export --format txt --input result.json --output chat.txt
```

### AI 分析

```bash
python scripts/telegram_trace.py ai --input result.json --task summary --ai-provider local
python scripts/telegram_trace.py ai --input result.json --task todos --ai-provider auto
python scripts/telegram_trace.py report --type summary --input result.json --ai-provider auto --output summary.html
```

AI provider：

- `local`：本地启发式分析，不需要网络和 API Key
- `auto`：有 `OPENAI_API_KEY` 时尝试外部 AI，失败回退本地
- `openai`：必须使用 OpenAI-compatible API，失败则报错

环境变量：

```bash
export OPENAI_API_KEY=...
export OPENAI_MODEL=gpt-4.1-mini
export OPENAI_BASE_URL=https://api.openai.com/v1/chat/completions
```

### 时间范围格式

脚本参数使用绝对日期：

- `--since 2026-06-01`
- `--until 2026-06-30`

用户可以在自然语言中说“最近一周”“上个月”“今年”，Codex 会先换算成绝对日期再调用脚本。

---

## 🛠️ 故障排除

### 问题 1：找不到 Telegram 导出文件

**症状：** 脚本提示 `No such file or directory`

**解决方案：**
1. 确认 Telegram Desktop 已选择 `Machine-readable JSON`
2. 确认传入的是 `result.json` 的完整路径
3. 路径有空格时用引号包裹

### 问题 2：找不到联系人或会话

**症状：** 没有匹配到指定会话

**解决方案：**
1. 先列出所有会话：`python scripts/telegram_trace.py chats --input result.json`
2. 使用会话名的一部分作为 `--chat`
3. 群组、频道、私聊统一按 chat 名称搜索

### 问题 3：Telethon 无法登录

**症状：** 验证码、手机号、二步验证或 API 信息报错

**解决方案：**
1. 确认 `api_id` 是数字
2. 确认 `api_hash` 来自 https://my.telegram.org/apps
3. 第一次登录时按提示输入手机号和验证码
4. 妥善保存 session 文件，不要上传或分享

### 问题 4：生成的 HTML 页面无法打开

**症状：** 双击 HTML 文件无反应或图表不显示

**解决方案：**
1. 右键点击文件，选择浏览器打开
2. 检查文件是否完整生成
3. Chart.js 来自 CDN，离线环境可能无法加载交互图表

### 问题 5：XLSX 导出失败

**症状：** 提示缺少 `openpyxl`

**解决方案：**
```bash
python -m pip install openpyxl
```

---

## 🤝 贡献指南

欢迎贡献代码、报告问题或提出建议。

### 报告问题

如果你发现了 bug 或有功能建议，请提供：

1. 使用的数据来源：Telegram Desktop JSON 或 Telethon
2. 执行的命令
3. 报错信息或生成结果截图
4. 可复现的最小样例（注意脱敏）

### 贡献代码

1. Fork 或复制本 skill 目录
2. 创建你的特性分支
3. 提交你的更改
4. 更新相关文档
5. 用样例数据测试所有受影响命令

### 开发指南

- 遵循现有代码风格和文档格式
- 确保所有文档都是中文
- 测试你的更改
- 不要提交真实 Telegram session 或聊天记录

---

## 📄 许可证

本项目采用 MIT 许可证。

---

## 🙏 致谢

- [Codex](https://openai.com/codex) - AI 编程助手
- [Telethon](https://docs.telethon.dev/) - Telegram MTProto 客户端库
- [Telegram Desktop](https://desktop.telegram.org/) - Telegram 官方桌面客户端
- [Chart.js](https://www.chartjs.org/) - 图表库
- [Wetrace Skill](https://github.com/afumu/wetrace-skill) - 原始微信聊天分析 skill 参考
