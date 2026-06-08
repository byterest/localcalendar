#!/usr/bin/env python3
"""
搜索日历事件

用法:
  python cal_search.py --keyword "周会"
  python cal_search.py --keyword "会议" --date 2026-06-08
  python cal_search.py --keyword "团建" --json
"""

import argparse
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cal_util import load_data, get_weekday


def print_search_results(events, keyword):
    """以表格形式打印搜索结果"""
    if not events:
        print(f'🔍 搜索 "{keyword}" 未找到匹配事件')
        return

    print(f'🔍 搜索 "{keyword}" 共找到 {len(events)} 个事件\n')

    sorted_events = sorted(events, key=lambda e: (e.get("date", ""), e.get("startTime", "00:00")))

    date_width = 11
    time_width = 11
    title_width = max(len(e.get("title", "")) for e in sorted_events)
    title_width = max(title_width, 6)
    loc_width = max(len(e.get("location", "") or "") for e in sorted_events)
    loc_width = max(loc_width, 4)
    if loc_width > 20:
        loc_width = 20
    desc_width = max(len(e.get("description", "") or "") for e in sorted_events)
    desc_width = max(desc_width, 6)
    if desc_width > 30:
        desc_width = 30

    lines = []
    for evt in sorted_events:
        d = evt.get("date", "")
        wd = get_weekday(d)
        date_str = f"{d} {wd}"
        time_str = f"{evt.get('startTime', '??')}-{evt.get('endTime', '??')}"
        title = evt["title"]
        loc = (evt.get("location", "") or "")[:loc_width]
        desc = (evt.get("description", "") or "")[:desc_width]
        lines.append(f"  {date_str:<{date_width+3}} {time_str:<{time_width}} {title:<{title_width+2}} {loc:<{loc_width+2}} {desc}")

    for line in lines:
        print(line)

    print(f"\n  共 {len(sorted_events)} 个事件")


def main():
    parser = argparse.ArgumentParser(description="搜索日历事件")
    parser.add_argument("--keyword", required=True, help="搜索关键词（必填）")
    parser.add_argument("--date", help="限定日期 YYYY-MM-DD（选填）")
    parser.add_argument("--json", action="store_true", help="JSON 格式输出")
    parser.add_argument("--file", help="数据文件路径（选填）")
    args = parser.parse_args()

    data = load_data(args.file)
    events = data.get("events", [])
    keyword = args.keyword.lower()

    # 搜索 title、description、location
    results = []
    for evt in events:
        if args.date and evt.get("date") != args.date:
            continue
        if keyword in evt.get("title", "").lower() or \
           keyword in evt.get("description", "").lower() or \
           keyword in evt.get("location", "").lower():
            results.append(evt)

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return

    print_search_results(results, args.keyword)


if __name__ == "__main__":
    main()
