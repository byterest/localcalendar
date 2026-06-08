#!/usr/bin/env python3
"""
日历工具 - 添加事件
用法: python cal_add.py --title TITLE --date YYYY-MM-DD --start HH:MM [options]
"""

import argparse
import sys
import os

# 确保可以导入同目录的 cal_util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cal_util import (
    load_data, save_data, generate_id, validate_date, validate_time,
    check_time_overlap, get_data_path, print_event_table
)


def parse_args():
    parser = argparse.ArgumentParser(description="添加日历事件")
    parser.add_argument("--title", required=True, help="事件标题（必填）")
    parser.add_argument("--date", required=True, help="日期 YYYY-MM-DD（必填）")
    parser.add_argument("--start", required=True, help="开始时间 HH:MM（必填）")
    parser.add_argument("--end", help="结束时间 HH:MM（选填，默认 start+1h）")
    parser.add_argument("--location", help="地点（选填）")
    parser.add_argument("--desc", help="描述（选填）")
    parser.add_argument("--reminder", type=int, action="append",
                        help="提醒分钟数，可多次使用（选填）")
    parser.add_argument("--file", help="数据文件路径（选填）")
    return parser.parse_args()


def add_event(args):
    """添加事件的主逻辑"""
    data = load_data(args.file)
    events = data["events"]

    # 校验 title
    if not args.title.strip():
        print("❌ 事件标题不能为空")
        return False

    # 校验 date
    valid, msg = validate_date(args.date)
    if not valid:
        print(f"❌ {msg}")
        return False

    # 校验 start
    valid, msg = validate_time(args.start)
    if not valid:
        print(f"❌ {msg}")
        return False

    # 处理 end
    if args.end:
        valid, msg = validate_time(args.end)
        if not valid:
            print(f"❌ {msg}")
            return False
        if args.end <= args.start:
            print(f"❌ 结束时间 ({args.end}) 必须晚于开始时间 ({args.start})")
            return False
    else:
        # 默认开始时间 + 1 小时
        h, m = map(int, args.start.split(":"))
        h += 1
        if h >= 24:
            print("❌ 时间跨天，请显式指定 --end 参数")
            return False
        args.end = f"{h:02d}:{m:02d}"

    # 检查时间重叠
    overlap, conflicts = check_time_overlap(events, args.date, args.start, args.end)
    if overlap:
        print("⚠️  时间冲突！以下事件已有安排：")
        print_event_table(conflicts)
        return False

    # 创建事件
    event = {
        "id": generate_id(events, args.date),
        "title": args.title.strip(),
        "date": args.date,
        "startTime": args.start,
        "endTime": args.end,
        "location": args.location.strip() if args.location else "",
        "description": args.desc.strip() if args.desc else "",
        "reminders": sorted(args.reminder) if args.reminder else [],
        "createdAt": __import__("datetime").datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        "updatedAt": __import__("datetime").datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    }

    events.append(event)
    save_data(data, args.file)

    # 输出结果
    print(f"✅ 事件已添加: {event['id']}")
    print(f"   {event['title']} ({event['startTime']}-{event['endTime']})")
    if event["location"]:
        print(f"   地点: {event['location']}")
    if event["reminders"]:
        print(f"   提醒: {', '.join(f'{r}分钟前' for r in event['reminders'])}")
    return True


def main():
    args = parse_args()
    success = add_event(args)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
