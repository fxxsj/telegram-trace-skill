# 智能摘要生成

## 触发关键词

- 总结聊天记录
- 生成摘要
- 智能总结
- summarize chat
- 聊天总结

## 功能描述

将指定 Telegram 私聊、群组或频道的消息转换为摘要输入页和统计页。脚本会先完成本地统计、高频词和样本整理；需要自然语言深度总结时，再把样本交给 AI 生成最终摘要。

## 数据来源

- Telegram Desktop `result.json`
- Telethon `fetch` 命令导出的 JSON

## CLI

```bash
python scripts/telegram_trace.py report \
  --type summary \
  --input /path/to/result.json \
  --chat "产品群" \
  --since 2026-01-01 \
  --output ~/telegram-trace-exports/summary.html
```

## 输出内容

- 时间范围
- 消息总数、参与者、活跃天数、日均消息
- 高频关键词
- 发送者排行
- 可用于 AI 摘要的结构化输入

