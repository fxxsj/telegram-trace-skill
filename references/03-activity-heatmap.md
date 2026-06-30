# 聊天活跃度热力图

## 触发关键词

- 活跃度热力图
- 聊天时间分布
- activity heatmap
- 时间热力图
- 活跃时段分析

## 功能描述

生成 24x7 Telegram 活跃度热力图，展示一周内每个小时的消息密度。

## CLI

```bash
python scripts/telegram_trace.py report \
  --type heatmap \
  --input /path/to/result.json \
  --chat "产品群" \
  --output ~/telegram-trace-exports/heatmap.html
```

## 输出内容

- 24x7 热力矩阵
- 最活跃时段排行
- 消息总量和峰值

