# Telegram Trace CLI 使用说明

`telegram_trace.py` 是 Telegram Trace Skill 的命令行工具。它对应 WeTrace 的 API 客户端脚本，但数据来源换成 Telegram Desktop JSON 或 Telethon 拉取结果。

## 快速使用

```bash
python scripts/telegram_trace.py inspect --input result.json
python scripts/telegram_trace.py sessions --input result.json --limit 20
python scripts/telegram_trace.py messages --input result.json --chat "产品群" --limit 50
python scripts/telegram_trace.py search --input result.json --keyword "项目" --limit 30
python scripts/telegram_trace.py dashboard --input result.json
```

## 会话管理

```bash
python scripts/telegram_trace.py sessions --input result.json
python scripts/telegram_trace.py chatrooms --input result.json
python scripts/telegram_trace.py chatroom --input result.json --chat "跟单联络"
```

说明：Telegram 私聊、群组、频道统一按 chat/session 处理；`chatrooms` 是为了对齐 WeTrace 命令。

## 消息查询

```bash
python scripts/telegram_trace.py messages --input result.json --chat "跟单联络" --limit 100
python scripts/telegram_trace.py messages --input result.json --since 2026-06-01 --until 2026-06-30
```

## 联系人/参与者

```bash
python scripts/telegram_trace.py contacts --input result.json
python scripts/telegram_trace.py contact --input result.json --contact "张磊"
python scripts/telegram_trace.py need-contact --input result.json --days 7
```

说明：Telegram Desktop 单聊导出可能没有完整通讯录，因此 `contacts` 表示聊天参与者/发送者。

## 搜索

```bash
python scripts/telegram_trace.py search --input result.json --keyword "加急"
python scripts/telegram_trace.py search-context --input result.json --keyword "加急" --before 5 --after 5
```

## 数据分析

```bash
python scripts/telegram_trace.py analysis hourly --input result.json
python scripts/telegram_trace.py analysis daily --input result.json
python scripts/telegram_trace.py analysis weekday --input result.json
python scripts/telegram_trace.py analysis monthly --input result.json
python scripts/telegram_trace.py analysis message-types --input result.json
python scripts/telegram_trace.py analysis top-contacts --input result.json --limit 10
```

## 统一 AI 分析

```bash
python scripts/telegram_trace.py ai --input result.json --task summary --ai-provider local
python scripts/telegram_trace.py ai --input result.json --task todos --ai-provider auto
python scripts/telegram_trace.py ai --input result.json --task conversation --ai-provider auto
python scripts/telegram_trace.py ai --input result.json --task customer-health --ai-provider auto
```

`--ai-provider` 支持：

- `local`：本地启发式分析
- `auto`：有 `OPENAI_API_KEY` 时调用 OpenAI-compatible API，失败回退本地
- `openai`：必须调用 OpenAI-compatible API

可配置环境变量：

```bash
export OPENAI_API_KEY=...
export OPENAI_MODEL=gpt-4.1-mini
export OPENAI_BASE_URL=https://api.openai.com/v1/chat/completions
```

## 可视化报告

```bash
python scripts/telegram_trace.py report --type summary --input result.json --ai-provider auto --output summary.html
python scripts/telegram_trace.py report --type todos --input result.json --output todos.html
python scripts/telegram_trace.py report --type heatmap --input result.json --output heatmap.html
python scripts/telegram_trace.py report --type trend --input result.json --output trend.html
python scripts/telegram_trace.py report --type period --input result.json --output period.html
python scripts/telegram_trace.py report --type dashboard --input result.json --output dashboard.html
python scripts/telegram_trace.py report --type conversation --input result.json --output conversation.html
python scripts/telegram_trace.py report --type health --input result.json --output health.html
```

## 多格式导出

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

## Telethon 拉取

```bash
python scripts/telegram_trace.py fetch \
  --api-id 123456 \
  --api-hash your_api_hash \
  --dialog "Saved Messages" \
  --limit 1000 \
  --output saved_messages.json
```

首次运行会要求登录，并生成 Telethon session 文件。该文件等同登录凭证，不要上传或分享。
