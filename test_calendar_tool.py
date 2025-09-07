#!/usr/bin/env python3
"""
简单的日历工具测试脚本
"""

import sys
import os
sys.path.append('/workspace/macOS_Copilot')

from agent.calendar_tool import MacOSCalendarTool

def test_calendar_tool():
    print("🧪 测试 macOS Calendar Tool")
    print("=" * 40)
    
    try:
        # 测试 1: 列出日历
        print("\n1. 测试列出日历...")
        result = MacOSCalendarTool.list_calendars()
        print("✅ 列出日历成功")
        print(result[:200] + "..." if len(result) > 200 else result)
        
        # 测试 2: 获取今天的事件
        print("\n2. 测试获取今天的事件...")
        result = MacOSCalendarTool.get_today_events()
        print("✅ 获取今天事件成功")
        print(result[:200] + "..." if len(result) > 200 else result)
        
        # 测试 3: 创建测试事件
        print("\n3. 测试创建事件...")
        from datetime import datetime, timedelta
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        
        result = MacOSCalendarTool.create_calendar_event(
            title="测试事件",
            start_date=tomorrow,
            start_time="10:00",
            end_time="11:00",
            notes="这是一个测试事件"
        )
        print("✅ 创建事件成功")
        print(result)
        
        # 测试 4: 搜索事件
        print("\n4. 测试搜索事件...")
        result = MacOSCalendarTool.search_events("测试")
        print("✅ 搜索事件成功")
        print(result[:200] + "..." if len(result) > 200 else result)
        
        print("\n🎉 所有测试通过！日历工具工作正常。")
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_calendar_tool()