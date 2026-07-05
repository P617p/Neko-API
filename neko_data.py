"""
Neko API - 桌面信息看板数据接口

数据来源:
  - DeepSeek 用量/余额: 从 Neko 维护的 GitHub Gist 获取（每小时更新）
  - 天气: OpenWeatherMap API（如需模拟数据可不配 Key）
  - 时间: 本地时钟
  - 问候语: 内置池

端点: GET /neko_data
返回: JSON (UTF-8)

部署: Vercel (WSGI) 或本地 Python
"""
import json
import os
import random
import ssl
import sys
from urllib.request import Request, urlopen
from datetime import datetime

# ============================================================
# 配置 - 从环境变量读取 (Vercel 项目设置中配置)
# ============================================================

# Neko Gist 地址（由 Neko 每小时自动更新 DeepSeek 用量数据）
NEKO_GIST_URL = os.environ.get(
    "NEKO_GIST_URL",
    "https://gist.githubusercontent.com/P617p/d709f8d17268654f4cccf8a51ea89da7/raw/neko_data.json",
)

# OpenWeatherMap
WEATHER_API_KEY = os.environ.get("WEATHER_API_KEY", "")
WEATHER_CITY    = os.environ.get("WEATHER_CITY", "Shanghai")
WEATHER_COUNTRY = os.environ.get("WEATHER_COUNTRY", "CN")

# ============================================================
# 问候语池
# ============================================================
GREETINGS = [
    "主人早上好！今天也要元气满满哦！(ฅ´ω`ฅ)",
    "ニャ~ 今天天气不错呢！",
    "加油搬砖！为了更好的明天！💪",
    "辛苦一天啦！好好休息喵～",
    "主人，该看看股票了喵~ 📈",
    "今天也要做个开心的打工人！(◕‿◕✿)",
    "ニャンニャン~ 主人有什么吩咐？",
    "工作再忙也要记得摸摸鱼哦~ 🐟",
    "盯盘要紧，但别忘了喝水哦主人！",
    "收工啦！主人今天也辛苦了！✨",
    "晚安喵~ 祝主人好梦 (ᴗ˳ᴗ)💤",
    "开盘啦开盘啦！今天会涨吗？🤔",
    "主人专心工作，我帮你盯着盘！",
    "ニャ~ 今天想吃什么好吃的？",
]

# ============================================================
# HTTP 请求辅助
# ============================================================

ssl_ctx = ssl.create_default_context()


def http_get(url, headers=None, timeout=10):
    req = Request(url)
    if headers:
        for k, v in headers.items():
            req.add_header(k, v)
    try:
        with urlopen(req, timeout=timeout, context=ssl_ctx) as resp:
            return resp.read().decode("utf-8")
    except Exception as ex:
        return None


# ============================================================
# DeepSeek 数据 — 从 Gist 获取
# ============================================================

def fetch_deepseek_data():
    """
    从 Neko 维护的 Gist 获取 DeepSeek 用量数据。
    Gist 由 Neko 每小时自动更新，数据来自 AstrBot 和 DeepSeek API。
    """
    try:
        resp = http_get(NEKO_GIST_URL, timeout=15)
        if not resp:
            raise ValueError("Empty response")

        data = json.loads(resp)
        ds = data.get("deepseek")
        if ds and isinstance(ds, dict):
            return {
                "dailyTokens":   ds.get("dailyTokens"),
                "cacheHitRate":  ds.get("cacheHitRate"),
                "requestCount":  ds.get("requestCount"),
                "cost":          ds.get("cost") or ds.get("dailyCost"),
                "balance":       ds.get("balance"),
            }

        raise ValueError("deepseek field missing or invalid")
    except Exception as ex:
        return {
            "dailyTokens": None,
            "cacheHitRate": None,
            "requestCount": None,
            "cost": None,
            "balance": None,
        }


# ============================================================
# 天气数据 — 从 OpenWeatherMap 获取
# ============================================================

def fetch_weather_data():
    if not WEATHER_API_KEY:
        return {
            "temperature": _mock_temp(),
            "description": _mock_weather_desc(),
            "warning": "",
            "humidity": random.randint(40, 85),
        }

    url = (
        f"https://api.openweathermap.org/data/2.5/weather"
        f"?q={WEATHER_CITY},{WEATHER_COUNTRY}"
        f"&appid={WEATHER_API_KEY}&units=metric&lang=zh_cn"
    )
    try:
        resp = http_get(url)
        if not resp:
            raise ValueError("Empty response")

        data = json.loads(resp)
        return {
            "temperature": round(data["main"]["temp"], 1),
            "description": data["weather"][0]["description"],
            "warning":     _detect_warning(data),
            "humidity":    data["main"]["humidity"],
        }
    except Exception:
        return {
            "temperature": _mock_temp(),
            "description": _mock_weather_desc(),
            "warning": "",
            "humidity": random.randint(40, 85),
        }


def _detect_warning(wd):
    main = wd.get("main", {})
    weather = wd.get("weather", [{}])[0]
    wind = wd.get("wind", {})

    temp, ws, wid, vis = (
        main.get("temp", 20),
        wind.get("speed", 0),
        weather.get("id", 800),
        wd.get("visibility", 10000),
    )
    warns = []

    if ws >= 17.2:  warns.append(f"⚡大风预警：当前风速{ws}m/s（8级），请注意安全")
    elif ws >= 10.8: warns.append(f"💨大风提示：当前风速{ws}m/s（6级），注意防风")
    if 200 <= wid < 300: warns.append("⛈️ 雷暴预警：请尽量避免户外活动")
    if wid in (502, 503, 504): warns.append("🌊 暴雨预警：降水量大，注意防汛")
    if 511 <= wid < 600: warns.append("❄️ 冻雨预警：路面湿滑，注意出行安全")
    if temp >= 37: warns.append("🔥 高温红色预警：气温37°C+，注意防暑")
    elif temp >= 35: warns.append("⚡ 高温橙色预警：气温35°C+，减少户外活动")
    if temp <= -10: warns.append("🥶 寒潮预警：气温-10°C以下，注意保暖")
    if vis < 500: warns.append("🌫️ 浓雾预警：能见度低于500米，谨慎出行")
    elif vis < 1000: warns.append("🌫️ 大雾预警：能见度低于1公里，注意出行安全")

    return "；".join(warns) if warns else ""


def _mock_temp():
    h = datetime.now().hour
    if 6 <= h < 10:   return round(random.uniform(18, 22), 1)
    if 10 <= h < 14:  return round(random.uniform(22, 28), 1)
    if 14 <= h < 18:  return round(random.uniform(24, 30), 1)
    if 18 <= h < 22:  return round(random.uniform(20, 25), 1)
    return round(random.uniform(16, 20), 1)


def _mock_weather_desc():
    return random.choice(["晴", "多云", "阴", "小雨", "微风"])


# ============================================================
# 日历 & 问候语
# ============================================================

def fetch_calendar():
    now = datetime.now()
    return {
        "year": now.year, "month": now.month, "day": now.day,
        "hour": now.hour, "minute": now.minute, "second": now.second,
        "weekday": now.isoweekday() % 7,
    }


def fetch_greeting():
    return random.choice(GREETINGS)


# ============================================================
# 响应组装
# ============================================================

def build_response():
    return {
        "deepseek": fetch_deepseek_data(),
        "weather":  fetch_weather_data(),
        "calendar": fetch_calendar(),
        "greeting": fetch_greeting(),
    }


# ============================================================
# WSGI 接口 (Vercel)
# ============================================================

def application(environ, start_response):
    # 接受所有路径（路由由 vercel.json 控制）
    method = environ.get("REQUEST_METHOD", "GET")

    if method != "GET":
        body = json.dumps({"error": "Method Not Allowed"}, ensure_ascii=False)
        start_response("405 Method Not Allowed", [("Content-Type", "application/json; charset=utf-8")])
        return [body.encode("utf-8")]

    response = build_response()
    body = json.dumps(response, ensure_ascii=False, indent=2)
    headers = [
        ("Content-Type", "application/json; charset=utf-8"),
        ("Cache-Control", "no-store, max-age=0"),
        ("Access-Control-Allow-Origin", "*"),
    ]
    start_response("200 OK", headers)
    return [body.encode("utf-8")]


# ============================================================
# 入口
# ============================================================

if __name__ == "__main__":
    data = build_response()
    sys.stdout.buffer.write(
        json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
    )
    sys.stdout.buffer.write(b"\n")
