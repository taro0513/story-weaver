# Story Weaver - React Frontend

現代化的 Minecraft 故事生成器 React 單頁應用

## 🚀 快速開始

### 開發模式

```powershell
cd frontend
npm install
npm run dev
```

訪問 http://localhost:3000

### 生產構建

```powershell
cd frontend
npm run build
```

構建文件會輸出到 `../static` 目錄，可直接由 FastAPI 服務。

## 📁 項目結構

```
frontend/
├── src/
│   ├── components/          # React 組件
│   │   ├── Layout/         # 布局組件 (Navbar, Sidebar)
│   │   └── Timeline/       # 時間線組件 (EventNode, EventModal)
│   ├── pages/              # 頁面組件
│   │   ├── StoryGenerator.jsx  # 故事生成器頁面
│   │   └── TimelineMap.jsx     # 時間線地圖頁面
│   ├── services/           # API 服務
│   │   └── api.js         # API 調用封裝
│   ├── store/              # 狀態管理
│   │   └── useStore.js    # Zustand store
│   ├── App.jsx            # 主應用組件
│   ├── main.jsx           # 入口文件
│   └── index.css          # 全局樣式
├── index.html              # HTML 模板
├── vite.config.js          # Vite 配置
└── package.json            # 項目配置
```

## 🎨 技術棧

- **React 18** - UI 框架
- **React Router 6** - 路由管理
- **Zustand** - 輕量級狀態管理
- **React Flow** - 可視化流程圖/時間線
- **Axios** - HTTP 客戶端
- **React Toastify** - 通知提示
- **Vite** - 構建工具
- **Framer Motion** - 動畫庫（可選）

## 📖 功能特性

### 1. 故事生成器 (`/generator`)

- 📝 查看世界狀態、已確立事實、時間線事件
- 🤖 使用 Claude AI 生成故事事件
- ✨ 自動解析生成結果並添加到時間線
- 💾 本地存儲 API Key

### 2. 時間線地圖 (`/timeline`)

- 🗺️ 可視化事件關係圖
- 🎯 拖拽調整事件位置
- 🔗 創建事件連接
- 📍 按故事線顏色分類
- 💾 自動保存功能
- ✏️ 編輯事件詳情（角色、標籤等）

### 3. 共享功能

- 📊 實時統計數據（側邊欄）
- 🎨 統一的深色主題設計
- 📱 響應式佈局
- 🔄 與 PostgreSQL 同步

## 🛠️ 開發指南

### 添加新頁面

1. 在 `src/pages/` 創建新組件
2. 在 `App.jsx` 添加路由：
   ```jsx
   <Route path="/newpage" element={<NewPage />} />
   ```
3. 在 `Navbar.jsx` 添加導航鏈接

### 添加新 API

1. 在 `src/services/api.js` 添加 API 函數：
   ```javascript
   export const newApi = (data) => api.post('/new-endpoint', data)
   ```
2. 在 `src/store/useStore.js` 添加 store 方法

### 狀態管理

使用 Zustand 進行全局狀態管理：

```javascript
import useStore from '../store/useStore'

function MyComponent() {
  const { worldState, fetchWorldState } = useStore()
  
  useEffect(() => {
    fetchWorldState()
  }, [])
  
  return <div>{worldState?.world_name}</div>
}
```

## 🎨 樣式指南

### CSS 變量

```css
--bg-dark: #0d1117
--bg-medium: #161b22
--bg-light: #1c2128
--accent-cyan: #58a6ff
--accent-purple: #bc8cff
--accent-green: #3fb950
--text-primary: #e6edf3
--text-secondary: #7d8590
--border: #30363d
```

### 實用類

- `.orbitron` - Orbitron 字體（標題用）
- `.mono` - JetBrains Mono 字體（代碼用）
- `.animate-fadeIn` - 淡入動畫
- `.animate-pulse` - 脈衝動畫

## 📦 依賴說明

### 核心依賴

- `react` / `react-dom` - React 核心
- `react-router-dom` - 路由管理
- `axios` - HTTP 請求
- `zustand` - 狀態管理
- `react-flow-renderer` - 流程圖組件
- `react-toastify` - 通知組件
- `react-icons` - 圖標庫
- `framer-motion` - 動畫庫

### 開發依賴

- `vite` - 構建工具
- `@vitejs/plugin-react` - React 插件

## 🔧 配置

### Vite 配置

```javascript
{
  server: {
    port: 3000,                    // 開發服務器端口
    proxy: {
      '/api': 'http://localhost:8000'  // API 代理
    }
  },
  build: {
    outDir: '../static',          // 構建輸出目錄
    emptyOutDir: true
  }
}
```

## 🚀 部署

### 與 FastAPI 集成

1. 構建 React 應用：
   ```powershell
   cd frontend
   npm run build
   ```

2. FastAPI 會自動服務 `static` 目錄

3. 訪問 http://localhost:8000

### Standalone 模式

如果需要獨立部署前端：

1. 修改 `vite.config.js` 中的 API 代理地址
2. 構建並部署到靜態文件服務器
3. 配置 CORS

## 📝 待優化

- [ ] 添加單元測試
- [ ] 添加 TypeScript
- [ ] 優化打包體積
- [ ] 添加錯誤邊界
- [ ] 添加 Service Worker（PWA）
- [ ] 添加主題切換（深色/淺色）
- [ ] 添加國際化（i18n）

## 🐛 常見問題

### API 請求失敗

確保 FastAPI 服務器正在運行 (http://localhost:8000)

### 樣式不生效

清除瀏覽器緩存，重新構建：
```powershell
npm run build
```

### 熱更新不工作

重啟開發服務器：
```powershell
npm run dev
```
