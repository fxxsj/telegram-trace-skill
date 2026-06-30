#!/usr/bin/env python3
"""Telegram chat analysis helper.

Supports Telegram Desktop JSON exports and optional Telethon fetching.
Only uses the Python standard library unless the `fetch` command is used.
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable


@dataclass
class Message:
    chat_id: str
    chat_name: str
    msg_id: str
    date: dt.datetime | None
    sender: str
    text: str
    msg_type: str


AI_PROVIDER = "auto"


def parse_date(value: str | None) -> dt.datetime | None:
    if not value:
        return None
    value = value.replace("Z", "+00:00")
    try:
        return dt.datetime.fromisoformat(value)
    except ValueError:
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
            try:
                return dt.datetime.strptime(value, fmt)
            except ValueError:
                pass
    return None


def flatten_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        parts: list[str] = []
        for item in value:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                parts.append(str(item.get("text", "")))
        return "".join(parts)
    return str(value)


def split_bridge_sender(sender: str, text: str) -> tuple[str, str]:
    """Handle bridge-style exports where the real speaker is in `Name:\ntext`."""
    match = re.match(r"^([^:\n]{1,30}):\n([\s\S]*)$", text)
    if match and (not sender or sender in {"微信", "WeChat", "Telegram"}):
        return match.group(1).strip(), match.group(2).strip()
    return sender, text


def load_messages(path: str | Path) -> list[Message]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    chats: list[dict[str, Any]]
    if isinstance(data, dict) and isinstance(data.get("chats"), dict):
        chats = data["chats"].get("list", [])
    elif isinstance(data, dict) and isinstance(data.get("messages"), list):
        chats = [data]
    elif isinstance(data, list):
        chats = [{"name": "messages", "id": "messages", "messages": data}]
    else:
        raise SystemExit("Unsupported Telegram JSON shape. Expected Telegram Desktop result.json.")

    messages: list[Message] = []
    for chat in chats:
        chat_id = str(chat.get("id") or chat.get("name") or chat.get("title") or "unknown")
        chat_name = str(chat.get("name") or chat.get("title") or chat_id)
        for raw in chat.get("messages", []) or []:
            msg_type = str(raw.get("type", "message"))
            text = flatten_text(raw.get("text"))
            if not text and raw.get("file"):
                text = f"[file] {raw.get('file')}"
            if not text and raw.get("photo"):
                text = "[photo]"
            if not text and raw.get("media_type"):
                text = f"[{raw.get('media_type')}]"
            sender = str(raw.get("from") or raw.get("actor") or raw.get("from_id") or "")
            sender, text = split_bridge_sender(sender, text)
            messages.append(
                Message(
                    chat_id=chat_id,
                    chat_name=chat_name,
                    msg_id=str(raw.get("id", "")),
                    date=parse_date(raw.get("date")),
                    sender=sender,
                    text=text,
                    msg_type=msg_type,
                )
            )
    return messages


def filter_messages(
    messages: Iterable[Message],
    chat: str | None = None,
    since: str | None = None,
    until: str | None = None,
) -> list[Message]:
    since_dt = parse_date(since)
    until_dt = parse_date(until)
    chat_lc = chat.lower() if chat else None
    result: list[Message] = []
    for msg in messages:
        if chat_lc and chat_lc not in msg.chat_name.lower() and chat_lc != msg.chat_id.lower():
            continue
        if since_dt and msg.date and msg.date < since_dt:
            continue
        if until_dt and msg.date and msg.date > until_dt:
            continue
        result.append(msg)
    return result


def print_table(rows: list[list[Any]], headers: list[str]) -> None:
    all_rows = [headers] + [[str(cell) for cell in row] for row in rows]
    widths = [max(len(row[i]) for row in all_rows) for i in range(len(headers))]
    for idx, row in enumerate(all_rows):
        line = "  ".join(row[i].ljust(widths[i]) for i in range(len(headers)))
        print(line)
        if idx == 0:
            print("  ".join("-" * width for width in widths))


def cmd_inspect(args: argparse.Namespace) -> None:
    messages = load_messages(args.input)
    chats = Counter(m.chat_name for m in messages)
    dates = [m.date for m in messages if m.date]
    print(f"messages: {len(messages)}")
    print(f"chats: {len(chats)}")
    if dates:
        print(f"date_range: {min(dates).date()} ~ {max(dates).date()}")
    print("\ntop_chats:")
    for name, count in chats.most_common(20):
        print(f"- {name}: {count}")


def cmd_chats(args: argparse.Namespace) -> None:
    messages = load_messages(args.input)
    rows = []
    grouped: dict[str, list[Message]] = defaultdict(list)
    for msg in messages:
        grouped[msg.chat_name].append(msg)
    for name, items in sorted(grouped.items(), key=lambda kv: len(kv[1]), reverse=True)[: args.limit]:
        dates = [m.date for m in items if m.date]
        last = max(dates).strftime("%Y-%m-%d") if dates else ""
        rows.append([name, len(items), last])
    print_table(rows, ["chat", "messages", "last"])


def cmd_sessions(args: argparse.Namespace) -> None:
    cmd_chats(args)


def cmd_chatroom(args: argparse.Namespace) -> None:
    messages = filter_messages(load_messages(args.input), args.chat)
    if not messages:
        raise SystemExit("No chat matched.")
    stats = build_stats(messages)
    payload = {
        "name": messages[0].chat_name,
        "id": messages[0].chat_id,
        "message_count": len(messages),
        "date_start": stats["date_start"],
        "date_end": stats["date_end"],
        "top_senders": stats["top_senders"][:20],
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def cmd_contacts(args: argparse.Namespace) -> None:
    messages = filter_messages(load_messages(args.input), args.chat, args.since, args.until)
    grouped: dict[str, list[Message]] = defaultdict(list)
    for msg in messages:
        grouped[msg.sender or "(unknown)"].append(msg)
    rows = []
    for name, items in sorted(grouped.items(), key=lambda kv: len(kv[1]), reverse=True)[: args.limit]:
        dates = [m.date for m in items if m.date]
        last = max(dates).strftime("%Y-%m-%d") if dates else ""
        rows.append([name, len(items), last])
    print_table(rows, ["contact", "messages", "last"])


def cmd_contact(args: argparse.Namespace) -> None:
    messages = filter_messages(load_messages(args.input), args.chat, args.since, args.until)
    name_lc = args.contact.lower()
    items = [m for m in messages if name_lc in (m.sender or "").lower()]
    if not items:
        raise SystemExit("No contact matched.")
    dates = [m.date for m in items if m.date]
    payload = {
        "name": items[0].sender,
        "message_count": len(items),
        "date_start": min(dates).isoformat() if dates else None,
        "date_end": max(dates).isoformat() if dates else None,
        "chats": Counter(m.chat_name for m in items).most_common(),
        "recent_messages": [
            {
                "date": m.date.isoformat(sep=" ") if m.date else "",
                "chat": m.chat_name,
                "text": m.text[:240],
            }
            for m in items[-args.limit :]
        ],
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def cmd_need_contact(args: argparse.Namespace) -> None:
    messages = filter_messages(load_messages(args.input), args.chat, args.since, args.until)
    now = max((m.date for m in messages if m.date), default=dt.datetime.now())
    grouped: dict[str, list[Message]] = defaultdict(list)
    for msg in messages:
        grouped[msg.chat_name].append(msg)
    rows = []
    for name, items in grouped.items():
        dates = [m.date for m in items if m.date]
        if not dates:
            continue
        last = max(dates)
        days = (now - last).days
        if days >= args.days:
            rows.append([name, days, len(items), last.strftime("%Y-%m-%d")])
    rows.sort(key=lambda row: int(row[1]), reverse=True)
    print_table(rows[: args.limit], ["chat", "days_since_contact", "messages", "last"])


def cmd_messages(args: argparse.Namespace) -> None:
    messages = filter_messages(load_messages(args.input), args.chat, args.since, args.until)
    for msg in messages[-args.limit :]:
        date = msg.date.strftime("%Y-%m-%d %H:%M") if msg.date else ""
        print(f"[{date}] {msg.chat_name} | {msg.sender}: {msg.text}")


def cmd_search(args: argparse.Namespace) -> None:
    messages = filter_messages(load_messages(args.input), args.chat, args.since, args.until)
    pattern = re.compile(re.escape(args.keyword), re.IGNORECASE)
    hits = [m for m in messages if pattern.search(m.text)]
    for msg in hits[: args.limit]:
        date = msg.date.strftime("%Y-%m-%d %H:%M") if msg.date else ""
        snippet = pattern.sub(lambda m: f"**{m.group(0)}**", msg.text)
        print(f"[{date}] {msg.chat_name} | {msg.sender}: {snippet}")
    print(f"\nmatched: {len(hits)}")


def cmd_search_context(args: argparse.Namespace) -> None:
    messages = filter_messages(load_messages(args.input), args.chat, args.since, args.until)
    pattern = re.compile(re.escape(args.keyword), re.IGNORECASE)
    for idx, msg in enumerate(messages):
        if pattern.search(msg.text):
            start = max(0, idx - args.before)
            end = min(len(messages), idx + args.after + 1)
            for offset, item in enumerate(messages[start:end], start=start):
                mark = "=>" if offset == idx else "  "
                date = item.date.strftime("%Y-%m-%d %H:%M") if item.date else ""
                print(f"{mark} [{date}] {item.chat_name} | {item.sender}: {item.text}")
            return
    raise SystemExit("No match found.")


def build_stats(messages: list[Message]) -> dict[str, Any]:
    by_sender = Counter(m.sender or "(unknown)" for m in messages)
    by_type = Counter(m.msg_type for m in messages)
    by_hour = Counter(m.date.hour for m in messages if m.date)
    by_weekday = Counter(m.date.strftime("%A") for m in messages if m.date)
    by_day = Counter(m.date.strftime("%Y-%m-%d") for m in messages if m.date)
    dates = [m.date for m in messages if m.date]
    return {
        "message_count": len(messages),
        "date_start": min(dates).isoformat() if dates else None,
        "date_end": max(dates).isoformat() if dates else None,
        "top_senders": by_sender.most_common(20),
        "message_types": by_type.most_common(),
        "by_hour": {str(i): by_hour.get(i, 0) for i in range(24)},
        "by_weekday": dict(by_weekday),
        "by_day": dict(sorted(by_day.items())),
    }


def safe_pct(part: int, total: int) -> int:
    return round(part * 100 / total) if total else 0


def date_label(stats: dict[str, Any]) -> str:
    start = (stats.get("date_start") or "")[:10]
    end = (stats.get("date_end") or "")[:10]
    return f"{start} ~ {end}" if start or end else "unknown"


def chart_js_line(canvas_id: str, labels: list[str], values: list[int], label: str = "Messages") -> str:
    return f"""
new Chart(document.getElementById('{canvas_id}'), {{
  type: 'line',
  data: {{ labels: {json.dumps(labels, ensure_ascii=False)}, datasets: [{{
    label: {json.dumps(label, ensure_ascii=False)},
    data: {json.dumps(values)},
    borderColor: '#2563eb',
    backgroundColor: 'rgba(37,99,235,.12)',
    fill: true,
    tension: .25
  }}] }},
  options: {{ responsive: true, maintainAspectRatio: false, scales: {{ y: {{ beginAtZero: true, ticks: {{ precision: 0 }} }} }} }}
}});
"""


def page_shell(title: str, subtitle: str, body: str, scripts: str = "") -> str:
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <style>
    :root {{
      --background: 0 0% 100%;
      --foreground: 222.2 84% 4.9%;
      --card: 0 0% 100%;
      --primary: 222.2 47.4% 11.2%;
      --muted: 210 40% 96.1%;
      --muted-foreground: 215.4 16.3% 46.9%;
      --border: 214.3 31.8% 91.4%;
      --success: 142 76% 36%;
      --warning: 38 92% 50%;
      --destructive: 0 84.2% 60.2%;
      --green: #16a34a;
      --amber: #d97706;
      --red: #dc2626;
    }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; color:hsl(var(--foreground)); background:#f8fafc; letter-spacing:0; }}
    .container {{ max-width:1120px; margin:0 auto; padding:32px 16px 48px; }}
    h1 {{ margin:0; font-size:32px; line-height:1.15; font-weight:700; letter-spacing:0; }}
    h2 {{ margin:0 0 16px; font-size:20px; font-weight:600; }}
    h3 {{ margin:0 0 10px; font-size:16px; font-weight:600; }}
    .muted, .text-muted-foreground {{ color:hsl(var(--muted-foreground)); }}
    .card {{ background:hsl(var(--card)); border:1px solid hsl(var(--border)); border-radius:8px; padding:24px; box-shadow:0 1px 3px rgb(0 0 0 / .08); }}
    .badge {{ display:inline-flex; align-items:center; gap:6px; border-radius:9999px; padding:4px 10px; font-size:12px; font-weight:600; background:hsl(var(--muted)); color:hsl(var(--muted-foreground)); margin:0 6px 8px 0; }}
    .badge-primary {{ background:hsl(var(--primary)); color:white; }}
    .separator {{ height:1px; background:hsl(var(--border)); margin:24px 0; }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:16px; margin:20px 0; }}
    .two {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:16px; }}
    .stat-card {{ text-align:center; padding:24px; }}
    .stat-value, .metric {{ font-size:34px; line-height:1; font-weight:700; color:hsl(var(--primary)); }}
    .stat-label {{ margin-top:8px; font-size:14px; color:hsl(var(--muted-foreground)); }}
    table {{ width:100%; border-collapse:collapse; background:#fff; border:1px solid hsl(var(--border)); border-radius:8px; overflow:hidden; }}
    th,td {{ padding:10px 12px; border-bottom:1px solid #edf0f3; text-align:left; vertical-align:top; }}
    th {{ background:#fbfcfd; color:#56657a; font-size:13px; }}
    canvas {{ max-height:340px; }}
    .bar {{ height:8px; background:#eef2f7; border-radius:999px; overflow:hidden; }}
    .fill {{ height:100%; background:var(--blue); }}
    .todo-high {{ border-left:4px solid var(--red); }}
    .todo-medium {{ border-left:4px solid var(--amber); }}
    .todo-low {{ border-left:4px solid var(--green); }}
    .heat {{ display:grid; grid-template-columns:70px repeat(24, minmax(20px,1fr)); gap:4px; overflow-x:auto; }}
    .cell {{ min-width:20px; height:22px; border-radius:4px; background:#e5e7eb; }}
    @media (max-width: 640px) {{ h1 {{ font-size:26px; }} main, header {{ padding-left:16px; padding-right:16px; }} }}
  </style>
</head>
<body>
  <div class="container">
    <div class="flex flex-col gap-4 mb-8">
      <div>
        <h1>{html.escape(title)}</h1>
        <p class="text-muted-foreground mt-2">{html.escape(subtitle)}</p>
      </div>
    </div>
    <div class="separator"></div>
    {body}
    <div class="mt-12 text-center text-sm text-muted-foreground">由 Telegram Trace 生成</div>
  </div>
  <script>{scripts}</script>
</body>
</html>"""


def sample_texts(messages: list[Message], limit: int = 120) -> list[str]:
    return [m.text.strip() for m in messages if m.text.strip()][:limit]


def heuristic_key_points(messages: list[Message]) -> list[str]:
    texts = sample_texts(messages, 200)
    keywords = Counter()
    for text in texts:
        for word in re.findall(r"[\w\u4e00-\u9fff]{2,}", text.lower()):
            if word not in {"message", "photo", "file", "http", "https"}:
                keywords[word] += 1
    return [f"高频词：{word}（{count} 次）" for word, count in keywords.most_common(6)] or ["样本较少，建议扩大时间范围后再总结。"]


def messages_for_ai(messages: list[Message], limit: int = 180) -> list[dict[str, str]]:
    sample = messages[-limit:] if len(messages) > limit else messages
    return [
        {
            "date": msg.date.strftime("%Y-%m-%d %H:%M") if msg.date else "",
            "chat": msg.chat_name,
            "sender": msg.sender,
            "text": msg.text[:500],
        }
        for msg in sample
    ]


def local_ai_analysis(messages: list[Message], task: str) -> dict[str, Any]:
    stats = build_stats(messages)
    points = heuristic_key_points(messages)
    todos = extract_todos(messages)
    sentiment = "neutral"
    negative_hits = sum(1 for m in messages if re.search(r"(问题|坏|错|漏|投诉|不行|不能|急|催|修|重做)", m.text))
    positive_hits = sum(1 for m in messages if re.search(r"(好的|完成|搞好|可以|正常|谢谢|收到)", m.text))
    if negative_hits > positive_hits * 1.5 and negative_hits > 2:
        sentiment = "negative"
    elif positive_hits > negative_hits * 1.5 and positive_hits > 2:
        sentiment = "positive"
    return {
        "provider": "local",
        "task": task,
        "summary": f"共 {stats['message_count']} 条消息，覆盖 {date_label(stats)}。主要参与者为 "
        + "、".join(name for name, _ in stats["top_senders"][:5])
        + "。"
        + ("待办和催办较多，建议重点查看任务清单。" if todos else "未发现大量明确待办。"),
        "key_points": points,
        "sentiment": sentiment,
        "todos": todos,
        "insights": [
            {"title": "活跃时段", "description": "消息主要集中在高峰小时和工作日，请结合热力图安排沟通。"},
            {"title": "参与者", "description": "发送者排行可用于识别主要协调人和响应压力。"},
            {"title": "任务线索", "description": "待办提取为启发式结果，交付前建议人工复核。"},
        ],
    }


def call_openai_compatible(messages: list[Message], task: str) -> dict[str, Any] | None:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return None
    base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1/chat/completions")
    model = os.environ.get("OPENAI_MODEL", "gpt-4.1-mini")
    system = (
        "你是 Telegram 聊天记录分析助手。只根据给定消息分析，输出严格 JSON，字段包括 "
        "summary, key_points, sentiment, todos, insights。todos 是对象数组，字段 content, assignee, deadline, priority, source。"
    )
    payload = {
        "model": model,
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system},
            {
                "role": "user",
                "content": json.dumps(
                    {
                        "task": task,
                        "stats": build_stats(messages),
                        "messages": messages_for_ai(messages),
                    },
                    ensure_ascii=False,
                ),
            },
        ],
    }
    req = urllib.request.Request(
        base_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            data = json.loads(response.read().decode("utf-8"))
        content = data["choices"][0]["message"]["content"]
        parsed = json.loads(content)
        parsed["provider"] = "openai-compatible"
        parsed["task"] = task
        return parsed
    except (urllib.error.URLError, KeyError, json.JSONDecodeError, TimeoutError) as exc:
        sys.stderr.write(f"AI provider failed, falling back to local analysis: {exc}\n")
        return None


def ai_analysis(messages: list[Message], task: str) -> dict[str, Any]:
    if AI_PROVIDER in {"auto", "openai"}:
        result = call_openai_compatible(messages, task)
        if result:
            return result
        if AI_PROVIDER == "openai":
            raise SystemExit("AI provider failed and --ai-provider=openai was requested.")
    return local_ai_analysis(messages, task)


def html_list(items: list[Any]) -> str:
    if not items:
        return "<li class='text-muted-foreground'>暂无</li>"
    return "".join(f"<li class='flex items-start gap-2'><span>•</span><span>{html.escape(str(item))}</span></li>" for item in items)


def extract_todos(messages: list[Message]) -> list[dict[str, str]]:
    patterns = [
        r"(todo|to-do|待办|记得|需要|麻烦|请|deadline|ddl|截止|完成|提交|跟进|安排|确认)",
    ]
    todos: list[dict[str, str]] = []
    for msg in messages:
        text = msg.text.strip()
        if len(text) < 3:
            continue
        if any(re.search(p, text, re.IGNORECASE) for p in patterns):
            priority = "high" if re.search(r"(紧急|urgent|asap|马上|今天|高优先级)", text, re.IGNORECASE) else "medium"
            due_match = re.search(r"(\d{4}-\d{1,2}-\d{1,2}|周[一二三四五六日天]|今天|明天|月底|下周|this week|tomorrow|today)", text, re.IGNORECASE)
            todos.append(
                {
                    "content": text[:120],
                    "assignee": msg.sender or "unknown",
                    "deadline": due_match.group(0) if due_match else "",
                    "priority": priority,
                    "source": f"{msg.date.strftime('%Y-%m-%d %H:%M') if msg.date else ''} {msg.sender}",
                }
            )
    return todos[:80]


def report_summary(messages: list[Message], title: str) -> str:
    stats = build_stats(messages)
    ai = ai_analysis(messages, "summary")
    points = html_list([str(p) for p in ai.get("key_points", [])])
    sender_rows = "".join(f"<tr><td>{html.escape(s)}</td><td>{c}</td></tr>" for s, c in stats["top_senders"][:10])
    sentiment = str(ai.get("sentiment", "neutral"))
    body = f"""
<div><span class="badge">日期 {html.escape(date_label(stats))}</span><span class="badge">消息 {stats['message_count']}</span><span class="badge">活跃天数 {len(stats['by_day'])}</span><span class="badge">AI {html.escape(str(ai.get('provider', 'local')))}</span></div>
<section class="grid">
  <div class="card stat-card"><div class="stat-value">{stats['message_count']}</div><div class="stat-label">消息总数</div></div>
  <div class="card stat-card"><div class="stat-value">{len(stats['top_senders'])}</div><div class="stat-label">参与者</div></div>
  <div class="card stat-card"><div class="stat-value">{round(stats['message_count'] / max(1, len(stats['by_day'])), 1)}</div><div class="stat-label">日均消息</div></div>
  <div class="card stat-card"><div class="stat-value">{html.escape(sentiment)}</div><div class="stat-label">整体情感</div></div>
</section>
<section class="two">
  <div class="card"><h2>AI 智能总结</h2><p>{html.escape(str(ai.get('summary', '暂无摘要')))}</p></div>
  <div class="card"><h2>关键要点</h2><ul class="space-y-2">{points}</ul></div>
</section>
<section class="two" style="margin-top:20px">
  <div><h2>发送者排行</h2><table><tr><th>发送者</th><th>消息数</th></tr>{sender_rows}</table></div>
</section>
"""
    return page_shell(title, f"与 {messages[0].chat_name if messages else 'Telegram'} 的对话总结", body)


def report_todos(messages: list[Message], title: str) -> str:
    ai = ai_analysis(messages, "todos")
    todos = ai.get("todos") or extract_todos(messages)
    rows = "".join(
        f"<tr class='todo-{html.escape(str(t.get('priority', 'medium')))}'><td><input type='checkbox'></td><td>{html.escape(str(t.get('content', '')))}<div class='muted'>{html.escape(str(t.get('source', '')))}</div></td><td>{html.escape(str(t.get('assignee', '')))}</td><td>{html.escape(str(t.get('deadline', '')))}</td><td>{html.escape(str(t.get('priority', 'medium')))}</td></tr>"
        for t in todos
    )
    body = f"""
<div><span class="badge">提取任务 {len(todos)}</span><span class="badge">AI {html.escape(str(ai.get('provider', 'local')))}</span></div>
<section class="grid">
  <div class="card stat-card"><div class="stat-value">{len(todos)}</div><div class="stat-label">总任务数</div></div>
  <div class="card stat-card"><div class="stat-value">{sum(1 for t in todos if str(t.get('priority')) == 'high')}</div><div class="stat-label">高优先级</div></div>
  <div class="card stat-card"><div class="stat-value">{sum(1 for t in todos if t.get('deadline'))}</div><div class="stat-label">有截止日期</div></div>
</section>
<table><tr><th></th><th>任务</th><th>负责人线索</th><th>截止时间</th><th>优先级</th></tr>{rows}</table>
"""
    return page_shell(title, "从 Telegram 对话中提取任务、负责人、截止日期和来源消息", body)


def weekday_hour_matrix(messages: list[Message]) -> dict[tuple[int, int], int]:
    matrix: dict[tuple[int, int], int] = defaultdict(int)
    for msg in messages:
        if msg.date:
            matrix[(msg.date.weekday(), msg.date.hour)] += 1
    return matrix


def report_heatmap(messages: list[Message], title: str) -> str:
    matrix = weekday_hour_matrix(messages)
    max_count = max(matrix.values(), default=1)
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    cells = ["<div></div>"] + [f"<div class='muted'>{h}</div>" for h in range(24)]
    top = sorted(((count, day, hour) for (day, hour), count in matrix.items()), reverse=True)[:8]
    for day_idx, day in enumerate(days):
        cells.append(f"<div class='muted'>{day}</div>")
        for hour in range(24):
            count = matrix.get((day_idx, hour), 0)
            alpha = 0.08 + (count / max_count) * 0.82 if count else 0.08
            cells.append(f"<div class='cell' title='{day} {hour}:00 {count}' style='background:rgba(37,99,235,{alpha:.2f})'></div>")
    peak_rows = "".join(f"<tr><td>{days[d]} {h}:00</td><td>{c}</td></tr>" for c, d, h in top)
    body = f"""
<div><span class="badge">消息 {len(messages)}</span><span class="badge">峰值 {top[0][0] if top else 0}</span></div>
<section class="card"><h2>24x7 活跃度热力图</h2><div class="heat">{''.join(cells)}</div></section>
<section style="margin-top:20px"><h2>最活跃时段</h2><table><tr><th>时段</th><th>消息数</th></tr>{peak_rows}</table></section>
"""
    return page_shell(title, "24×7 时间分布热力图，颜色越深表示消息越多", body)


def report_trend(messages: list[Message], title: str) -> str:
    stats = build_stats(messages)
    days = list(stats["by_day"].items())
    labels = [d for d, _ in days]
    values = [c for _, c in days]
    peak_value = max(values, default=0)
    peak_date = labels[values.index(peak_value)] if values else ""
    growth = 0
    if len(values) > 1 and values[0]:
        growth = round((values[-1] - values[0]) * 100 / values[0])
    body = f"""
<div><span class="badge">日期 {html.escape(date_label(stats))}</span><span class="badge">增长率 {growth}%</span></div>
<section class="grid">
  <div class="card"><div class="muted">峰值消息</div><div class="metric">{peak_value}</div><div class="muted">{html.escape(peak_date)}</div></div>
  <div class="card"><div class="muted">日均消息</div><div class="metric">{round(sum(values) / max(1, len(values)), 1)}</div></div>
  <div class="card"><div class="muted">活跃天数</div><div class="metric">{len(values)}</div></div>
</section>
<section class="card"><h2>消息趋势</h2><canvas id="trend"></canvas></section>
"""
    return page_shell(title, "按日期展示 Telegram 互动趋势、峰值和增长变化", body, chart_js_line("trend", labels, values))


def report_period(messages: list[Message], title: str) -> str:
    stats = build_stats(messages)
    days = list(stats["by_day"].items())
    top_chats = Counter(m.chat_name for m in messages).most_common(10)
    rows = "".join(f"<tr><td>{html.escape(name)}</td><td>{count}</td><td>{safe_pct(count, len(messages))}%</td></tr>" for name, count in top_chats)
    labels = [d for d, _ in days]
    values = [c for _, c in days]
    body = f"""
<div><span class="badge">日期 {html.escape(date_label(stats))}</span><span class="badge">消息 {len(messages)}</span><span class="badge">活跃会话 {len(top_chats)}</span></div>
<section class="grid">
  <div class="card"><div class="muted">消息总数</div><div class="metric">{len(messages)}</div></div>
  <div class="card"><div class="muted">日均消息</div><div class="metric">{round(len(messages) / max(1, len(days)), 1)}</div></div>
  <div class="card"><div class="muted">峰值日</div><div class="metric">{max(values, default=0)}</div></div>
</section>
<section class="card"><h2>周期趋势</h2><canvas id="trend"></canvas></section>
<section style="margin-top:20px"><h2>Top 会话</h2><table><tr><th>会话</th><th>消息数</th><th>占比</th></tr>{rows}</table></section>
"""
    return page_shell(title, "周期报告，包含核心统计、趋势图和 Top 会话", body, chart_js_line("trend", labels, values))


def report_dashboard(messages: list[Message], title: str) -> str:
    stats = build_stats(messages)
    days = list(stats["by_day"].items())[-60:]
    top_chats = Counter(m.chat_name for m in messages).most_common(10)
    type_rows = "".join(f"<tr><td>{html.escape(t)}</td><td>{c}</td></tr>" for t, c in stats["message_types"])
    chat_rows = "".join(f"<tr><td>{html.escape(name)}</td><td>{count}</td></tr>" for name, count in top_chats)
    hour_labels = list(stats["by_hour"].keys())
    hour_values = list(stats["by_hour"].values())
    body = f"""
<div><span class="badge">日期 {html.escape(date_label(stats))}</span><span class="badge">Telegram Trace</span></div>
<section class="grid">
  <div class="card"><div class="muted">消息总数</div><div class="metric">{len(messages)}</div></div>
  <div class="card"><div class="muted">会话数</div><div class="metric">{len(set(m.chat_name for m in messages))}</div></div>
  <div class="card"><div class="muted">参与者</div><div class="metric">{len(stats['top_senders'])}</div></div>
  <div class="card"><div class="muted">日均消息</div><div class="metric">{round(len(messages) / max(1, len(stats['by_day'])), 1)}</div></div>
</section>
<section class="two">
  <div class="card"><h2>最近 60 天趋势</h2><canvas id="trend"></canvas></div>
  <div class="card"><h2>小时活跃度</h2><canvas id="hourly"></canvas></div>
</section>
<section class="two" style="margin-top:20px">
  <div><h2>Top 会话</h2><table><tr><th>会话</th><th>消息数</th></tr>{chat_rows}</table></div>
  <div><h2>消息类型</h2><table><tr><th>类型</th><th>数量</th></tr>{type_rows}</table></div>
</section>
"""
    scripts = chart_js_line("trend", [d for d, _ in days], [c for _, c in days]) + chart_js_line("hourly", hour_labels, hour_values, "Hourly")
    return page_shell(title, "综合数据总览与分析面板", body, scripts)


def classify_text(text: str) -> str:
    low = text.lower()
    if re.search(r"(todo|待办|记得|需要|deadline|ddl|完成|提交|跟进)", low):
        return "todo"
    if re.search(r"(决定|确认|结论|agree|approved|定了|方案)", low):
        return "decision"
    if re.search(r"(项目|会议|需求|客户|bug|代码|上线|work|meeting)", low):
        return "work"
    return "life"


def report_conversation(messages: list[Message], title: str) -> str:
    ai = ai_analysis(messages, "conversation")
    buckets: dict[str, list[Message]] = defaultdict(list)
    for msg in messages:
        buckets[classify_text(msg.text)].append(msg)
    names = {"work": "工作讨论", "life": "日常闲聊", "decision": "重要决策", "todo": "待办事项"}
    sections = []
    for key in ["work", "decision", "todo", "life"]:
        items = buckets.get(key, [])
        rows = "".join(f"<li>{html.escape(m.text[:180])}<div class='muted'>{html.escape(m.sender)} {m.date.strftime('%Y-%m-%d') if m.date else ''}</div></li>" for m in items[:20])
        sections.append(f"<section class='card'><h2>{names[key]} ({len(items)})</h2><ul>{rows or '<li class=\"muted\">暂无匹配</li>'}</ul></section>")
    insight_items = html_list([i.get("description", i) if isinstance(i, dict) else i for i in ai.get("insights", [])])
    body = f"""
<div><span class='badge'>消息 {len(messages)}</span><span class='badge'>分类 4</span><span class='badge'>AI {html.escape(str(ai.get('provider', 'local')))}</span></div>
<section class="card" style="margin-bottom:20px"><h2>AI 对话摘要</h2><p>{html.escape(str(ai.get('summary', '暂无摘要')))}</p><ul class="space-y-2">{insight_items}</ul></section>
<div class='two'>{''.join(sections)}</div>
"""
    return page_shell(title, "分类摘要，自动归纳工作讨论、决策、待办和日常内容", body)


def report_health(messages: list[Message], title: str) -> str:
    ai = ai_analysis(messages, "customer-health")
    now = max((m.date for m in messages if m.date), default=dt.datetime.now())
    grouped: dict[str, list[Message]] = defaultdict(list)
    for msg in messages:
        grouped[msg.chat_name].append(msg)
    customers = []
    for name, items in grouped.items():
        last = max((m.date for m in items if m.date), default=None)
        days = (now - last).days if last else 999
        recent_count = sum(1 for m in items if m.date and (now - m.date).days <= 14)
        score = 100
        if days > 30:
            score -= 40
        elif days > 14:
            score -= 25
        elif days > 7:
            score -= 10
        if recent_count < 3:
            score -= 20
        level = "healthy" if score >= 80 else "warning" if score >= 60 else "critical"
        customers.append((score, level, name, days, len(items), items[-1].text[:100] if items else ""))
    customers.sort()
    rows = "".join(
        f"<tr><td>{html.escape(name)}</td><td>{score}</td><td>{level}</td><td>{days}</td><td>{count}</td><td>{html.escape(last)}</td></tr>"
        for score, level, name, days, count, last in customers
    )
    insights = html_list([i.get("description", i) if isinstance(i, dict) else i for i in ai.get("insights", [])])
    body = f"""
<div><span class="badge">会话 {len(customers)}</span><span class="badge">需要关注 {sum(1 for _, l, *_ in customers if l != 'healthy')}</span><span class="badge">AI {html.escape(str(ai.get('provider', 'local')))}</span></div>
<section class="grid">
  <div class="card stat-card"><div class="stat-value">{sum(1 for _, l, *_ in customers if l == 'healthy')}</div><div class="stat-label">健康客户</div></div>
  <div class="card stat-card"><div class="stat-value">{sum(1 for _, l, *_ in customers if l == 'warning')}</div><div class="stat-label">需要关注</div></div>
  <div class="card stat-card"><div class="stat-value">{sum(1 for _, l, *_ in customers if l == 'critical')}</div><div class="stat-label">紧急跟进</div></div>
</section>
<section class="card" style="margin-bottom:20px"><h2>AI 跟进建议</h2><p>{html.escape(str(ai.get('summary', '暂无摘要')))}</p><ul class="space-y-2">{insights}</ul></section>
<table><tr><th>客户/会话</th><th>健康分</th><th>等级</th><th>未联系天数</th><th>消息数</th><th>最近消息</th></tr>{rows}</table>
"""
    return page_shell(title, "客户关系健康度仪表板，帮助优先安排跟进", body)


REPORT_BUILDERS = {
    "summary": report_summary,
    "todos": report_todos,
    "heatmap": report_heatmap,
    "trend": report_trend,
    "period": report_period,
    "dashboard": report_dashboard,
    "conversation": report_conversation,
    "health": report_health,
}


def cmd_stats(args: argparse.Namespace) -> None:
    messages = filter_messages(load_messages(args.input), args.chat, args.since, args.until)
    stats = build_stats(messages)
    print(json.dumps(stats, ensure_ascii=False, indent=2))


def cmd_dashboard(args: argparse.Namespace) -> None:
    messages = filter_messages(load_messages(args.input), args.chat, args.since, args.until)
    stats = build_stats(messages)
    payload = {
        "TotalMessages": len(messages),
        "TotalContacts": len({m.sender for m in messages if m.sender}),
        "TotalSessions": len({m.chat_name for m in messages}),
        "TotalChatrooms": len({m.chat_name for m in messages}),
        "DateRange": [stats["date_start"], stats["date_end"]],
        "TopContacts": stats["top_senders"][:10],
        "MessageTypes": stats["message_types"],
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def cmd_analysis(args: argparse.Namespace) -> None:
    messages = filter_messages(load_messages(args.input), args.chat, args.since, args.until)
    stats = build_stats(messages)
    if args.kind == "hourly":
        payload = [{"Hour": int(hour), "Count": count} for hour, count in stats["by_hour"].items()]
    elif args.kind == "daily":
        payload = [{"Date": date, "Count": count} for date, count in stats["by_day"].items()]
    elif args.kind == "weekday":
        payload = [{"Weekday": day, "Count": count} for day, count in stats["by_weekday"].items()]
    elif args.kind == "monthly":
        monthly = Counter()
        for msg in messages:
            if msg.date:
                monthly[msg.date.strftime("%Y-%m")] += 1
        payload = [{"Month": month, "Count": count} for month, count in sorted(monthly.items())]
    elif args.kind == "message-types":
        payload = [{"Type": kind, "Count": count} for kind, count in stats["message_types"]]
    elif args.kind == "top-contacts":
        payload = [{"Name": name, "Count": count} for name, count in stats["top_senders"][: args.limit]]
    else:
        raise SystemExit(f"Unknown analysis kind: {args.kind}")
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def html_report(messages: list[Message], title: str) -> str:
    stats = build_stats(messages)
    top_senders = "".join(
        f"<tr><td>{html.escape(name)}</td><td>{count}</td></tr>"
        for name, count in stats["top_senders"][:10]
    )
    days = list(stats["by_day"].items())[-60:]
    labels = [d for d, _ in days]
    values = [c for _, c in days]
    sample_rows = "".join(
        "<tr>"
        f"<td>{html.escape(m.date.strftime('%Y-%m-%d %H:%M') if m.date else '')}</td>"
        f"<td>{html.escape(m.sender)}</td>"
        f"<td>{html.escape(m.text[:240])}</td>"
        "</tr>"
        for m in messages[-80:]
    )
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <style>
    body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; color:#172033; background:#f6f7f9; }}
    header {{ padding:32px max(24px,8vw); background:#ffffff; border-bottom:1px solid #e4e7ec; }}
    main {{ padding:24px max(24px,8vw) 48px; }}
    h1 {{ margin:0 0 8px; font-size:32px; letter-spacing:0; }}
    h2 {{ margin:0 0 16px; font-size:20px; }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:16px; margin:20px 0; }}
    .card {{ background:#fff; border:1px solid #e4e7ec; border-radius:8px; padding:18px; }}
    .metric {{ font-size:28px; font-weight:700; }}
    table {{ width:100%; border-collapse:collapse; background:#fff; border:1px solid #e4e7ec; }}
    th,td {{ padding:10px 12px; border-bottom:1px solid #edf0f3; text-align:left; vertical-align:top; }}
    th {{ background:#fbfcfd; color:#56657a; font-size:13px; }}
    canvas {{ max-height:340px; }}
  </style>
</head>
<body>
  <header>
    <h1>{html.escape(title)}</h1>
    <div>{html.escape(str(stats["date_start"] or ""))} ~ {html.escape(str(stats["date_end"] or ""))}</div>
  </header>
  <main>
    <section class="grid">
      <div class="card"><div>消息数</div><div class="metric">{stats["message_count"]}</div></div>
      <div class="card"><div>参与者</div><div class="metric">{len(stats["top_senders"])}</div></div>
      <div class="card"><div>活跃天数</div><div class="metric">{len(stats["by_day"])}</div></div>
    </section>
    <section class="card"><h2>最近 60 天趋势</h2><canvas id="trend"></canvas></section>
    <section style="margin-top:20px"><h2>发送者排行</h2><table><tr><th>发送者</th><th>消息数</th></tr>{top_senders}</table></section>
    <section style="margin-top:20px"><h2>最近消息样本</h2><table><tr><th>时间</th><th>发送者</th><th>内容</th></tr>{sample_rows}</table></section>
  </main>
  <script>
    new Chart(document.getElementById('trend'), {{
      type: 'line',
      data: {{ labels: {json.dumps(labels, ensure_ascii=False)}, datasets: [{{ label: 'Messages', data: {json.dumps(values)}, borderColor: '#2563eb', backgroundColor: 'rgba(37,99,235,.12)', fill: true, tension: .25 }}] }},
      options: {{ responsive: true, maintainAspectRatio: false }}
    }});
  </script>
</body>
</html>"""


def cmd_report(args: argparse.Namespace) -> None:
    global AI_PROVIDER
    AI_PROVIDER = args.ai_provider
    messages = filter_messages(load_messages(args.input), args.chat, args.since, args.until)
    if not messages:
        raise SystemExit("No messages matched the filters.")
    output = Path(args.output).expanduser()
    output.parent.mkdir(parents=True, exist_ok=True)
    title = args.title or f"Telegram Trace {args.type.title()} - {args.chat or 'All Chats'}"
    builder = REPORT_BUILDERS[args.type]
    output.write_text(builder(messages, title), encoding="utf-8")
    print(output.resolve())


def cmd_ai(args: argparse.Namespace) -> None:
    global AI_PROVIDER
    AI_PROVIDER = args.ai_provider
    messages = filter_messages(load_messages(args.input), args.chat, args.since, args.until)
    if not messages:
        raise SystemExit("No messages matched the filters.")
    print(json.dumps(ai_analysis(messages, args.task), ensure_ascii=False, indent=2))


def cmd_export_csv(args: argparse.Namespace) -> None:
    messages = filter_messages(load_messages(args.input), args.chat, args.since, args.until)
    output = Path(args.output).expanduser()
    output.parent.mkdir(parents=True, exist_ok=True)
    write_csv(messages, output)
    print(output.resolve())


def message_records(messages: list[Message]) -> list[dict[str, str]]:
    return [
        {
            "chat_id": msg.chat_id,
            "chat_name": msg.chat_name,
            "message_id": msg.msg_id,
            "date": msg.date.isoformat(sep=" ") if msg.date else "",
            "sender": msg.sender,
            "type": msg.msg_type,
            "text": msg.text,
        }
        for msg in messages
    ]


def write_csv(messages: list[Message], output: Path) -> None:
    with open(output, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["chat_id", "chat_name", "message_id", "date", "sender", "type", "text"])
        writer.writeheader()
        writer.writerows(message_records(messages))


def write_json(messages: list[Message], output: Path) -> None:
    output.write_text(json.dumps(message_records(messages), ensure_ascii=False, indent=2), encoding="utf-8")


def write_jsonl(messages: list[Message], output: Path) -> None:
    with open(output, "w", encoding="utf-8") as f:
        for record in message_records(messages):
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def write_txt(messages: list[Message], output: Path) -> None:
    lines = []
    for msg in messages:
        date = msg.date.strftime("%Y-%m-%d %H:%M") if msg.date else ""
        lines.append(f"[{date}] {msg.chat_name} | {msg.sender}: {msg.text}")
    output.write_text("\n".join(lines), encoding="utf-8")


def write_xlsx(messages: list[Message], output: Path) -> None:
    try:
        from openpyxl import Workbook
    except ImportError as exc:
        raise SystemExit("XLSX export requires openpyxl: python -m pip install openpyxl") from exc
    wb = Workbook()
    ws = wb.active
    ws.title = "Telegram Messages"
    headers = ["chat_id", "chat_name", "message_id", "date", "sender", "type", "text"]
    ws.append(headers)
    for record in message_records(messages):
        ws.append([record[h] for h in headers])
    for column in ws.columns:
        letter = column[0].column_letter
        ws.column_dimensions[letter].width = min(60, max(12, max(len(str(cell.value or "")) for cell in column[:200]) + 2))
    wb.save(output)


def docx_escape(text: str) -> str:
    return html.escape(text, quote=False)


def write_docx(messages: list[Message], output: Path) -> None:
    rows = []
    for msg in messages:
        date = msg.date.strftime("%Y-%m-%d %H:%M") if msg.date else ""
        line = docx_escape(f"[{date}] {msg.chat_name} | {msg.sender}: {msg.text}")
        rows.append(f"<w:p><w:r><w:t xml:space=\"preserve\">{line}</w:t></w:r></w:p>")
    document_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>
<w:p><w:r><w:t>Telegram Chat Export</w:t></w:r></w:p>
%s
<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440"/></w:sectPr>
</w:body></w:document>""" % "\n".join(rows)
    content_types = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>"""
    rels = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("word/document.xml", document_xml)


def pdf_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def write_pdf(messages: list[Message], output: Path) -> None:
    lines = ["Telegram Chat Export"]
    for msg in messages[:500]:
        date = msg.date.strftime("%Y-%m-%d %H:%M") if msg.date else ""
        text = f"[{date}] {msg.chat_name} | {msg.sender}: {msg.text}"
        lines.extend([text[i : i + 92] for i in range(0, len(text), 92)])
    pages = []
    for start in range(0, len(lines), 42):
        chunk = lines[start : start + 42]
        y = 780
        commands = ["BT", "/F1 9 Tf"]
        for line in chunk:
            commands.append(f"50 {y} Td ({pdf_escape(line)}) Tj")
            commands.append("0 -16 Td")
            y -= 16
        commands.append("ET")
        pages.append("\n".join(commands).encode("utf-8", errors="replace"))

    objects: list[bytes] = []
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    page_refs = " ".join(f"{3 + i * 2} 0 R" for i in range(len(pages)))
    objects.append(f"<< /Type /Pages /Kids [{page_refs}] /Count {len(pages)} >>".encode())
    for i, stream in enumerate(pages):
        content_obj = 4 + i * 2
        objects.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >> >> /Contents {content_obj} 0 R >>".encode())
        objects.append(b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream")

    offsets = []
    payload = bytearray(b"%PDF-1.4\n")
    for idx, obj in enumerate(objects, start=1):
        offsets.append(len(payload))
        payload.extend(f"{idx} 0 obj\n".encode())
        payload.extend(obj)
        payload.extend(b"\nendobj\n")
    xref = len(payload)
    payload.extend(f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode())
    for off in offsets:
        payload.extend(f"{off:010d} 00000 n \n".encode())
    payload.extend(f"trailer << /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    output.write_bytes(bytes(payload))


def cmd_export(args: argparse.Namespace) -> None:
    messages = filter_messages(load_messages(args.input), args.chat, args.since, args.until)
    if not messages:
        raise SystemExit("No messages matched the filters.")
    output = Path(args.output).expanduser()
    output.parent.mkdir(parents=True, exist_ok=True)
    fmt = args.format
    if fmt == "csv":
        write_csv(messages, output)
    elif fmt == "json":
        write_json(messages, output)
    elif fmt == "jsonl":
        write_jsonl(messages, output)
    elif fmt == "txt":
        write_txt(messages, output)
    elif fmt == "xlsx":
        write_xlsx(messages, output)
    elif fmt == "docx":
        write_docx(messages, output)
    elif fmt == "pdf":
        write_pdf(messages, output)
    elif fmt == "html":
        output.write_text(html_report(messages, args.title or f"Telegram Export - {args.chat or 'All Chats'}"), encoding="utf-8")
    print(output.resolve())


async def telethon_fetch(args: argparse.Namespace) -> None:
    try:
        from telethon import TelegramClient
    except ImportError as exc:
        raise SystemExit("Telethon is not installed. Run: python -m pip install telethon") from exc

    session = args.session or ".telegram-trace"
    client = TelegramClient(session, args.api_id, args.api_hash)
    await client.start()
    entity = await client.get_entity(args.dialog)
    rows = []
    async for msg in client.iter_messages(entity, limit=args.limit):
        rows.append(
            {
                "id": msg.id,
                "type": "message",
                "date": msg.date.isoformat() if msg.date else None,
                "from": str(getattr(msg.sender, "username", None) or getattr(msg.sender, "first_name", None) or msg.sender_id or ""),
                "from_id": str(msg.sender_id or ""),
                "text": msg.message or "",
            }
        )
    rows.reverse()
    payload = {"name": args.dialog, "id": args.dialog, "messages": rows}
    output = Path(args.output).expanduser()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(output.resolve())
    await client.disconnect()


def cmd_fetch(args: argparse.Namespace) -> None:
    asyncio.run(telethon_fetch(args))


def add_common_filters(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--input", required=True, help="Telegram Desktop result.json or fetched JSON")
    parser.add_argument("--chat", help="Chat name substring or chat id")
    parser.add_argument("--since", help="Start date, e.g. 2026-01-01")
    parser.add_argument("--until", help="End date, e.g. 2026-06-30")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Telegram chat analysis helper")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("inspect", help="Show dataset overview")
    p.add_argument("--input", required=True)
    p.set_defaults(func=cmd_inspect)

    p = sub.add_parser("chats", help="List chats")
    p.add_argument("--input", required=True)
    p.add_argument("--limit", type=int, default=50)
    p.set_defaults(func=cmd_chats)

    p = sub.add_parser("sessions", help="List Telegram sessions/chats")
    p.add_argument("--input", required=True)
    p.add_argument("--limit", type=int, default=50)
    p.set_defaults(func=cmd_sessions)

    p = sub.add_parser("chatrooms", help="List Telegram groups/channels/chats")
    p.add_argument("--input", required=True)
    p.add_argument("--limit", type=int, default=50)
    p.set_defaults(func=cmd_sessions)

    p = sub.add_parser("chatroom", help="Show one Telegram chatroom/chat")
    p.add_argument("--input", required=True)
    p.add_argument("--chat", required=True)
    p.set_defaults(func=cmd_chatroom)

    p = sub.add_parser("messages", help="Print recent messages")
    add_common_filters(p)
    p.add_argument("--limit", type=int, default=50)
    p.set_defaults(func=cmd_messages)

    p = sub.add_parser("contacts", help="List Telegram participants/senders")
    add_common_filters(p)
    p.add_argument("--limit", type=int, default=50)
    p.set_defaults(func=cmd_contacts)

    p = sub.add_parser("contact", help="Show one Telegram participant/sender")
    add_common_filters(p)
    p.add_argument("--contact", required=True)
    p.add_argument("--limit", type=int, default=20)
    p.set_defaults(func=cmd_contact)

    p = sub.add_parser("need-contact", help="List chats that have not been active for N days")
    add_common_filters(p)
    p.add_argument("--days", type=int, default=7)
    p.add_argument("--limit", type=int, default=50)
    p.set_defaults(func=cmd_need_contact)

    p = sub.add_parser("search", help="Search messages")
    add_common_filters(p)
    p.add_argument("--keyword", required=True)
    p.add_argument("--limit", type=int, default=50)
    p.set_defaults(func=cmd_search)

    p = sub.add_parser("search-context", help="Show messages around the first search hit")
    add_common_filters(p)
    p.add_argument("--keyword", required=True)
    p.add_argument("--before", type=int, default=10)
    p.add_argument("--after", type=int, default=10)
    p.set_defaults(func=cmd_search_context)

    p = sub.add_parser("stats", help="Print JSON statistics")
    add_common_filters(p)
    p.set_defaults(func=cmd_stats)

    p = sub.add_parser("dashboard", help="Print dashboard JSON")
    add_common_filters(p)
    p.set_defaults(func=cmd_dashboard)

    p = sub.add_parser("analysis", help="Run a named analysis")
    add_common_filters(p)
    p.add_argument("kind", choices=["hourly", "daily", "weekday", "monthly", "message-types", "top-contacts"])
    p.add_argument("--limit", type=int, default=10)
    p.set_defaults(func=cmd_analysis)

    p = sub.add_parser("ai", help="Run unified AI analysis")
    add_common_filters(p)
    p.add_argument("--task", choices=["summary", "todos", "conversation", "customer-health", "sentiment"], default="summary")
    p.add_argument("--ai-provider", choices=["auto", "local", "openai"], default=os.environ.get("TELEGRAM_TRACE_AI_PROVIDER", "auto"))
    p.set_defaults(func=cmd_ai)

    p = sub.add_parser("report", help="Generate standalone HTML report")
    add_common_filters(p)
    p.add_argument(
        "--type",
        choices=sorted(REPORT_BUILDERS),
        default="dashboard",
        help="Report type matching the WeTrace feature set",
    )
    p.add_argument("--output", default=os.path.expanduser("~/telegram-trace-exports/report.html"))
    p.add_argument("--title")
    p.add_argument("--ai-provider", choices=["auto", "local", "openai"], default=os.environ.get("TELEGRAM_TRACE_AI_PROVIDER", "auto"))
    p.set_defaults(func=cmd_report)

    p = sub.add_parser("export-csv", help="Export filtered messages to CSV")
    add_common_filters(p)
    p.add_argument("--output", required=True)
    p.set_defaults(func=cmd_export_csv)

    p = sub.add_parser("export", help="Export filtered messages in multiple formats")
    add_common_filters(p)
    p.add_argument("--format", choices=["html", "pdf", "docx", "csv", "xlsx", "json", "jsonl", "txt"], required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--title")
    p.set_defaults(func=cmd_export)

    p = sub.add_parser("fetch", help="Fetch messages with Telethon")
    p.add_argument("--api-id", type=int, required=True)
    p.add_argument("--api-hash", required=True)
    p.add_argument("--dialog", required=True)
    p.add_argument("--limit", type=int, default=1000)
    p.add_argument("--output", required=True)
    p.add_argument("--session", help="Telethon session path/name")
    p.set_defaults(func=cmd_fetch)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
