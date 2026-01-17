# Story Weaver - Minecraft 故事編織者

🎮 AI 驅動的 Minecraft 故事時間線與副本管理系統

採用 **FastAPI Best Practices** + **Clean Architecture** + **PostgreSQL**

---

## ✨ 核心功能

### 故事系統
- 🤖 **AI 故事生成** - 整合 Claude Sonnet 4 智能生成
- 📚 **世界狀態管理** - 完整的世界觀追蹤與更新
- ⏰ **時間線系統** - 事件關聯與故事線演進
- 🔒 **不可變事實** - 確保關鍵設定不被修改

### 副本系統
- 🏰 **副本管理** - 完整的地下城/副本設計
- 👹 **怪物系統** - Boss、菁英怪、小怪分級管理
- 💬 **NPC 系統** - 商人、守衛、任務給予者
- ⚔️ **物品系統** - 武器、防具、消耗品與掉落機制
- 🧩 **元素系統** - 場景元素與互動設計

### 技術特性
- 🎯 **Clean Code** - 清晰的分層架構
- 🔄 **依賴注入** - FastAPI Depends 模式
- ✅ **類型安全** - Pydantic 模型驗證
- 📊 **自動文檔** - OpenAPI/Swagger UI
- 🗄️ **ORM 管理** - SQLAlchemy 2.0

---

## 🏗️ 架構設計

```
minecraft_story_generator/
├── app/                      # 主應用程式目錄
│   ├── api/                  # API 路由層
│   │   └── v1/              # API v1 版本
│   │       ├── __init__.py  # 路由聚合
│   │       └── dungeons.py  # 副本相關端點
│   ├── core/                # 核心配置
│   │   ├── config.py        # 設定管理
│   │   └── database.py      # 資料庫連接
│   ├── crud/                # 資料庫操作層
│   │   └── dungeon.py       # CRUD 操作
│   ├── models/              # ORM 模型
│   │   ├── __init__.py
│   │   └── database.py      # SQLAlchemy 模型
│   └── schemas/             # Pydantic 模式
│       └── dungeon.py       # 請求/回應驗證
├── static/                   # 靜態檔案
│   ├── index.html           # 主頁
│   └── timeline-map.html    # 時間線可視化
├── .env                     # 環境變數
├── database.py              # 資料庫模型定義
├── docker-compose.yml       # Docker 容器設定
├── main.py                  # FastAPI 應用入口
└── requirements.txt         # Python 依賴套件
```

---

## 🚀 快速開始

### 1. 環境需求

- Python 3.10+
- PostgreSQL 15+
- Anthropic API Key (Claude AI)

### 2. 安裝步驟

#### Windows

```powershell
# 複製環境變數範本
copy .env.example .env

# 編輯 .env 填入你的設定
notepad .env

# 啟動資料庫
docker compose up -d

# 執行應用
.\start.bat
```

#### Linux/Mac

```bash
# 複製環境變數範本
cp .env.example .env

# 編輯 .env 填入你的設定
nano .env

# 啟動資料庫
docker compose up -d

# 執行應用
./start.sh
```

### 3. 環境變數設定

在 `.env` 檔案中設定：

```env
# 資料庫連接
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/minecraft_story

# Claude API Key
ANTHROPIC_API_KEY=sk-ant-...

# 伺服器設定
HOST=0.0.0.0
PORT=3000

# CORS 設定
CORS_ORIGINS=["http://localhost:3000","http://localhost:5173"]
```

---

## 📡 API 端點

### 故事線系統

#### 世界狀態
- `GET /api/world-state` - 獲取世界狀態
- `PUT /api/world-state` - 更新世界狀態

#### 時間線事件
- `GET /api/timeline` - 獲取所有事件
- `POST /api/timeline` - 新增事件
- `PUT /api/timeline/{event_id}` - 更新事件
- `DELETE /api/timeline/{event_id}` - 刪除事件
- `POST /api/timeline/generate` - AI 生成事件

#### 事件連接
- `GET /api/event-connections` - 獲取連接
- `POST /api/event-connections` - 建立連接
- `DELETE /api/event-connections/{from_event}/{to_event}` - 刪除連接

#### 不可變事實
- `GET /api/facts` - 獲取事實
- `POST /api/facts` - 新增事實
- `PUT /api/facts/{id}` - 更新事實
- `DELETE /api/facts/{id}` - 刪除事實

### 副本系統

#### 副本管理
- `GET /api/v1/dungeons` - 取得所有副本
- `GET /api/v1/dungeons/{id}` - 取得特定副本
- `POST /api/v1/dungeons` - 建立副本
- `PUT /api/v1/dungeons/{id}` - 更新副本
- `DELETE /api/v1/dungeons/{id}` - 刪除副本
- `POST /api/v1/dungeons/{id}/generate` - AI 生成副本內容

#### 怪物管理
- `GET /api/v1/dungeons/{dungeon_id}/monsters` - 取得副本怪物
- `GET /api/v1/monsters/{id}` - 取得特定怪物
- `POST /api/v1/monsters` - 建立怪物
- `PUT /api/v1/monsters/{id}` - 更新怪物
- `DELETE /api/v1/monsters/{id}` - 刪除怪物

#### NPC 管理
- `GET /api/v1/dungeons/{dungeon_id}/npcs` - 取得副本 NPC
- `GET /api/v1/npcs/{id}` - 取得特定 NPC
- `POST /api/v1/npcs` - 建立 NPC
- `PUT /api/v1/npcs/{id}` - 更新 NPC
- `DELETE /api/v1/npcs/{id}` - 刪除 NPC

#### 物品管理
- `GET /api/v1/dungeons/{dungeon_id}/items` - 取得副本物品
- `GET /api/v1/items/{id}` - 取得特定物品
- `POST /api/v1/items` - 建立物品
- `PUT /api/v1/items/{id}` - 更新物品
- `DELETE /api/v1/items/{id}` - 刪除物品

#### 元素管理
- `GET /api/v1/elements` - 取得所有元素
- `GET /api/v1/elements/{id}` - 取得特定元素
- `POST /api/v1/elements` - 建立元素
- `PUT /api/v1/elements/{id}` - 更新元素
- `DELETE /api/v1/elements/{id}` - 刪除元素

### API 文檔

啟動伺服器後訪問：
- **Swagger UI**: http://localhost:3000/docs
- **ReDoc**: http://localhost:3000/redoc

---

## 🎮 使用範例

### 1. 創建副本

```bash
curl -X POST "http://localhost:3000/api/v1/dungeons" \
  -H "Content-Type: application/json" \
  -d '{
    "id": "ancient_temple",
    "name": "遠古神殿",
    "description": "一座被遺忘的神殿，充滿危險與寶藏",
    "difficulty": "困難",
    "recommended_level": 30
  }'
```

### 2. AI 生成副本內容

```bash
curl -X POST "http://localhost:3000/api/v1/dungeons/ancient_temple/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "api_key": "your-anthropic-api-key"
  }'
```

### 3. 獲取副本詳情

```bash
curl "http://localhost:3000/api/v1/dungeons/ancient_temple"
```

---

## 🛠️ 開發指南

### 本地開發

```bash
# 啟動資料庫
docker compose up -d

# 啟用虛擬環境 (Windows)
.venv\Scripts\activate

# 啟用虛擬環境 (Linux/Mac)
source .venv/bin/activate

# 安裝依賴
pip install -r requirements.txt

# 執行開發伺服器 (hot reload)
python main.py
```

### 資料庫管理

```bash
# 進入容器
docker exec -it postgres psql -U postgres -d minecraft_story

# 查看資料表
\dt

# 查看副本
SELECT * FROM dungeons;

# 重置資料庫
docker compose down -v
docker compose up -d
```

### 新增 API 端點

1. 在 `app/schemas/` 建立 Pydantic 模型
2. 在 `app/crud/` 實作 CRUD 操作
3. 在 `app/api/v1/` 建立路由端點
4. 在 `app/api/v1/__init__.py` 註冊路由

---

## 📦 技術棧

### 後端
- **FastAPI** 0.115.12 - 現代化 Python Web 框架
- **SQLAlchemy** 2.0.37 - ORM
- **Pydantic** 2.12.5 - 資料驗證
- **Uvicorn** 0.34.0 - ASGI 伺服器
- **Anthropic** 0.42.0 - Claude AI SDK

### 資料庫
- **PostgreSQL** 15 - 主資料庫
- **psycopg2-binary** 2.9.10 - PostgreSQL 驅動

### 前端
- **Vanilla JavaScript** - 輕量級前端
- **HTML5 + CSS3** - 現代化介面

---

## 🐛 疑難排解

### 資料庫連接失敗

```bash
# 檢查容器狀態
docker compose ps

# 查看資料庫日誌
docker compose logs postgres

# 重啟資料庫
docker compose restart postgres
```

### API 錯誤 404

確認 API 路徑：
- ✅ `/api/v1/dungeons` - 正確
- ❌ `/api/dungeons` - 舊版本已廢棄

### 缺少環境變數

確認 `.env` 檔案存在且包含必要設定：
- `DATABASE_URL`
- `ANTHROPIC_API_KEY`

---

## 📝 版本歷史

### v2.0.0 (2026-01-04)
- ✨ 完整重構為 Clean Architecture
- 🏗️ 採用 FastAPI Best Practices
- 🔄 實作依賴注入模式
- 📊 新增 Pydantic 驗證層
- 🎯 API 版本化 (v1)
- 🗑️ 清理舊版檔案

### v1.0.0
- 🎉 初始版本
- 📚 基礎故事線系統
- 🏰 副本系統原型

---

## 📄 授權

MIT License

---

## 🤝 貢獻

歡迎提交 Issue 和 Pull Request！

---

**Made with ❤️ for Minecraft storytellers**
