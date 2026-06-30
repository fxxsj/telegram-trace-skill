# 智能对话摘要

## 触发关键词

- 对话摘要
- 智能总结
- conversation summary
- 分类摘要
- 对话分析

## 功能描述

对 Telegram 消息做本地初步分类，分成工作讨论、重要决策、待办事项和日常闲聊，再生成分类摘要页面。

## CLI

```bash
python scripts/telegram_trace.py report \
  --type conversation \
  --input /path/to/result.json \
  --chat "产品群" \
  --output ~/telegram-trace-exports/conversation.html
```

## 输出内容

- 四类消息数量
- 每类代表性消息
- 发送者与日期线索
- 可供 AI 深度摘要的分类输入

