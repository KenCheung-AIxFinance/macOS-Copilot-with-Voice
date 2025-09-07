# macOS Calendar Tool

一个强大的 macOS 日历管理工具，通过 AppleScript 与 macOS 原生日历应用集成，提供完整的日历事件管理功能。

## 功能特性

### 📅 日历管理
- **列出日历**: 获取所有可用的日历列表
- **多日历支持**: 支持在指定日历中操作事件

### 📝 事件管理
- **创建事件**: 支持创建单次事件和全天事件
- **查看事件**: 按日期范围、日历筛选事件
- **搜索事件**: 通过标题、地点、备注搜索事件
- **更新事件**: 修改事件的各种属性
- **删除事件**: 安全删除指定事件

### 🔄 重复事件
- **重复类型**: 支持每日、每周、每月、每年重复
- **重复次数**: 可指定重复次数
- **批量创建**: 一次性创建多个重复事件

### 📊 统计功能
- **事件统计**: 获取指定时间范围内的事件统计
- **快速查看**: 今天事件、本周事件快速查看

## 安装要求

- macOS 系统
- Python 3.7+
- 日历应用权限（首次使用时会自动请求）

## 使用方法

### 基本用法

```python
from agent.calendar_tool import MacOSCalendarTool

# 列出所有日历
calendars = MacOSCalendarTool.list_calendars()

# 创建事件
MacOSCalendarTool.create_calendar_event(
    title="团队会议",
    start_date="2024-01-15",
    start_time="14:00",
    end_time="15:00",
    location="会议室A",
    notes="讨论项目进度"
)

# 查看今天的事件
today_events = MacOSCalendarTool.get_today_events()

# 搜索事件
meetings = MacOSCalendarTool.search_events("会议")
```

### 在 MacOSTools 中使用

```python
from agent.tools import MacOSTools

# 创建事件
MacOSTools.create_calendar_event(
    title="重要会议",
    start_date="2024-01-15",
    start_time="09:00",
    end_time="10:00"
)

# 获取本周事件
week_events = MacOSTools.get_week_events()
```

## API 参考

### 日历管理

#### `list_calendars() -> str`
获取所有可用的日历列表。

**返回**: 格式化的日历列表字符串

### 事件创建

#### `create_calendar_event(title, start_date, ...) -> str`
创建日历事件。

**参数**:
- `title` (str): 事件标题
- `start_date` (str): 开始日期 (YYYY-MM-DD)
- `end_date` (str, 可选): 结束日期，默认为开始日期
- `start_time` (str, 可选): 开始时间 (HH:MM)
- `end_time` (str, 可选): 结束时间 (HH:MM)
- `calendar_name` (str, 可选): 日历名称
- `location` (str, 可选): 事件地点
- `notes` (str, 可选): 事件备注
- `all_day` (bool, 可选): 是否全天事件

**返回**: 操作结果字符串

### 事件查询

#### `list_events(start_date=None, end_date=None, calendar_name=None, limit=20) -> str`
列出指定日期范围内的事件。

**参数**:
- `start_date` (str, 可选): 开始日期 (YYYY-MM-DD)
- `end_date` (str, 可选): 结束日期 (YYYY-MM-DD)
- `calendar_name` (str, 可选): 日历名称
- `limit` (int, 可选): 返回事件数量限制

#### `search_events(query, start_date=None, end_date=None, calendar_name=None) -> str`
搜索包含指定关键词的事件。

**参数**:
- `query` (str): 搜索关键词
- `start_date` (str, 可选): 开始日期
- `end_date` (str, 可选): 结束日期
- `calendar_name` (str, 可选): 日历名称

#### `get_today_events(calendar_name=None) -> str`
获取今天的事件。

#### `get_week_events(calendar_name=None) -> str`
获取本周的事件。

### 事件修改

#### `update_event(old_title, start_date, ...) -> str`
更新现有事件。

**参数**:
- `old_title` (str): 原事件标题
- `start_date` (str): 原事件开始日期
- `new_title` (str, 可选): 新事件标题
- `new_start_date` (str, 可选): 新开始日期
- `new_end_date` (str, 可选): 新结束日期
- `new_start_time` (str, 可选): 新开始时间
- `new_end_time` (str, 可选): 新结束时间
- `new_location` (str, 可选): 新地点
- `new_notes` (str, 可选): 新备注
- `calendar_name` (str, 可选): 日历名称

#### `delete_event(event_title, start_date, calendar_name=None) -> str`
删除指定事件。

**参数**:
- `event_title` (str): 事件标题
- `start_date` (str): 事件开始日期
- `calendar_name` (str, 可选): 日历名称

### 重复事件

#### `create_recurring_event(title, start_date, ...) -> str`
创建重复事件。

**参数**:
- `title` (str): 事件标题
- `start_date` (str): 开始日期
- `end_date` (str, 可选): 结束日期
- `start_time` (str, 可选): 开始时间
- `end_time` (str, 可选): 结束时间
- `recurrence` (str, 可选): 重复类型 (daily, weekly, monthly, yearly)
- `recurrence_count` (int, 可选): 重复次数
- `calendar_name` (str, 可选): 日历名称
- `location` (str, 可选): 地点
- `notes` (str, 可选): 备注

### 统计功能

#### `get_calendar_statistics(calendar_name=None, days=30) -> str`
获取日历统计信息。

**参数**:
- `calendar_name` (str, 可选): 日历名称
- `days` (int, 可选): 统计天数

## 使用示例

### 示例 1: 创建会议事件

```python
# 创建明天的团队会议
result = MacOSCalendarTool.create_calendar_event(
    title="团队会议",
    start_date="2024-01-15",
    start_time="14:00",
    end_time="15:00",
    location="会议室A",
    notes="讨论项目进度和下周计划"
)
print(result)
```

### 示例 2: 创建全天事件

```python
# 创建公司年会全天事件
result = MacOSCalendarTool.create_calendar_event(
    title="公司年会",
    start_date="2024-01-20",
    all_day=True,
    location="会议中心",
    notes="年度总结大会"
)
print(result)
```

### 示例 3: 创建重复事件

```python
# 创建每日站立会议
result = MacOSCalendarTool.create_recurring_event(
    title="每日站立会议",
    start_date="2024-01-15",
    start_time="09:00",
    end_time="09:30",
    recurrence="daily",
    recurrence_count=10,
    location="会议室B"
)
print(result)
```

### 示例 4: 搜索和查看事件

```python
# 搜索包含"会议"的事件
meetings = MacOSCalendarTool.search_events("会议")
print(meetings)

# 查看今天的事件
today_events = MacOSCalendarTool.get_today_events()
print(today_events)

# 查看本周事件
week_events = MacOSCalendarTool.get_week_events()
print(week_events)
```

### 示例 5: 更新和删除事件

```python
# 更新事件
result = MacOSCalendarTool.update_event(
    old_title="团队会议",
    start_date="2024-01-15",
    new_title="重要团队会议",
    new_location="会议室C",
    new_notes="更新：讨论新项目需求"
)
print(result)

# 删除事件
result = MacOSCalendarTool.delete_event(
    event_title="重要团队会议",
    start_date="2024-01-15"
)
print(result)
```

## 运行示例

运行完整的功能演示：

```bash
cd /workspace/macOS_Copilot
python examples/calendar_example.py
```

这将运行所有功能的演示，并提供一个交互式界面来测试各种功能。

## 注意事项

1. **权限要求**: 首次使用时，macOS 会请求日历应用的访问权限
2. **日期格式**: 所有日期必须使用 YYYY-MM-DD 格式
3. **时间格式**: 所有时间必须使用 HH:MM 格式（24小时制）
4. **错误处理**: 所有方法都包含错误处理，会返回详细的错误信息
5. **AppleScript**: 工具使用 AppleScript 与日历应用通信，确保日历应用已安装

## 故障排除

### 常见问题

1. **权限被拒绝**: 确保在系统偏好设置中授予了日历应用的访问权限
2. **事件未创建**: 检查日期和时间格式是否正确
3. **搜索无结果**: 确保搜索关键词存在于事件的标题、地点或备注中
4. **更新失败**: 确保原事件标题和日期完全匹配

### 调试

启用详细日志输出：

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 贡献

欢迎提交 Issue 和 Pull Request 来改进这个工具！

## 许可证

MIT License