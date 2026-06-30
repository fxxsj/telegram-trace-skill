# Telegram Trace CLI/API 参考

Telegram Trace 不是常驻 HTTP 服务，而是本地 CLI。它在功能层对应 WeTrace 的会话、消息、搜索、分析和导出能力。

## 数据命令

```bash
python scripts/telegram_trace.py inspect --input result.json
python scripts/telegram_trace.py sessions --input result.json --limit 50
python scripts/telegram_trace.py chats --input result.json --limit 50
python scripts/telegram_trace.py chatrooms --input result.json --limit 50
python scripts/telegram_trace.py chatroom --input result.json --chat "会话名"
python scripts/telegram_trace.py messages --input result.json --chat "会话名" --limit 100
python scripts/telegram_trace.py contacts --input result.json --limit 50
python scripts/telegram_trace.py contact --input result.json --contact "张三"
python scripts/telegram_trace.py need-contact --input result.json --days 7
python scripts/telegram_trace.py search --input result.json --keyword "关键词"
python scripts/telegram_trace.py search-context --input result.json --keyword "关键词" --before 10 --after 10
python scripts/telegram_trace.py stats --input result.json --chat "会话名"
python scripts/telegram_trace.py dashboard --input result.json
python scripts/telegram_trace.py export --format csv --input result.json --output messages.csv
```

Telegram 映射说明：

- `sessions` / `chats`：Telegram 私聊、群组、频道统一视为会话
- `chatrooms`：为对齐 WeTrace 命令，等价于会话列表
- `contacts`：Telegram 导出中可见的参与者/发送者
- `need-contact`：按会话最近活跃时间判断需要跟进的会话

## 分析命令

```bash
python scripts/telegram_trace.py analysis hourly --input result.json
python scripts/telegram_trace.py analysis daily --input result.json
python scripts/telegram_trace.py analysis weekday --input result.json
python scripts/telegram_trace.py analysis monthly --input result.json
python scripts/telegram_trace.py analysis message-types --input result.json
python scripts/telegram_trace.py analysis top-contacts --input result.json --limit 10
```

## AI 命令

```bash
python scripts/telegram_trace.py ai --input result.json --task summary --ai-provider local
python scripts/telegram_trace.py ai --input result.json --task todos --ai-provider auto
python scripts/telegram_trace.py ai --input result.json --task conversation --ai-provider auto
python scripts/telegram_trace.py ai --input result.json --task customer-health --ai-provider auto
python scripts/telegram_trace.py ai --input result.json --task sentiment --ai-provider auto
```

Provider：

- `local`：本地启发式分析
- `auto`：优先 OpenAI-compatible API，失败回退本地
- `openai`：必须使用 OpenAI-compatible API

环境变量：

- `OPENAI_API_KEY`
- `OPENAI_MODEL`
- `OPENAI_BASE_URL`

## 报告命令

```bash
python scripts/telegram_trace.py report --type summary --input result.json --output summary.html
python scripts/telegram_trace.py report --type todos --input result.json --output todos.html
python scripts/telegram_trace.py report --type heatmap --input result.json --output heatmap.html
python scripts/telegram_trace.py report --type trend --input result.json --output trend.html
python scripts/telegram_trace.py report --type period --input result.json --output period.html
python scripts/telegram_trace.py report --type dashboard --input result.json --output dashboard.html
python scripts/telegram_trace.py report --type conversation --input result.json --output conversation.html
python scripts/telegram_trace.py report --type health --input result.json --output health.html
```

报告支持 `--ai-provider local|auto|openai`。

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

`export-csv` 仍保留为兼容旧命令的快捷方式。

## Telethon

```bash
python scripts/telegram_trace.py fetch \
  --api-id 123456 \
  --api-hash your_api_hash \
  --dialog "Saved Messages" \
  --limit 1000 \
  --output saved_messages.json
```

## 通用过滤

- `--chat`：会话名片段或会话 ID
- `--since`：开始日期，如 `2026-01-01`
- `--until`：结束日期，如 `2026-06-30`
- `--limit`：部分命令支持限制输出数量
