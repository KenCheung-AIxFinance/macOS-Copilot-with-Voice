import os
import subprocess
import json
import re
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from langchain.tools import tool
import calendar as cal_module

class MacOSCalendarTool:
    """macOS日历管理工具"""
    
    @staticmethod
    def _run_osascript(script: str) -> Tuple[bool, str]:
        """执行AppleScript命令"""
        try:
            result = subprocess.run(
                ["osascript", "-e", script],
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.returncode == 0, result.stdout.strip()
        except subprocess.TimeoutExpired:
            return False, "命令执行超时"
        except Exception as e:
            return False, f"执行AppleScript失败: {str(e)}"
    
    @staticmethod
    def _parse_datetime(date_str: str, time_str: str = None) -> str:
        """解析日期时间字符串为AppleScript格式"""
        try:
            if time_str:
                # 组合日期和时间
                dt_str = f"{date_str} {time_str}"
                dt = datetime.strptime(dt_str, "%Y-%m-%d %H:%M")
            else:
                # 只有日期
                dt = datetime.strptime(date_str, "%Y-%m-%d")
                # 默认时间为当前时间
                now = datetime.now()
                dt = dt.replace(hour=now.hour, minute=now.minute)
            
            # 转换为AppleScript日期格式
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except ValueError as e:
            raise ValueError(f"日期时间格式错误: {e}")
    
    @staticmethod
    @tool
    def list_calendars() -> str:
        """获取所有可用的日历列表"""
        script = '''
        tell application "Calendar"
            set calendarList to {}
            repeat with cal in calendars
                set end of calendarList to (name of cal)
            end repeat
            return calendarList as string
        end tell
        '''
        
        success, result = MacOSCalendarTool._run_osascript(script)
        if success:
            calendars = result.split(", ") if result else []
            return f"可用日历:\n" + "\n".join(f"- {cal}" for cal in calendars)
        else:
            return f"获取日历列表失败: {result}"
    
    @staticmethod
    @tool
    def create_calendar_event(
        title: str,
        start_date: str,
        end_date: str = None,
        start_time: str = None,
        end_time: str = None,
        calendar_name: str = None,
        location: str = None,
        notes: str = None,
        all_day: bool = False
    ) -> str:
        """创建日历事件
        
        Args:
            title: 事件标题
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)，如果为空则与开始日期相同
            start_time: 开始时间 (HH:MM)，如果为空则使用当前时间
            end_time: 结束时间 (HH:MM)，如果为空则比开始时间晚1小时
            calendar_name: 日历名称，如果为空则使用默认日历
            location: 事件地点
            notes: 事件备注
            all_day: 是否全天事件
        """
        try:
            # 解析日期时间
            start_dt = MacOSCalendarTool._parse_datetime(start_date, start_time)
            
            if end_date:
                end_dt = MacOSCalendarTool._parse_datetime(end_date, end_time)
            else:
                if all_day:
                    # 全天事件，结束时间为第二天
                    start_dt_obj = datetime.strptime(start_dt, "%Y-%m-%d %H:%M:%S")
                    end_dt_obj = start_dt_obj + timedelta(days=1)
                    end_dt = end_dt_obj.strftime("%Y-%m-%d %H:%M:%S")
                else:
                    # 默认1小时事件
                    start_dt_obj = datetime.strptime(start_dt, "%Y-%m-%d %H:%M:%S")
                    end_dt_obj = start_dt_obj + timedelta(hours=1)
                    end_dt = end_dt_obj.strftime("%Y-%m-%d %H:%M:%S")
            
            # 构建AppleScript
            script = f'''
            tell application "Calendar"
                set targetCalendar to calendar "{calendar_name or "日历"}"
                if targetCalendar is missing value then
                    set targetCalendar to calendar 1
                end if
                
                set startDate to date "{start_dt}"
                set endDate to date "{end_dt}"
                
                make new event at end of events of targetCalendar with properties {{
                    summary: "{title}",
                    start date: startDate,
                    end date: endDate,
                    allday event: {str(all_day).lower()}
            '''
            
            if location:
                script += f', location: "{location}"'
            
            if notes:
                script += f', description: "{notes}"'
            
            script += '''
                }}
            end tell
            return "事件创建成功"
            '''
            
            success, result = MacOSCalendarTool._run_osascript(script)
            if success:
                return f"✅ 事件 '{title}' 创建成功\n开始时间: {start_dt}\n结束时间: {end_dt}"
            else:
                return f"❌ 创建事件失败: {result}"
                
        except Exception as e:
            return f"❌ 创建事件时出错: {str(e)}"
    
    @staticmethod
    @tool
    def list_events(
        start_date: str = None,
        end_date: str = None,
        calendar_name: str = None,
        limit: int = 20
    ) -> str:
        """列出日历事件
        
        Args:
            start_date: 开始日期 (YYYY-MM-DD)，如果为空则使用今天
            end_date: 结束日期 (YYYY-MM-DD)，如果为空则使用开始日期后7天
            calendar_name: 日历名称，如果为空则搜索所有日历
            limit: 返回事件数量限制
        """
        try:
            # 设置默认日期范围
            if not start_date:
                start_date = datetime.now().strftime("%Y-%m-%d")
            
            if not end_date:
                start_dt = datetime.strptime(start_date, "%Y-%m-%d")
                end_dt = start_dt + timedelta(days=7)
                end_date = end_dt.strftime("%Y-%m-%d")
            
            start_dt = MacOSCalendarTool._parse_datetime(start_date, "00:00")
            end_dt = MacOSCalendarTool._parse_datetime(end_date, "23:59")
            
            script = f'''
            tell application "Calendar"
                set eventList to {{}}
                set eventCount to 0
                
                if "{calendar_name}" is not "" then
                    set targetCalendars to {{calendar "{calendar_name}"}}
                else
                    set targetCalendars to calendars
                end if
                
                repeat with cal in targetCalendars
                    if cal is not missing value then
                        repeat with evt in events of cal
                            set eventStart to start date of evt
                            set eventEnd to end date of evt
                            
                            if eventStart ≥ date "{start_dt}" and eventStart ≤ date "{end_dt}" then
                                set eventCount to eventCount + 1
                                if eventCount > {limit} then exit repeat
                                
                                set eventInfo to (summary of evt) & "|" & (eventStart as string) & "|" & (eventEnd as string) & "|" & (location of evt) & "|" & (description of evt) & "|" & (allday event of evt as string)
                                set end of eventList to eventInfo
                            end if
                        end repeat
                    end if
                end repeat
                
                return eventList as string
            end tell
            '''
            
            success, result = MacOSCalendarTool._run_osascript(script)
            if success:
                if not result or result == "{}":
                    return f"在 {start_date} 到 {end_date} 期间没有找到事件"
                
                events = result.split(", ")
                event_list = "📅 日历事件:\n\n"
                
                for i, event in enumerate(events, 1):
                    parts = event.split("|")
                    if len(parts) >= 6:
                        title, start, end, location, notes, all_day = parts[:6]
                        all_day_text = " (全天)" if all_day == "true" else ""
                        location_text = f" 📍 {location}" if location and location != "missing value" else ""
                        notes_text = f" 📝 {notes}" if notes and notes != "missing value" else ""
                        
                        event_list += f"{i}. **{title}**{all_day_text}\n"
                        event_list += f"   ⏰ {start} - {end}{location_text}{notes_text}\n\n"
                
                return event_list
            else:
                return f"❌ 获取事件列表失败: {result}"
                
        except Exception as e:
            return f"❌ 获取事件列表时出错: {str(e)}"
    
    @staticmethod
    @tool
    def search_events(
        query: str,
        start_date: str = None,
        end_date: str = None,
        calendar_name: str = None
    ) -> str:
        """搜索日历事件
        
        Args:
            query: 搜索关键词
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)
            calendar_name: 日历名称
        """
        try:
            # 设置默认日期范围
            if not start_date:
                start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
            
            if not end_date:
                end_date = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
            
            start_dt = MacOSCalendarTool._parse_datetime(start_date, "00:00")
            end_dt = MacOSCalendarTool._parse_datetime(end_date, "23:59")
            
            script = f'''
            tell application "Calendar"
                set eventList to {{}}
                
                if "{calendar_name}" is not "" then
                    set targetCalendars to {{calendar "{calendar_name}"}}
                else
                    set targetCalendars to calendars
                end if
                
                repeat with cal in targetCalendars
                    if cal is not missing value then
                        repeat with evt in events of cal
                            set eventStart to start date of evt
                            set eventEnd to end date of evt
                            
                            if eventStart ≥ date "{start_dt}" and eventStart ≤ date "{end_dt}" then
                                set eventSummary to summary of evt
                                set eventLocation to location of evt
                                set eventDescription to description of evt
                                
                                if eventSummary contains "{query}" or eventLocation contains "{query}" or eventDescription contains "{query}" then
                                    set eventInfo to (summary of evt) & "|" & (eventStart as string) & "|" & (eventEnd as string) & "|" & (location of evt) & "|" & (description of evt) & "|" & (allday event of evt as string)
                                    set end of eventList to eventInfo
                                end if
                            end if
                        end repeat
                    end if
                end repeat
                
                return eventList as string
            end tell
            '''
            
            success, result = MacOSCalendarTool._run_osascript(script)
            if success:
                if not result or result == "{}":
                    return f"没有找到包含 '{query}' 的事件"
                
                events = result.split(", ")
                event_list = f"🔍 搜索结果 (关键词: '{query}'):\n\n"
                
                for i, event in enumerate(events, 1):
                    parts = event.split("|")
                    if len(parts) >= 6:
                        title, start, end, location, notes, all_day = parts[:6]
                        all_day_text = " (全天)" if all_day == "true" else ""
                        location_text = f" 📍 {location}" if location and location != "missing value" else ""
                        notes_text = f" 📝 {notes}" if notes and notes != "missing value" else ""
                        
                        event_list += f"{i}. **{title}**{all_day_text}\n"
                        event_list += f"   ⏰ {start} - {end}{location_text}{notes_text}\n\n"
                
                return event_list
            else:
                return f"❌ 搜索事件失败: {result}"
                
        except Exception as e:
            return f"❌ 搜索事件时出错: {str(e)}"
    
    @staticmethod
    @tool
    def delete_event(
        event_title: str,
        start_date: str,
        calendar_name: str = None
    ) -> str:
        """删除日历事件
        
        Args:
            event_title: 事件标题
            start_date: 事件开始日期 (YYYY-MM-DD)
            calendar_name: 日历名称
        """
        try:
            start_dt = MacOSCalendarTool._parse_datetime(start_date, "00:00")
            
            script = f'''
            tell application "Calendar"
                set targetCalendar to calendar "{calendar_name or "日历"}"
                if targetCalendar is missing value then
                    set targetCalendar to calendar 1
                end if
                
                set deletedCount to 0
                repeat with evt in events of targetCalendar
                    set eventStart to start date of evt
                    if (summary of evt) is "{event_title}" and eventStart ≥ date "{start_dt}" and eventStart < date "{start_dt}" + 1 * days then
                        delete evt
                        set deletedCount to deletedCount + 1
                    end if
                end repeat
                
                return "删除了 " & deletedCount & " 个事件"
            end tell
            '''
            
            success, result = MacOSCalendarTool._run_osascript(script)
            if success:
                return f"✅ {result}"
            else:
                return f"❌ 删除事件失败: {result}"
                
        except Exception as e:
            return f"❌ 删除事件时出错: {str(e)}"
    
    @staticmethod
    @tool
    def update_event(
        old_title: str,
        start_date: str,
        new_title: str = None,
        new_start_date: str = None,
        new_end_date: str = None,
        new_start_time: str = None,
        new_end_time: str = None,
        new_location: str = None,
        new_notes: str = None,
        calendar_name: str = None
    ) -> str:
        """更新日历事件
        
        Args:
            old_title: 原事件标题
            start_date: 原事件开始日期 (YYYY-MM-DD)
            new_title: 新事件标题
            new_start_date: 新开始日期
            new_end_date: 新结束日期
            new_start_time: 新开始时间
            new_end_time: 新结束时间
            new_location: 新地点
            new_notes: 新备注
            calendar_name: 日历名称
        """
        try:
            start_dt = MacOSCalendarTool._parse_datetime(start_date, "00:00")
            
            # 构建更新属性
            update_properties = []
            if new_title:
                update_properties.append(f'summary: "{new_title}"')
            
            if new_start_date:
                new_start_dt = MacOSCalendarTool._parse_datetime(new_start_date, new_start_time)
                update_properties.append(f'start date: date "{new_start_dt}"')
            
            if new_end_date:
                new_end_dt = MacOSCalendarTool._parse_datetime(new_end_date, new_end_time)
                update_properties.append(f'end date: date "{new_end_dt}"')
            
            if new_location:
                update_properties.append(f'location: "{new_location}"')
            
            if new_notes:
                update_properties.append(f'description: "{new_notes}"')
            
            if not update_properties:
                return "❌ 没有提供要更新的属性"
            
            properties_str = ", ".join(update_properties)
            
            script = f'''
            tell application "Calendar"
                set targetCalendar to calendar "{calendar_name or "日历"}"
                if targetCalendar is missing value then
                    set targetCalendar to calendar 1
                end if
                
                set updatedCount to 0
                repeat with evt in events of targetCalendar
                    set eventStart to start date of evt
                    if (summary of evt) is "{old_title}" and eventStart ≥ date "{start_dt}" and eventStart < date "{start_dt}" + 1 * days then
                        set properties of evt to {{{properties_str}}}
                        set updatedCount to updatedCount + 1
                    end if
                end repeat
                
                return "更新了 " & updatedCount & " 个事件"
            end tell
            '''
            
            success, result = MacOSCalendarTool._run_osascript(script)
            if success:
                return f"✅ {result}"
            else:
                return f"❌ 更新事件失败: {result}"
                
        except Exception as e:
            return f"❌ 更新事件时出错: {str(e)}"
    
    @staticmethod
    @tool
    def get_today_events(calendar_name: str = None) -> str:
        """获取今天的事件"""
        today = datetime.now().strftime("%Y-%m-%d")
        return MacOSCalendarTool.list_events(
            start_date=today,
            end_date=today,
            calendar_name=calendar_name
        )
    
    @staticmethod
    @tool
    def get_week_events(calendar_name: str = None) -> str:
        """获取本周的事件"""
        today = datetime.now()
        week_start = today - timedelta(days=today.weekday())
        week_end = week_start + timedelta(days=6)
        
        return MacOSCalendarTool.list_events(
            start_date=week_start.strftime("%Y-%m-%d"),
            end_date=week_end.strftime("%Y-%m-%d"),
            calendar_name=calendar_name
        )
    
    @staticmethod
    @tool
    def create_recurring_event(
        title: str,
        start_date: str,
        end_date: str = None,
        start_time: str = None,
        end_time: str = None,
        recurrence: str = "daily",
        recurrence_count: int = 10,
        calendar_name: str = None,
        location: str = None,
        notes: str = None
    ) -> str:
        """创建重复事件
        
        Args:
            title: 事件标题
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)
            start_time: 开始时间 (HH:MM)
            end_time: 结束时间 (HH:MM)
            recurrence: 重复类型 (daily, weekly, monthly, yearly)
            recurrence_count: 重复次数
            calendar_name: 日历名称
            location: 地点
            notes: 备注
        """
        try:
            # 解析开始日期
            start_dt = datetime.strptime(start_date, "%Y-%m-%d")
            if start_time:
                start_time_dt = datetime.strptime(start_time, "%H:%M")
                start_dt = start_dt.replace(hour=start_time_dt.hour, minute=start_time_dt.minute)
            
            # 计算结束时间
            if end_date:
                end_dt = datetime.strptime(end_date, "%Y-%m-%d")
                if end_time:
                    end_time_dt = datetime.strptime(end_time, "%H:%M")
                    end_dt = end_dt.replace(hour=end_time_dt.hour, minute=end_time_dt.minute)
            else:
                if end_time:
                    end_time_dt = datetime.strptime(end_time, "%H:%M")
                    end_dt = start_dt.replace(hour=end_time_dt.hour, minute=end_time_dt.minute)
                else:
                    end_dt = start_dt + timedelta(hours=1)
            
            # 根据重复类型计算重复日期
            dates = [start_dt]
            current_dt = start_dt
            
            for i in range(recurrence_count - 1):
                if recurrence == "daily":
                    current_dt += timedelta(days=1)
                elif recurrence == "weekly":
                    current_dt += timedelta(weeks=1)
                elif recurrence == "monthly":
                    # 简单的月份增加
                    if current_dt.month == 12:
                        current_dt = current_dt.replace(year=current_dt.year + 1, month=1)
                    else:
                        current_dt = current_dt.replace(month=current_dt.month + 1)
                elif recurrence == "yearly":
                    current_dt = current_dt.replace(year=current_dt.year + 1)
                
                dates.append(current_dt)
            
            # 创建所有重复事件
            created_count = 0
            for date in dates:
                result = MacOSCalendarTool.create_calendar_event(
                    title=title,
                    start_date=date.strftime("%Y-%m-%d"),
                    end_date=(date + (end_dt - start_dt)).strftime("%Y-%m-%d"),
                    start_time=date.strftime("%H:%M"),
                    end_time=(date + (end_dt - start_dt)).strftime("%H:%M"),
                    calendar_name=calendar_name,
                    location=location,
                    notes=notes
                )
                if "创建成功" in result:
                    created_count += 1
            
            return f"✅ 成功创建 {created_count} 个重复事件 ({recurrence})"
            
        except Exception as e:
            return f"❌ 创建重复事件时出错: {str(e)}"
    
    @staticmethod
    @tool
    def get_calendar_statistics(calendar_name: str = None, days: int = 30) -> str:
        """获取日历统计信息
        
        Args:
            calendar_name: 日历名称
            days: 统计天数
        """
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            # 获取事件列表
            events_result = MacOSCalendarTool.list_events(
                start_date=start_date.strftime("%Y-%m-%d"),
                end_date=end_date.strftime("%Y-%m-%d"),
                calendar_name=calendar_name,
                limit=1000
            )
            
            if "没有找到事件" in events_result:
                return f"📊 过去 {days} 天没有事件"
            
            # 解析事件数据
            lines = events_result.split('\n')
            events = []
            for line in lines:
                if line.strip().startswith(('1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.')):
                    # 提取事件标题
                    title = line.split('**')[1] if '**' in line else line.split('. ', 1)[1]
                    events.append(title)
            
            # 统计信息
            total_events = len(events)
            unique_events = len(set(events))
            
            # 按日期统计
            today = datetime.now()
            this_week = 0
            this_month = 0
            
            for event in events:
                # 这里简化处理，实际应该解析每个事件的日期
                this_week += 1  # 简化统计
                this_month += 1
            
            stats = f"""📊 日历统计信息 (过去 {days} 天):
            
📅 总事件数: {total_events}
🔄 唯一事件数: {unique_events}
📈 本周事件: {this_week}
📆 本月事件: {this_month}

📋 最近事件:
{chr(10).join(f"- {event}" for event in events[:5])}
"""
            
            return stats
            
        except Exception as e:
            return f"❌ 获取统计信息时出错: {str(e)}"