# 🐱 Neko API —— 桌面信息看板后端

为 ESP32 RLCD 桌面信息看板提供数据接口的 Vercel 云函数。

## 功能

| 接口 | 说明 | 数据源 |
|------|------|--------|
| `GET /neko_data` | 返回综合 JSON 数据 | DeepSeek API + OpenWeatherMap + 内置 |

返回格式详见 [`NEKO_API_SPEC.md`](../NEKO_API_SPEC.md)。

---

## 部署到 Vercel（免费）

### 前置准备

1. **注册 Vercel 账号** → https://vercel.com（用 GitHub 登录最快）
2. **注册 OpenWeatherMap 免费账号**（可选，不配也能用模拟数据）
   - 去 https://openweathermap.org/api → Sign Up → API Keys
   - 免费的 Current Weather Data API 即可，每分钟60次调用
3. **准备 DeepSeek API Key**（可选，不配也能显示默认余额）
   - 去 https://platform.deepseek.com → API Keys 获取

### 一键部署

**方法一：GitHub 推送（推荐）**

```bash
# 1. 在 GitHub 创建新仓库（比如 neko-api）
# 2. 在本地项目目录执行：
cd neko-api
git init
git add .
git commit -m "init"
git remote add origin https://github.com/你的用户名/neko-api.git
git push -u origin main

# 3. 在 Vercel Dashboard → Add New Project → 导入这个仓库
# 4. 在项目 Settings → Environment Variables 中添加（见下方）
# 5. Deploy 即可
```

**方法二：Vercel CLI 直接部署**

```bash
# 安装 Vercel CLI
npm i -g vercel

# 在项目目录执行
cd neko-api
vercel

# 按照提示登录、部署
```

### 配置环境变量

部署后，在 Vercel 项目 Settings → Environment Variables 中添加：

| 变量名 | 必填？ | 说明 | 示例 |
|--------|:------:|------|------|
| `DEEPSEEK_API_KEY` | ❌ | DeepSeek API Key（不填则余额显示50.00） | `sk-xxxxxxxx` |
| `WEATHER_API_KEY` | ❌ | OpenWeatherMap API Key（不填则用模拟天气） | `abc123...` |
| `WEATHER_CITY` | ❌ | 城市名（默认 Shanghai） | `Shanghai` |
| `WEATHER_COUNTRY` | ❌ | 国家码（默认 CN） | `CN` |

### 部署完成

获得 Vercel 域名，例如：
```
https://neko-api.vercel.app
```

测试：
```bash
curl https://neko-api.vercel.app/neko_data
```

然后在看板的 `config.h` 中修改：
```cpp
#define NEKO_API_URL "https://neko-api.vercel.app/neko_data"
```

重新编译烧录 ESP32 即可！

---

## 本地开发测试

```bash
# 确保有 Python 3
python api/neko_data.py

# 会打印测试 JSON，验证数据格式
```

如果要本地启动 HTTP 服务测试：
```bash
# 用 Python 内置 HTTP server + 本项目的 WSGI 接口调试
# 或使用 gunicorn（需安装）：
# pip install gunicorn
# gunicorn api.neko_data:application --bind 0.0.0.0:5000
# curl http://localhost:5000/neko_data
```

---

## 项目结构

```
neko-api/
├── vercel.json           # Vercel 部署配置
├── requirements.txt      # Python 依赖（本项目的依赖全为内置库）
├── .env.example          # 环境变量模板
├── api/
│   ├── __init__.py
│   └── neko_data.py      # 核心 API 逻辑 (WSGI)
└── README.md
```
