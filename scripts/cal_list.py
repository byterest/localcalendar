#!/usr/bin/env python3
"""
列出日历事件

用法:
  python cal_list.py                 # 查看今天的事件
  python cal_list.py --date 2026-06-08
  python cal_list.py --all
  python cal_list.py --from 2026-06-01 --to 2026-06-30
  python cal_list.py --json          # JSON 格式输出
"""

import argparse
import json
import sys
import os
from datetime import datetime, date as date_mod

# 添加父目录到路径，以便导入 cal_util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cal_util import load_data, get_weekday, get_data_path


def print_event_table(events, show_date=True, title=None):
    """以表格形式打印事件列表"""
    if not events:
        print("📅 暂无日程安排")
        return

    if title:
        print(title)

    sorted_events = sorted(events, key=lambda e: (e.get("date", ""), e.get("startTime", "00:00")))

    # 确定列宽
    date_width = 11
    time_width = 11
    title_width = max(len(e.get("title", "")) for e in sorted_events)
    title_width = max(title_width, 6)
    loc_width = max(len(e.get("location", "") or "") for e in sorted_events)
    loc_width = max(loc_width, 4)
    if loc_width > 20:
        loc_width = 20

    # 构建表头
    cols = []
    if show_date:
        cols.append(("日期", date_width))
    cols.append(("时间", time_width))
    cols.append(("事件", title_width))
    cols.append(("地点", loc_width))
    cols.append(("提醒", 14))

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
        if show_date:
            d = evt.get("date", "")
            wd = get_weekday(d)
            parts.append(f"{d} {wd:<3}")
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
    parser = argparse.ArgumentParser(description="查看日历事件")
    parser.add_argument("--date", help="指定日期 YYYY-MM-DD")
    parser.add_argument("--from", dest="date_from", help="起始日期 YYYY-MM-DD")
    parser.add_argument("--to", dest="date_to", help="结束日期 YYYY-MM-DD")
    parser.add_argument("--all", action="store_true", help="列出所有事件")
    parser.add_argument("--json", action="store_true", help="JSON 格式输出")
    parser.add_argument("--file", help="数据文件路径（选填）")
    args = parser.parse_args()

    data = load_data(args.file)
    events = data.get("events", [])

    # 筛选事件
    today_str = datetime.now().strftime("%Y-%m-%d")
    if args.all:
        filtered = sorted(events, key=lambda e: (e.get("date", ""), e.get("startTime", "00:00")))
        title = "📅 全部日程"
    elif args.date_from and args.date_to:
        filtered = [e for e in events if args.date_from <= e.get("date", "") <= args.date_to]
        title = f"📅 {args.date_from} ~ {args.date_to} 日程"
    elif args.date_from:
        filtered = [e for e in events if e.get("date", "") >= args.date_from]
        title = f"📅 {args.date_from} 之后日程"
    elif args.date:
        filtered = [e for e in events if e.get("date") == args.date]
        title = f"📅 {args.date} {get_weekday(args.date)}"
    else:
        filtered = [e for e in events if e.get("date") == today_str]
        title = f"📅 {today_str} {get_weekday(today_str)}"

    if args.json:
        print(json.dumps(filtered, ensure_ascii=False, indent=2))
        return

    if not filtered:
        print(f"📅 暂无日程安排")
        return

    print_event_table(filtered, title=title)


if __name__ == "__main__":
    main()
