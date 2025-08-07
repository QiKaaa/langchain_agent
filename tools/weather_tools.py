# weather_tools.py
from langchain.tools import tool
from pydantic import BaseModel, Field
import requests
from typing import List, Dict, Optional

class TencentWeatherClient:
    """腾讯天气 API 客户端封装"""
    CITY_API_URL = "https://wis.qq.com/city/like" 
    WEATHER_API_URL = "https://wis.qq.com/weather/common"  
    def __init__(self):
        # 这里可以添加缓存或其他初始化逻辑
        pass
    
    def _get_city_info(self, city_name: str) -> Dict:
        """获取城市信息（省、市、区县）"""
        try:
            response = requests.get(
                self.CITY_API_URL,
                params={"source": "pc", "city": city_name},
                timeout=5
            )
            response.raise_for_status()
            city_data = response.json()

            if not city_data.get("data"):
                return {"error": f"未找到匹配的城市: {city_name}"}

            # 取第一个匹配的城市
            try:
                city_info = next(iter(city_data["data"].items()))
                city_code, full_name = city_info
                province, city, country = self.parse_city_info(full_name)
                
                # 确保省市名称不为空
                if not province:
                    province = city_name
                if not city:
                    city = city_name
                
                return {
                    "province": province,
                    "city": city,
                    "country": country,
                    "city_code": city_code
                }
            except (StopIteration, ValueError) as e:
                # 如果无法解析城市信息，使用输入的城市名称作为默认值
                return {
                    "province": city_name,
                    "city": city_name,
                    "country": "",
                    "city_code": city_name
                }
            
        except requests.exceptions.RequestException as e:
            return {"error": f"获取城市信息失败: {str(e)}"}
    
    def _get_weather_data(self, city_name: str, weather_types: List[str]) -> Dict:
        """获取天气数据"""
        # 1. 获取城市编码
        city_info = self._get_city_info(city_name)
        if "error" in city_info:
            return city_info
        
        # 2. 获取天气数据
        province, city, country = city_info["province"], city_info["city"], city_info["country"]
        
        params = {
            "source": "pc",
            "province": province,
            "city": city,
            "country": country if country else "",
            "weather_type": "|".join(weather_types)
        }
        
        try:
            response = requests.get(self.WEATHER_API_URL, params=params, timeout=10)
            response.raise_for_status()
            weather_data = response.json()
            
            if weather_data["status"] != 200:
                return {"error": weather_data.get("message", "获取天气数据失败")}
            
            # 手动将省市信息添加到返回的数据中
            data = weather_data["data"]
            
            # 为observe添加省市信息
            if "observe" in data and isinstance(data["observe"], dict):
                data["observe"]["province"] = province
                data["observe"]["city"] = city
            
            # 为forecast_24h添加省市信息
            if "forecast_24h" in data and isinstance(data["forecast_24h"], dict):
                for day_key, day_data in data["forecast_24h"].items():
                    if isinstance(day_data, dict):
                        day_data["province"] = province
                        day_data["city"] = city
            
            return data
            
        except requests.exceptions.RequestException as e:
            return {"error": f"获取天气数据失败: {str(e)}"}
            
    @staticmethod
    def parse_city_info(full_name: str) -> tuple:
        """
        解析城市完整名称，返回省、市、区县
        参数:
        full_name -- 城市完整名称，如"山东, 临沂, 兰山"
        返回:
        (province, city, country) 元组
        """
        if not full_name:
            return "", "", ""
            
        parts = [part.strip() for part in full_name.split(",")]
        if len(parts) == 3:
            return parts[0], parts[1], parts[2]
        elif len(parts) == 2:
            return parts[0], parts[1], ""
        elif len(parts) == 1:
            return parts[0], parts[0], ""
        else:
            return "", "", ""
            
    @staticmethod
    def format_time(time_str: str) -> str:
        """
        格式化时间字符串 (202505221625 -> 2025-05-22 16:25)
        """
        if len(time_str) == 12:
            return f"{time_str[:4]}-{time_str[4:6]}-{time_str[6:8]} {time_str[8:10]}:{time_str[10:12]}"
        return time_str

# 创建共享客户端实例
weather_client = TencentWeatherClient()

# 当前天气工具
@tool
def get_current_weather(
    city: str = Field(description="需要查询当前天气的城市名称", examples=['北京', '深圳市南山区'])
) -> str:
    """
    获取指定城市的实时天气信息。该工具使用腾讯天气API，提供最新的气象数据。 
    参数:
    city: 城市名称（支持具体区县名称）    
    返回:
    包含当前天气状况、温度、湿度、气压、风向等信息的格式化字符串
    """
    # 获取实时天气数据
    weather_data = weather_client._get_weather_data(city, ["observe"])
    
    # 错误处理
    if "error" in weather_data:
        return f"⚠️ 当前天气查询失败: {weather_data['error']}"
    
    # 格式化结果
    return format_current_weather(weather_data)

def format_current_weather(weather_data: Dict) -> str:
    """格式化实时天气信息"""
    if 'observe' not in weather_data:
        return "⚠️ 未获取到当前天气数据"
        
    obs = weather_data['observe']
    
    # 确保省市名称不为空
    province = obs.get('province', '')
    city = obs.get('city', '')
    location = f"{province}{city}" if province and city else "未知位置"
    
    return (
        f"📍 {location} 当前天气:\n"
        f"🌡️ 温度: {obs.get('degree', 'N/A')}°C | ☁️ 天气: {obs.get('weather', 'N/A')}\n"
        f"💧 湿度: {obs.get('humidity', 'N/A')}% | 🌬️ 风向: {obs.get('wind_direction_name', 'N/A')} {obs.get('wind_power', 'N/A')}级\n"
        f"🌀 气压: {obs.get('pressure', 'N/A')} hPa\n"
        f"🕒 更新时间: {weather_client.format_time(obs.get('update_time', 'N/A'))}"
    )

# 天气预报工具

@tool
def get_weather_forecast(
    city: str = Field(description="需要查询天气预报的城市名称", examples=['北京', '深圳市南山区']),
    days: int = Field(7, description="预报天数，默认7天，最大支持7天", ge=1, le=7)
) -> str:
    """
    获取指定城市的天气预报信息。该工具使用腾讯天气API，提供未来几天的天气预测。
    参数:
    city: 城市名称（支持具体区县名称）
    days: 预报天数，默认7天，最大支持7天
    返回:
    包含未来天气预报的格式化字符串，包括日期、天气状况、温度和风向等信息
    """
    # 获取天气预报数据
    weather_data = weather_client._get_weather_data(city, ["forecast_24h"])
    
    # 错误处理
    if "error" in weather_data:
        return f"⚠️ 天气预报查询失败: {weather_data['error']}"
    
    # 格式化结果
    return format_weather_forecast(weather_data, days)

def format_weather_forecast(weather_data: Dict, forecast_days: int = 7) -> str:
    """格式化天气预报信息"""
    if 'forecast_24h' not in weather_data:
        return "⚠️ 未获取到天气预报数据"
        
    forecast = weather_data['forecast_24h']
    
    # 获取城市名称
    if not forecast:
        return "⚠️ 未获取到天气预报数据"
        
    first_day = next(iter(forecast.values()))
    province = first_day.get("province", "")
    city = first_day.get("city", "")
    
    # 确保省市名称不为空
    location = f"{province}{city}" if province and city else "未知位置"
    
    # 排序确保按日期顺序
    sorted_days = sorted(
        forecast.items(), 
        key=lambda x: x[1]['time'] if 'time' in x[1] else x[0]
    )[:forecast_days]
    
    result = [f"📍 {location} 未来{forecast_days}天天气预报:"]
    
    for key, day_data in sorted_days:
        result.append(
            f"\n📅 {day_data['time']}:\n"
            f"🌞 白天: {day_data['day_weather']} | 温度: {day_data['max_degree']}°C\n"
            f"🌙 夜间: {day_data['night_weather']} | 温度: {day_data['min_degree']}°C\n"
            f"💨 风向: 白天{day_data['day_wind_direction']}{day_data['day_wind_power']}级, "
            f"夜间{day_data['night_wind_direction']}{day_data['night_wind_power']}级"
        )
    
    return "\n".join(result)

# 工具集
weather_tools = [
    get_current_weather,
    get_weather_forecast
]