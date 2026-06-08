#!/usr/bin/env python3
"""
编辑日历事件

用法:
  python cal_edit.py --id evt_20260608_001 --title "新标题"
  python cal_edit.py --id evt_20260608_001 --date 2026-06-10 --start 14:00 --end 15:00
  python cal_edit.py --id evt_20260608_001 --location "线上" --reminder 30
"""

import argparse
import json
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cal_util import load_data, save_data, validate_date, validate_time, check_time_overlap

def find_event_index(events, event_id):
    for i, evt in enumerate(events):
        if evt.get("id") == event_id:
            return i, evt
    return None, None

def main():
    parser = argparse.ArgumentParser(description="编辑日历事件")
    parser.add_argument("--id", required=True, help="事件 ID（必填）")
    parser.add_argument("--title", help="新标题")
    parser.add_argument("--date", help="新日期 YYYY-MM-DD")
    parser.add_argument("--start", help="新开始时间 HH:MM")
    parser.add_argument("--end", help="新结束时间 HH:MM")
    parser.add_argument("--location", help="新地点")
    parser.add_argument("--desc", help="新描述")
    parser.add_argument("--reminder", type=int, action="append", help="新提醒分钟数（覆盖旧值）")
    parser.add_argument("--file", help="数据文件路径（选填）")
    args = parser.parse_args()

    data = load_data(args.file)
    events = data.get("events", [])

    idx, evt = find_event_index(events, args.id)
    if idx is None:
        print(f"❌ 未找到 ID 为 '{args.id}' 的事件")
        sys.exit(1)

    old_evt = dict(evt)  # 记录旧值

    # 收集变更
    changes = {}
    if args.title is not None:
        if not args.title.strip():
            print("❌ 标题不能为空")
            sys.exit(1)
        changes["title"] = args.title.strip()
    if args.date is not None:
        valid, msg = validate_date(args.date)
        if not valid:
            print(f"❌ {msg}")
            sys.exit(1)
        changes["date"] = args.date
    if args.start is not None:
        valid, msg = validate_time(args.start)
        if not valid:
            print(f"❌ {msg}")
            sys.exit(1)
        changes["startTime"] = args.start
    if args.end is not None:
        valid, msg = validate_time(args.end)
        if not valid:
            print(f"❌ {msg}")
            sys.exit(1)
        changes["endTime"] = args.end
    if args.location is not None:
        changes["location"] = args.location.strip()
    if args.desc is not None:
        changes["description"] = args.desc.strip()
    if args.reminder is not None:
        changes["reminders"] = sorted(args.reminder)

    if not changes:
        print("⚠️ 未指定任何要修改的字段")
        print(f"当前事件: {evt['id']} - {evt['title']} ({evt.get('date','?')} {evt.get('startTime','?')})")
        return

    # 校验时间一致性
    new_start = changes.get("startTime", evt.get("startTime"))
    new_end = changes.get("endTime", evt.get("endTime"))
    if new_end <= new_start:
        print(f"❌ 结束时间 ({new_end}) 必须晚于开始时间 ({new_start})")
        sys.exit(1)

    # 校验时间重叠（如果日期或时间变了）
    new_date = changes.get("date", evt.get("date"))
    if "date" in changes or "startTime" in changes or "endTime" in changes:
        overlap, conflicts = check_time_overlap(events, new_date, new_start, new_end, exclude_id=args.id)
        if overlap:
            print("⚠️  时间冲突！以下事件已有安排：")
            for c in conflicts:
                print(f"  · {c['id']} - {c['title']} ({c.get('date','?')} {c.get('startTime','?')}-{c.get('endTime','?')})")
            sys.exit(1)

    # 应用变更
    for key, value in changes.items():
        evt[key] = value
    evt["updatedAt"] = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    save_data(data, args.file)

    # 输出变更对比
    print(f"✅ 事件已更新: {evt['id']}")
    changes_output = False
    for key in ["title", "date", "startTime", "endTime", "location", "description", "reminders"]:
        old_val = old_evt.get(key, "")
        new_val = evt.get(key, "")
        if str(old_val) != str(new_val):
            changes_output = True
            # 格式化显示
            old_display = old_val if old_val else "(空)"
            new_display = new_val if new_val else "(空)"
            if key == "reminders" and old_val:
                old_display = ", ".join(f"{r}分钟前" for r in old_val)
            if key == "reminders" and new_val:
                new_display = ", ".join(f"{r}分钟前" for r in new_val)
            field_names = {
                "title": "标题", "date": "日期", "startTime": "开始时间",
                "endTime": "结束时间", "location": "地点", "description": "描述",
                "reminders": "提醒"
            }
            print(f"   {field_names.get(key, key)}: {old_display} → {new_display}")

    if not changes_output:
        print("   无变更")


if __name__ == "__main__":
    main()
