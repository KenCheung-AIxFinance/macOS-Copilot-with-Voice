#!/usr/bin/env python3
"""
macOS Calendar Tool 使用示例

这个脚本演示了如何使用 macOS 日历管理工具的各种功能。
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.calendar_tool import MacOSCalendarTool
from datetime import datetime, timedelta

def main():
    print("🗓️  macOS Calendar Tool 示例")
    print("=" * 50)
    
    # 1. 列出所有日历
    print("\n1. 获取可用日历列表:")
    print(MacOSCalendarTool.list_calendars())
    
    # 2. 创建单个事件
    print("\n2. 创建单个事件:")
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    result = MacOSCalendarTool.create_calendar_event(
        title="团队会议",
        start_date=tomorrow,
        start_time="14:00",
        end_time="15:00",
        location="会议室A",
        notes="讨论项目进度"
    )
    print(result)
    
    # 3. 创建全天事件
    print("\n3. 创建全天事件:")
    next_week = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
    result = MacOSCalendarTool.create_calendar_event(
        title="公司年会",
        start_date=next_week,
        all_day=True,
        location="会议中心",
        notes="年度总结大会"
    )
    print(result)
    
    # 4. 获取今天的事件
    print("\n4. 获取今天的事件:")
    print(MacOSCalendarTool.get_today_events())
    
    # 5. 获取本周的事件
    print("\n5. 获取本周的事件:")
    print(MacOSCalendarTool.get_week_events())
    
    # 6. 搜索事件
    print("\n6. 搜索包含'会议'的事件:")
    print(MacOSCalendarTool.search_events("会议"))
    
    # 7. 创建重复事件
    print("\n7. 创建重复事件 (每日站立会议):")
    today = datetime.now().strftime("%Y-%m-%d")
    result = MacOSCalendarTool.create_recurring_event(
        title="每日站立会议",
        start_date=today,
        start_time="09:00",
        end_time="09:30",
        recurrence="daily",
        recurrence_count=5,
        location="会议室B",
        notes="每日项目同步"
    )
    print(result)
    
    # 8. 获取日历统计
    print("\n8. 获取日历统计信息:")
    print(MacOSCalendarTool.get_calendar_statistics(days=7))
    
    # 9. 列出指定日期范围的事件
    print("\n9. 列出未来一周的事件:")
    start_date = datetime.now().strftime("%Y-%m-%d")
    end_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
    print(MacOSCalendarTool.list_events(start_date=start_date, end_date=end_date))
    
    # 10. 更新事件
    print("\n10. 更新事件:")
    result = MacOSCalendarTool.update_event(
        old_title="团队会议",
        start_date=tomorrow,
        new_title="重要团队会议",
        new_location="会议室C",
        new_notes="更新：讨论新项目需求"
    )
    print(result)
    
    # 11. 删除事件
    print("\n11. 删除事件:")
    result = MacOSCalendarTool.delete_event(
        event_title="重要团队会议",
        start_date=tomorrow
    )
    print(result)

def interactive_demo():
    """交互式演示"""
    print("\n🎯 交互式日历管理演示")
    print("=" * 50)
    
    while True:
        print("\n请选择操作:")
        print("1. 查看所有日历")
        print("2. 创建事件")
        print("3. 查看今天的事件")
        print("4. 查看本周的事件")
        print("5. 搜索事件")
        print("6. 创建重复事件")
        print("7. 获取统计信息")
        print("8. 更新事件")
        print("9. 删除事件")
        print("0. 退出")
        
        choice = input("\n请输入选择 (0-9): ").strip()
        
        if choice == "0":
            print("👋 再见!")
            break
        elif choice == "1":
            print(MacOSCalendarTool.list_calendars())
        elif choice == "2":
            create_event_interactive()
        elif choice == "3":
            print(MacOSCalendarTool.get_today_events())
        elif choice == "4":
            print(MacOSCalendarTool.get_week_events())
        elif choice == "5":
            search_interactive()
        elif choice == "6":
            create_recurring_interactive()
        elif choice == "7":
            print(MacOSCalendarTool.get_calendar_statistics())
        elif choice == "8":
            update_event_interactive()
        elif choice == "9":
            delete_event_interactive()
        else:
            print("❌ 无效选择，请重试")

def create_event_interactive():
    """交互式创建事件"""
    print("\n📝 创建新事件")
    title = input("事件标题: ").strip()
    if not title:
        print("❌ 事件标题不能为空")
        return
    
    start_date = input("开始日期 (YYYY-MM-DD): ").strip()
    if not start_date:
        print("❌ 开始日期不能为空")
        return
    
    start_time = input("开始时间 (HH:MM，可选): ").strip() or None
    end_time = input("结束时间 (HH:MM，可选): ").strip() or None
    location = input("地点 (可选): ").strip() or None
    notes = input("备注 (可选): ").strip() or None
    
    all_day = input("是否全天事件? (y/N): ").strip().lower() == 'y'
    
    result = MacOSCalendarTool.create_calendar_event(
        title=title,
        start_date=start_date,
        start_time=start_time,
        end_time=end_time,
        location=location,
        notes=notes,
        all_day=all_day
    )
    print(result)

def search_interactive():
    """交互式搜索事件"""
    print("\n🔍 搜索事件")
    query = input("搜索关键词: ").strip()
    if not query:
        print("❌ 搜索关键词不能为空")
        return
    
    start_date = input("开始日期 (YYYY-MM-DD，可选): ").strip() or None
    end_date = input("结束日期 (YYYY-MM-DD，可选): ").strip() or None
    
    result = MacOSCalendarTool.search_events(query, start_date, end_date)
    print(result)

def create_recurring_interactive():
    """交互式创建重复事件"""
    print("\n🔄 创建重复事件")
    title = input("事件标题: ").strip()
    if not title:
        print("❌ 事件标题不能为空")
        return
    
    start_date = input("开始日期 (YYYY-MM-DD): ").strip()
    if not start_date:
        print("❌ 开始日期不能为空")
        return
    
    start_time = input("开始时间 (HH:MM，可选): ").strip() or None
    end_time = input("结束时间 (HH:MM，可选): ").strip() or None
    
    print("重复类型: daily, weekly, monthly, yearly")
    recurrence = input("重复类型 (daily): ").strip() or "daily"
    
    try:
        recurrence_count = int(input("重复次数 (10): ").strip() or "10")
    except ValueError:
        recurrence_count = 10
    
    location = input("地点 (可选): ").strip() or None
    notes = input("备注 (可选): ").strip() or None
    
    result = MacOSCalendarTool.create_recurring_event(
        title=title,
        start_date=start_date,
        start_time=start_time,
        end_time=end_time,
        recurrence=recurrence,
        recurrence_count=recurrence_count,
        location=location,
        notes=notes
    )
    print(result)

def update_event_interactive():
    """交互式更新事件"""
    print("\n✏️  更新事件")
    old_title = input("原事件标题: ").strip()
    if not old_title:
        print("❌ 原事件标题不能为空")
        return
    
    start_date = input("原事件开始日期 (YYYY-MM-DD): ").strip()
    if not start_date:
        print("❌ 开始日期不能为空")
        return
    
    print("\n请输入要更新的字段 (留空表示不更新):")
    new_title = input("新标题: ").strip() or None
    new_start_date = input("新开始日期 (YYYY-MM-DD): ").strip() or None
    new_start_time = input("新开始时间 (HH:MM): ").strip() or None
    new_end_time = input("新结束时间 (HH:MM): ").strip() or None
    new_location = input("新地点: ").strip() or None
    new_notes = input("新备注: ").strip() or None
    
    result = MacOSCalendarTool.update_event(
        old_title=old_title,
        start_date=start_date,
        new_title=new_title,
        new_start_date=new_start_date,
        new_start_time=new_start_time,
        new_end_time=new_end_time,
        new_location=new_location,
        new_notes=new_notes
    )
    print(result)

def delete_event_interactive():
    """交互式删除事件"""
    print("\n🗑️  删除事件")
    event_title = input("事件标题: ").strip()
    if not event_title:
        print("❌ 事件标题不能为空")
        return
    
    start_date = input("事件开始日期 (YYYY-MM-DD): ").strip()
    if not start_date:
        print("❌ 开始日期不能为空")
        return
    
    confirm = input(f"确认删除事件 '{event_title}'? (y/N): ").strip().lower()
    if confirm != 'y':
        print("❌ 取消删除")
        return
    
    result = MacOSCalendarTool.delete_event(event_title, start_date)
    print(result)

if __name__ == "__main__":
    try:
        # 运行基本演示
        main()
        
        # 询问是否运行交互式演示
        print("\n" + "=" * 50)
        run_interactive = input("是否运行交互式演示? (y/N): ").strip().lower()
        if run_interactive == 'y':
            interactive_demo()
            
    except KeyboardInterrupt:
        print("\n\n👋 程序被用户中断")
    except Exception as e:
        print(f"\n❌ 程序出错: {e}")
        import traceback
        traceback.print_exc()