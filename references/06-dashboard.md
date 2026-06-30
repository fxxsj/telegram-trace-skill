# 数据仪表板

## 触发关键词

- 生成仪表板
- 数据总览
- dashboard
- 数据面板
- 总览仪表板

## 功能描述

生成 Telegram 数据总览仪表板，适合全量聊天记录或单个会话。

## CLI

```bash
python scripts/telegram_trace.py report \
  --type dashboard \
  --input /path/to/result.json \
  --output ~/telegram-trace-exports/dashboard.html
```

## 输出内容

- 消息总数、会话数、参与者、日均消息
- 最近 60 天趋势
- 小时活跃度
- Top 会话
- 消息类型分布

