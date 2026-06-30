# 待办事项提取

## 触发关键词

- 提取待办
- 找出任务
- 待办事项
- extract todos
- 任务清单

## 功能描述

从 Telegram 聊天中识别任务、截止时间、负责人线索和来源消息，生成可勾选的 HTML 任务清单。

## CLI

```bash
python scripts/telegram_trace.py report \
  --type todos \
  --input /path/to/result.json \
  --chat "项目组" \
  --output ~/telegram-trace-exports/todos.html
```

## 输出内容

- 总任务数
- 高优先级任务
- 有截止时间的任务
- 任务正文、负责人线索、截止时间、优先级、来源消息

## 注意

脚本内置规则用于第一轮筛选；正式交付时应让 AI 根据上下文复核任务是否真实存在。

