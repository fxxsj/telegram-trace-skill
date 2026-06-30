# 客户关系健康度

## 触发关键词

- 客户健康度
- CRM 仪表板
- customer health
- 客户关系分析
- 客户跟进

## 功能描述

把 Telegram 私聊或业务群当作客户会话，基于最近联系时间、近期互动密度和消息数量计算健康度评分。

## CLI

```bash
python scripts/telegram_trace.py report \
  --type health \
  --input /path/to/result.json \
  --output ~/telegram-trace-exports/customer-health.html
```

## 输出内容

- 健康、关注、紧急三类数量
- 每个会话的健康分
- 未联系天数
- 消息总数
- 最近消息预览

## 评分说明

本地评分是启发式算法。若用于真实 CRM，应结合客户等级、成交阶段、手工标签和 AI 情感分析复核。

