#!/usr/bin/env python3
"""
快速查看今日日程

用法:
  python cal_today.py
  python cal_today.py --json        # JSON 格式输出
  python cal_today.py --file FILE   # 指定数据文件
"""

import argparse
import json
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cal_util import load_data, get_weekday, get_data_path


def print_event_table(events, title=None):
    """以表格形式打印事件列表"""
    if not events:
        print("📅 暂无日程安排")
        return

    if title:
        print(title)

    sorted_events = sorted(events, key=lambda e: (e.get("startTime", "00:00")))

    title_width = max(len(e.get("title", "")) for e in sorted_events)
    title_width = max(title_width, 6)
    loc_width = max(len(e.get("location", "") or "") for e in sorted_events)
    loc_width = max(loc_width, 4)
    if loc_width > 20:
        loc_width = 20

    cols = [
        ("时间", 11),
        ("事件", title_width),
        ("地点", loc_width),
        ("提醒", 14),
    ]

    header_parts = []
    for name, w in cols:
        header_parts.append(f"{name:<{w}}")
    header = "  ".join(header_parts)
    sep = "  " + "─" * (sum(w for _, w in cols) + (len(cols) - 1) * 2)

    print(sep)
    print(header)
    print(sep)

    for evt in sorted_events:
        parts = []
        parts.append(f"{evt.get('startTime', '??:??')}-{evt.get('endTime', '??:??')}")
        parts.append(f"{evt.get('title', ''):<{title_width}}")
        loc = (evt.get("location", "") or "")[:loc_width]
        parts.append(f"{loc:<{loc_width}}")
        reminders = evt.get("reminders", [])
        if reminders:
            r_str = f"{reminders[0]}分钟前"
            if len(reminders) > 1:
                r_str += "..."
        else:
            r_str = "无"
        parts.append(f"{r_str:<14}")
        print("  ".join(parts))

    print(sep)
    print(f"  共 {len(sorted_events)} 个事件")


def main():
    parser = argparse.ArgumentParser(description="查看今日日程")
    parser.add_argument("--json", action="store_true", help="JSON 格式输出")
    parser.add_argument("--file", help="数据文件路径（选填）")
    args = parser.parse_args()

    data = load_data(args.file)
    events = data.get("events", [])
    today_str = datetime.now().strftime("%Y-%m-%d")
    today_events = [e for e in events if e.get("date") == today_str]

    today_events.sort(key=lambda e: e.get("startTime", "00:00"))

    if args.json:
        print(json.dumps(today_events, ensure_ascii=False, indent=2))
        return

    if not today_events:
        print(f"📅 {today_str} {get_weekday(today_str)} — 今天暂无日程安排 ✅")
        return

    print_event_table(today_events, title=f"📅 {today_str} {get_weekday(today_str)} — 今日日程")


if __name__ == "__main__":
    main()
