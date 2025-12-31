# 程式猿的部落格 (Bloger-With-Flask)

一個使用 Flask 框架建立的現代化部落格應用程式，支援使用者認證、文章管理與評論功能。

![首頁截圖](https://github.com/appfromapexxx/Bloger-With-Flask/blob/main/1.png)

## ✨ 功能特色

- 🔐 **使用者認證** - 註冊、登入、登出功能
- 📝 **文章管理** - 新增、編輯、刪除文章（管理員專屬）
- 💬 **評論系統** - 登入使用者可發表評論
- 🎨 **現代化 UI** - 深色主題、Glassmorphism 設計
- 📱 **響應式設計** - 支援各種螢幕尺寸
- 🔒 **安全性強化** - 環境變數設定、密碼加密

## 🛠️ 技術堆疊

| 類別 | 技術 |
|------|------|
| 後端框架 | Flask 3.x |
| 資料庫 | SQLite + Flask-SQLAlchemy |
| 使用者驗證 | Flask-Login |
| 表單處理 | Flask-WTF + WTForms |
| 富文本編輯器 | Flask-CKEditor |
| 套件管理 | uv |

## 🚀 快速開始

### 前置需求

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) 套件管理工具

### 安裝步驟

1. **複製專案**

   ```bash
   git clone https://github.com/appfromapexxx/Bloger-With-Flask.git
   cd Bloger-With-Flask
   ```

2. **建立環境變數檔案**

   ```bash
   cp .env.example .env
   ```

3. **編輯 `.env` 檔案**，設定您的 SECRET_KEY：

   ```bash
   # 產生隨機密鑰
   python -c "import os; print(os.urandom(24).hex())"
   ```

4. **安裝相依套件**

   ```bash
   uv sync
   ```

5. **啟動應用程式**

   ```bash
   uv run flask run
   ```

6. 開啟瀏覽器訪問 <http://localhost:5000>

## 📁 專案結構

```
Bloger-With-Flask/
├── main.py              # Flask 應用程式主檔案
├── forms.py             # WTForms 表單定義
├── pyproject.toml       # 專案設定與相依套件
├── .env.example         # 環境變數範本
├── .gitignore           # Git 忽略檔案
├── blog.db              # SQLite 資料庫
├── templates/           # Jinja2 HTML 模板
│   ├── header.html
│   ├── footer.html
│   ├── index.html
│   ├── post.html
│   ├── login.html
│   ├── register.html
│   ├── about.html
│   ├── contact.html
│   ├── make-post.html
│   └── error.html
└── static/
    ├── css/
    │   └── modern-theme.css  # 現代化主題樣式
    ├── js/
    ├── img/
    └── vendor/               # 第三方 CSS/JS
```

## 🔧 環境變數說明

| 變數名稱 | 說明 | 預設值 |
|----------|------|--------|
| `SECRET_KEY` | Flask 應用程式密鑰 | 隨機產生 |
| `DATABASE_URL` | 資料庫連線字串 | `sqlite:///blog.db` |
| `FLASK_DEBUG` | 開發模式 | `false` |

## 👤 管理員帳號

第一個註冊的使用者將自動成為管理員（ID=1），擁有以下權限：

- 新增文章
- 編輯文章
- 刪除文章

## 🚀 部署指南

### Render

1. 在 Render 建立新的 Web Service
2. 連結 GitHub 專案
3. 設定環境變數：`SECRET_KEY`、`DATABASE_URL`
4. Build Command: `pip install uv && uv sync`
5. Start Command: `uv run gunicorn main:app`

### Railway

1. 連結 GitHub 專案
2. 設定環境變數
3. Railway 會自動偵測並部署

## 📄 授權條款

本專案採用 MIT 授權條款。

## 🤝 貢獻

歡迎提交 Issue 和 Pull Request！

---

Made with ❤️ by [appfromape](https://github.com/appfromapexxx)
