#!/usr/bin/env python3
"""
删除日历事件

用法:
  python cal_delete.py --id evt_20260608_001
  python cal_delete.py --id evt_20260608_001 --yes   # 跳过确认
"""

import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cal_util import load_data, save_data, get_data_path

def find_event_index(events, event_id):
    """查找事件索引，返回 (index, event) 或 (None, None)"""
    for i, evt in enumerate(events):
        if evt.get("id") == event_id:
            return i, evt
    return None, None

def main():
    parser = argparse.ArgumentParser(description="删除日历事件")
    parser.add_argument("--id", required=True, help="事件 ID（必填）")
    parser.add_argument("--yes", action="store_true", help="跳过确认")
    parser.add_argument("--file", help="数据文件路径（选填）")
    args = parser.parse_args()

    data = load_data(args.file)
    events = data.get("events", [])

    idx, evt = find_event_index(events, args.id)
    if idx is None:
        print(f"❌ 未找到 ID 为 '{args.id}' 的事件")
        sys.exit(1)

    # 确认删除
    if not args.yes:
        print(f"即将删除: {evt['id']} - {evt['title']} ({evt.get('date', '?')} {evt.get('startTime', '?')})")
        confirm = input("确认删除? (y/N): ").strip().lower()
        if confirm != "y":
            print("❌ 已取消删除")
            sys.exit(0)

    deleted = events.pop(idx)
    save_data(data, args.file)
    print(f"✅ 已删除: {deleted['id']} - {deleted['title']} ({deleted.get('date', '?')} {deleted.get('startTime', '?')})")


if __name__ == "__main__":
    main()
