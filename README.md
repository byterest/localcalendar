# 📅 localcalendar — 离线日历管理工具

基于 JSON 文件的本地日历管理工具，所有数据存储在本地，无需网络。

## 目录结构

```
skills/localcalendar/
├── README.md
├── data/
│   └── calendar.json          # 日历数据文件（自动生成）
├── scripts/
│   ├── cal_util.py            # 公共工具模块
│   ├── cal_add.py             # 添加事件
│   ├── cal_list.py            # 列出/查询事件
│   ├── cal_today.py           # 查看今日日程
│   ├── cal_delete.py          # 删除事件
│   ├── cal_edit.py            # 编辑事件
│   └── cal_search.py          # 搜索事件
└── SKILL.md
```

## 快速开始

```bash
# 查看今天日程
python3 skills/localcalendar/scripts/cal_today.py

# 添加一个事件
python3 skills/localcalendar/scripts/cal_add.py \
    --title "团队周会" \
    --date 2026-06-08 \
    --start 14:00 \
    --end 15:00 \
    --location "线上 Zoom" \
    --reminder 15 --reminder 60

# 查看某天日程
python3 skills/localcalendar/scripts/cal_list.py --date 2026-06-08

# 查看全部日程
python3 skills/localcalendar/scripts/cal_list.py --all

# 搜索事件
python3 skills/localcalendar/scripts/cal_search.py --keyword "周会"

# 编辑事件
python3 skills/localcalendar/scripts/cal_edit.py --id evt_20260608_001 --title "新标题"

# 删除事件
python3 skills/localcalendar/scripts/cal_delete.py --id evt_20260608_001 --yes
```

## 命令一览

| 命令 | 作用 | 必填参数 | 选填参数 |
|------|------|---------|---------|
| `cal_add` | 添加事件 | `--title`, `--date`, `--start` | `--end`, `--location`, `--desc`, `--reminder`, `--file` |
| `cal_list` | 查看事件 | — | `--date`, `--from`, `--to`, `--all`, `--json`, `--file` |
| `cal_today` | 今日日程 | — | `--json`, `--file` |
| `cal_delete` | 删除事件 | `--id` | `--yes`, `--file` |
| `cal_edit` | 编辑事件 | `--id` | `--title`, `--date`, `--start`, `--end`, `--location`, `--desc`, `--reminder`, `--file` |
| `cal_search` | 搜索事件 | `--keyword` | `--date`, `--json`, `--file` |

## 数据文件

默认路径: `skills/localcalendar/data/calendar.json`

可通过环境变量或参数指定其他路径:

```bash
# 使用环境变量
export CALENDAR_FILE=~/.my_calendar.json

# 或使用 --file 参数
python3 cal_add.py --title "事件" --date 2026-06-08 --start 10:00 --file /path/to/data.json
```

## 数据格式

```json
{
  "events": [
    {
      "id": "evt_20260608_001",
      "title": "团队周会",
      "date": "2026-06-08",
      "startTime": "14:00",
      "endTime": "15:00",
      "location": "线上 Zoom",
      "description": "讨论 sprint 进度",
      "reminders": [15, 60],
      "createdAt": "2026-06-07T08:00:00",
      "updatedAt": "2026-06-08T08:00:00"
    }
  ],
  "metadata": {
    "version": "1.0",
    "lastUpdated": "2026-06-08T08:00:00",
    "totalEvents": 1
  }
}
```

## 校验规则

- 标题不能为空
- 日期格式 `YYYY-MM-DD`，必须合法
- 时间格式 `HH:MM`，结束时间必须晚于开始时间
- 同一日期下事件时间不可重叠
- 提醒：正整数分钟数

## 输出格式

### 表格模式（默认）

```
📅 2026-06-08 周一
  ────────────────────────────────────────────
  时间           事件      地点       提醒
  ────────────────────────────────────────────
  10:00-11:00  测试事件    会议室      15分钟前
  14:00-15:00  团队周会    线上 Zoom  15分钟前...
  ────────────────────────────────────────────
  共 2 个事件
```

### JSON 模式（--json 参数）

```json
[
  {
    "id": "evt_20260608_001",
    "title": "测试事件",
    "date": "2026-06-08"
  }
]
```
