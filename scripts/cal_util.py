#!/usr/bin/env python3
"""
localcalendar 公共工具模块
提供数据加载/保存、校验、ID 生成等基础功能
"""

import json
import os
import re
import datetime
import argparse

# 默认数据文件路径（相对于项目根目录）
DEFAULT_DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
DEFAULT_DATA_FILE = os.path.join(DEFAULT_DATA_DIR, "calendar.json")

INITIAL_DATA = {
    "events": [],
    "metadata": {
        "version": "1.0",
        "lastUpdated": ""
    }
}


def get_data_path(filepath=None):
    """获取数据文件路径，优先级: 参数 > 环境变量 > 默认值"""
    if filepath:
        return filepath
    env_path = os.environ.get("CALENDAR_FILE")
    if env_path:
        return env_path
    return DEFAULT_DATA_FILE


def load_data(filepath=None):
    """
    加载 JSON 数据
    文件不存在时自动初始化
    """
    path = get_data_path(filepath)
    if not os.path.exists(path):
        dir_name = os.path.dirname(path)
        if dir_name:
            os.makedirs(dir_name, exist_ok=True)
        data = dict(INITIAL_DATA)
        data["metadata"]["lastUpdated"] = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        save_data(data, path)
        return data
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        # 兼容旧格式：如果没有 events 字段则补充
        if "events" not in data:
            data = dict(INITIAL_DATA)
        if "metadata" not in data:
            data["metadata"] = dict(INITIAL_DATA["metadata"])
        return data
    except (json.JSONDecodeError, IOError) as e:
        print(f"⚠️ 数据文件损坏，将重新初始化: {e}")
        data = dict(INITIAL_DATA)
        data["metadata"]["lastUpdated"] = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        save_data(data, path)
        return data


def save_data(data, filepath=None):
    """保存数据到 JSON 文件"""
    path = get_data_path(filepath)
    data["metadata"]["lastUpdated"] = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    data["metadata"]["totalEvents"] = len(data["events"])
    dir_name = os.path.dirname(path)
    if dir_name:
        os.makedirs(dir_name, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return path


def generate_id(events, date):
    """
    生成事件 ID: evt_YYYYMMDD_NNN
    同一日期下递增序号
    """
    prefix = f"evt_{date.replace('-', '')}"
    max_num = 0
    for evt in events:
        if evt["id"].startswith(prefix):
            try:
                num = int(evt["id"].split("_")[-1])
                if num > max_num:
                    max_num = num
            except (ValueError, IndexError):
                pass
    return f"{prefix}_{max_num + 1:03d}"


def validate_date(date_str):
    """校验日期格式 YYYY-MM-DD，返回 (是否合法, 错误信息)"""
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", date_str):
        return False, "日期格式错误，应为 YYYY-MM-DD"
    try:
        datetime.datetime.strptime(date_str, "%Y-%m-%d")
        return True, ""
    except ValueError:
        return False, f"日期不合法: {date_str}"


def validate_time(time_str):
    """校验时间格式 HH:MM，返回 (是否合法, 错误信息)"""
    if not re.match(r"^\d{2}:\d{2}$", time_str):
        return False, "时间格式错误，应为 HH:MM"
    try:
        datetime.datetime.strptime(time_str, "%H:%M")
        return True, ""
    except ValueError:
        return False, f"时间不合法: {time_str}"


def get_weekday(date_str):
    """根据日期返回星期几（中文）"""
    weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    try:
        dt = datetime.datetime.strptime(date_str, "%Y-%m-%d")
        return weekdays[dt.weekday()]
    except ValueError:
        return ""


def parse_date_args(description="日历管理工具"):
    """
    统一参数解析
    所有脚本共用 --file 参数
    """
    return None  # 各脚本独立解析，复用此函数设定默认参数


def print_event_table(events, title=None):
    """将事件列表以表格形式打印"""
    if not events:
        print("📅 暂无日程安排")
        return

    if title:
        print(title)

    # 按日期、时间排序
    sorted_events = sorted(events, key=lambda e: (e["date"], e.get("startTime", "00:00")))

    # 计算列宽
    date_width = max(len(sorted_events[0]["date"]) + 1 + len(get_weekday(sorted_events[0]["date"])), 5)
    time_width = 11
    title_width = max(len(e["title"]) for e in sorted_events)
    title_width = max(title_width, 6)
    loc_width = max(len(e.get("location", "") or "") for e in sorted_events)
    loc_width = max(loc_width, 6)
    if loc_width > 20:
        loc_width = 20

    # 表头
    header = f"  {'日期':<{date_width}} {'时间':<{time_width}} {'事件':<{title_width}} {'地点':<{loc_width}} 提醒"
    sep = "  " + "─" * (date_width + time_width + title_width + loc_width + 14)

    print(sep)
    print(header)
    print(sep)

    for evt in sorted_events:
        date_str = f"{evt['date']} {get_weekday(evt['date'])}"
        time_str = f"{evt.get('startTime', '??:??')}-{evt.get('endTime', '??:??')}"
        title = evt["title"]
        loc = evt.get("location", "") or ""
        if len(loc) > 20:
            loc = loc[:17] + "..."

        reminders = evt.get("reminders", [])
        if reminders:
            reminders_str = ", ".join(f"{r}分钟前" for r in reminders[:2])
            if len(reminders) > 2:
                reminders_str += "..."
        else:
            reminders_str = "无"

        print(f"  {date_str:<{date_width}} {time_str:<{time_width}} {title:<{title_width}} {loc:<{loc_width}} {reminders_str}")

    print(sep)
    print(f"  共 {len(sorted_events)} 个事件")


def check_time_overlap(events, date, start, end, exclude_id=None):
    """
    检查同一日期下事件时间是否重叠
    exclude_id: 排除某个事件（编辑时使用）
    返回 (是否重叠, 冲突事件列表)
    """
    for evt in events:
        if evt["date"] != date:
            continue
        if exclude_id and evt["id"] == exclude_id:
            continue
        evt_start = evt.get("startTime", "00:00")
        evt_end = evt.get("endTime", "23:59")
        # 时间区间重叠检测: start < evt_end and end > evt_start
        if start < evt_end and end > evt_start:
            return True, [evt]
    return False, []


def main():
    """命令行直接运行此模块时打印用法"""
    print("localcalendar 日历管理工具 - 公共模块")
    print("请使用以下命令：")
    print("  python cal_add.py --title ...")
    print("  python cal_list.py --date ...")
    print("  python cal_today.py")
    print("  python cal_delete.py --id ...")
    print("  python cal_edit.py --id ...")
    print("  python cal_search.py --keyword ...")


if __name__ == "__main__":
    main()
