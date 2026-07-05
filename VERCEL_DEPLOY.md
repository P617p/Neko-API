# Vercel 部署教程（已有帐号版）

以下每一步都配有操作指引，照着做就行！

---

## 第1步：在 GitHub 创建仓库

打开 https://github.com/new

- **仓库名**：`neko-api`（随意，但记住它）
- **类型**：Public（或 Private 都行）
- **其他**：默认，不要勾选任何初始化选项

👉 点击 **Create repository**

---

## 第2步：将代码推送到 GitHub

在页面中会看到一段命令，复制并在**本电脑的 Git Bash** 中运行：

```bash
cd /d/defaultprogram/rlcd-desktop-panel/neko-api

git init
git add .
git commit -m "init: Neko API for desktop info panel"

# 下面两行替换成你看到的命令（页面上的）
git remote add origin https://github.com/<你的用户名>/neko-api.git
git push -u origin main
```

> 💡 如果 Git 提示 `Please tell me who you are`，先设置：
> ```bash
> git config --global user.email "你的邮箱"
> git config --global user.name "你的用户名"
> ```

---

## 第3步：在 Vercel 导入项目

打开 https://vercel.com/dashboard

1. 点击 **Add New...** → **Project**
2. 在 **Import Git Repository** 下找到 `neko-api`，点击 **Import**
   - 如果没看到，点 **Adjust GitHub App Permissions** → 授权 Vercel 访问你的仓库
3. 框架会自动识别为 **Python**，不用改

---

## 第4步：配置环境变量

在部署页面往下翻，找到 **Environment Variables** 区域，点击 **Add**

添加以下 1 个变量：

| Key | Value |
|:----|:------|
| `WEATHER_API_KEY` | `de360cee8302e3940e433a7c29b38615` |

> `NEKO_GIST_URL` 代码里已经配好默认值了，不用额外设置。

---

## 第5步：部署

点击页面底部的 **Deploy** 按钮

等大约 1~2 分钟，看到 **Congratulations!** 和 **Domains** 就部署完成了！

会有一个 `https://neko-api.xxxxx.vercel.app` 这样的域名，**复制它**。

---

## 第6步：验证接口

在浏览器打开：
```
https://neko-api.xxxxx.vercel.app/neko_data
```

（把 `xxxxx` 换成你的实际域名）

应该能看到 JSON 数据返回，跟本地测试结果一样。

---

## 第7步：修改看板配置

打开 `D:\defaultprogram\rlcd-desktop-panel\config.h`，修改：

```cpp
#define NEKO_API_URL "https://neko-api.xxxxx.vercel.app/neko_data"
```

（把 `xxxxx` 换成你的实际域名）

---

## 第8步：编译烧录 ESP32

在 Arduino IDE 中：
1. 打开 `rlcd-desktop-panel.ino`
2. 工具 → 开发板 → **ESP32S3 Dev Module**
3. 工具 → PSRAM → **Octal (OPI PSRAM)**
4. 选择串口，点击上传

搞定！看板就会开始从 Vercel 拉数据了喵~ 🎉

---

## 小贴士

- **更新代码**：修改代码后 `git push` 到 GitHub，Vercel **自动重新部署**
- **调环境变量**：Vercel Dashboard → 项目 → Settings → Environment Variables
- **看日志**：Vercel Dashboard → 项目 → Deployments → 最新部署 → Function Logs
- **国内访问慢？** Vercel 域名默认走海外节点，但好在数据量很小（每次请求几KB），不影响使用

---

## 📌 关于 DeepSeek 用量数据

DeepSeek 的 Token 用量、缓存命中率、请求数等数据，来自 **Neko 每小时自动更新** 的 GitHub Gist。

数据流：
```
Neko 本地 → 调 AstrBot API → 调 DeepSeek API ↗
                     写入 GitHub Gist ←──────────┘
                               │
看板 ←── Vercel API ←──────────┘
```

Neko 不需要把 API Key 交给 Vercel，也无需暴露本地服务，安全又简单。
如果 Neko 停止更新 Gist，看板的 DeepSeek 区域会显示空值，不影响其他功能。
