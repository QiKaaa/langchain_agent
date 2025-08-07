# 工具注册中心（tools/__init__.py）
from .weather_tools import get_current_weather, get_weather_forecast

def register_tools(tool_categories=["default"]):
    """
    根据指定的工具类别注册并返回工具列表
    
    参数:
    tool_categories -- 工具类别列表，如["weather", "default"]
    
    返回:
    已注册的工具列表
    """
    TOOL_CATEGORIES = {
        "weather": [get_current_weather, get_weather_forecast],
        "default": [get_current_weather, get_weather_forecast]  # 默认使用天气工具作为示例
    }
    
    registered_tools = []
    for category in tool_categories:
        if category in TOOL_CATEGORIES:
            registered_tools.extend(TOOL_CATEGORIES[category])
    
    return registered_tools
