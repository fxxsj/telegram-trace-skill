# 智能周报月报

## 触发关键词

- 生成周报
- 生成月报
- weekly report
- monthly report
- 周报
- 月报

## 功能描述

基于 Telegram 聊天记录生成周期报告。通过 `--since` 和 `--until` 控制周报、月报或任意周期。

## CLI

```bash
python scripts/telegram_trace.py report \
  --type period \
  --input /path/to/result.json \
  --since 2026-06-01 \
  --until 2026-06-30 \
  --output ~/telegram-trace-exports/monthly.html
```

## 输出内容

- 周期内消息总量
- 日均消息
- 峰值日
- 周期趋势图
- Top 会话

