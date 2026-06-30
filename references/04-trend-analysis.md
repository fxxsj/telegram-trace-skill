# 互动趋势分析

## 触发关键词

- 趋势分析
- 互动趋势
- trend analysis
- 消息趋势
- 活跃度趋势

## 功能描述

生成 Telegram 消息趋势图，展示指定时间范围内的每日变化、峰值、日均消息和增长率。

## CLI

```bash
python scripts/telegram_trace.py report \
  --type trend \
  --input /path/to/result.json \
  --chat "客户A" \
  --output ~/telegram-trace-exports/trend.html
```

## 输出内容

- 每日趋势图
- 峰值消息数与峰值日期
- 平均消息数
- 活跃天数
- 简单增长率

