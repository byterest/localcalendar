---
name: localcalendar
version: 1.0.0
description: 基于 JSON 的离线日历管理工具 - 读取日程、创建事件、设置提醒、搜索和编辑事件
---

# localcalendar — 离线日历管理技能

## 概述

基于 JSON 文件的本地日历管理工具。所有数据存储在 `skills/localcalendar/data/calendar.json`，无需任何网络 API。

## 触发场景

| 用户说 | 触发命令 |
|--------|---------|
| "今天有什么安排" | `cal_today` |
| "帮我加一个事件/会议" | `cal_add` |
| "查看周一的日程" | `cal_list --date YYYY-MM-DD` |
| "删除那个事件" | `cal_delete --id ...` |
| "改一下会议时间" | `cal_edit --id ... --start ... --end ...` |
| "搜索和 XXX 相关的事件" | `cal_search --keyword ...` |
| "这周有什么安排" | `cal_list --from ... --to ...` |

## 数据文件

默认路径: `skills/localcalendar/data/calendar.json`

可通过环境变量 `CALENDAR_FILE` 或 `--file` 参数覆盖。

## 命令参考

### cal_add — 添加事件

```
python3 skills/localcalendar/scripts/cal_add.py \
    --title "事件标题" \
    --date 2026-06-08 \
    --start 14:00 \
    --end 15:00 \
    --location "地点" \
    --desc "描述" \
    --reminder 15 \
    --file /path/to/data.json
```

### cal_list — 查看事件

```
python3 skills/localcalendar/scripts/cal_list.py              # 今天
python3 skills/localcalendar/scripts/cal_list.py --date 2026-06-08  # 指定日期
python3 skills/localcalendar/scripts/cal_list.py --all        # 全部
python3 skills/localcalendar/scripts/cal_list.py --from 2026-06-01 --to 2026-06-30  # 范围
python3 skills/localcalendar/scripts/cal_list.py --json       # JSON 输出
```

### cal_today — 今日日程

```
python3 skills/localcalendar/scripts/cal_today.py
python3 skills/localcalendar/scripts/cal_today.py --json
```

### cal_delete — 删除事件

```
python3 skills/localcalendar/scripts/cal_delete.py --id evt_20260608_001
python3 skills/localcalendar/scripts/cal_delete.py --id evt_20260608_001 --yes   # 跳过确认
```

### cal_edit — 编辑事件

```
python3 skills/localcalendar/scripts/cal_edit.py --id evt_20260608_001 --title "新标题"
python3 skills/localcalendar/scripts/cal_edit.py --id evt_20260608_001 --start 15:00 --end 16:00
python3 skills/localcalendar/scripts/cal_edit.py --id evt_20260608_001 --location "线上" --reminder 30
```

### cal_search — 搜索事件

```
python3 skills/localcalendar/scripts/cal_search.py --keyword "周会"
python3 skills/localcalendar/scripts/cal_search.py --keyword "会议" --date 2026-06-08
python3 skills/localcalendar/scripts/cal_search.py --keyword "团建" --json
```

## 输出格式

默认表格输出，带星期标注。支持 `--json` 参数输出 JSON 格式便于管道处理。
