# main.py
"""
天气查询应用主入口
功能：用户输入城市名称后，输出该城市的当前天气和天气预报
"""

import os
import sys

# 添加当前目录到Python路径，确保能够正确导入模块
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from config.config import API_KEYS, DEFAULT_TOOL_CATEGORIES
from tools.weather_tools import get_current_weather, get_weather_forecast
from agent.main_agent import AgentManager

def print_welcome():
    """打印欢迎信息"""
    print("\n" + "="*50)
    print("🌤️  欢迎使用天气查询系统  🌤️")
    print("="*50)
    print("📍 输入城市名称查询天气")
    print("📅 支持当前天气和未来7天天气预报")
    print("❓ 输入 'help' 获取帮助")
    print("❌ 输入 'exit' 退出程序")
    print("="*50 + "\n")

def print_help():
    """打印帮助信息"""
    print("\n" + "-"*50)
    print("📚 帮助信息")
    print("-"*50)
    print("1. 直接输入城市名称查询当前天气，如：'北京'")
    print("2. 输入'城市名称 预报'查询天气预报，如：'上海 预报'")
    print("3. 输入'城市名称 预报 天数'查询指定天数的天气预报，如：'广州 预报 3'")
    print("-"*50 + "\n")

def check_api_key():
    """检查API密钥是否已配置"""
    if API_KEYS["DEEPSEEK"] == "your_deepseek_api_key_here":
        print("⚠️ 警告：DeepSeek API密钥未配置")
        print("请在config/config.py文件中设置有效的API密钥")
        return False
    return True

def direct_weather_query(query):
    """直接调用天气工具进行查询，不使用代理"""
    parts = query.strip().split()
    city_name = parts[0]
    
    try:
        # 判断是查询当前天气还是天气预报
        if len(parts) > 1 and parts[1] == "预报":
            days = 7  # 默认7天
            if len(parts) > 2 and parts[2].isdigit():
                days = min(int(parts[2]), 7)  # 最多7天
            
            # 使用invoke方法调用工具
            result = get_weather_forecast.invoke({"city": city_name, "days": days})
        else:
            # 使用invoke方法调用工具
            result = get_current_weather.invoke({"city": city_name})
        
        return result
    except Exception as e:
        print(f"调用天气工具时发生错误: {str(e)}")
        # 返回一个友好的错误信息
        return f"⚠️ 查询天气失败: 无法获取{city_name}的天气信息，请检查城市名称是否正确。"

def main():
    """主函数"""
    print_welcome()
    
    api_configured = check_api_key()
    
    while True:
        try:
            user_input = input("\n🔍 请输入城市名称: ").strip()
            
            # 处理特殊命令
            if user_input.lower() in ["exit", "quit", "q", "退出"]:
                print("👋 感谢使用，再见！")
                break
            elif user_input.lower() in ["help", "h", "帮助", "?"]:
                print_help()
                continue
            elif not user_input:
                continue
            
            print("\n⏳ 正在查询天气信息...\n")
            
            # 直接调用天气工具进行查询
            result = direct_weather_query(user_input)
            print(result)
            
            if api_configured:
                agent = AgentManager(API_KEYS, DEFAULT_TOOL_CATEGORIES)
                response = agent.run_agent(f"查询{user_input}的天气")
                print("\n🤖 代理回复:")
                print(response["output"])
                print(f"\n🔧 使用的工具: {response['used_tools']}")
            
        except KeyboardInterrupt:
            print("\n\n👋 程序被中断，感谢使用！")
            break
        except Exception as e:
            print(f"\n❌ 发生错误: {str(e)}")
            print("请检查输入是否正确，或尝试其他城市名称")

if __name__ == "__main__":
    main()