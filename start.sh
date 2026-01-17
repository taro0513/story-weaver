#!/bin/bash

echo "========================================"
echo "Story Weaver - Minecraft Story Generator"
echo "========================================"
echo ""

# 檢查虛擬環境
if [ ! -d ".venv" ]; then
    echo "[ERROR] 虛擬環境不存在！"
    echo "請先執行: python3 -m venv .venv"
    exit 1
fi

# 檢查環境變數檔案
if [ ! -f ".env" ]; then
    echo "[WARNING] .env 檔案不存在！"
    echo "正在複製 .env.example 為 .env"
    cp .env.example .env
    echo ""
    echo "[IMPORTANT] 請編輯 .env 檔案填入必要設定："
    echo "  - DATABASE_URL"
    echo "  - ANTHROPIC_API_KEY"
    echo ""
    ${EDITOR:-nano} .env
fi

# 啟用虛擬環境
echo "[1/4] 啟用虛擬環境..."
source .venv/bin/activate

# 檢查資料庫
echo "[2/4] 檢查資料庫連接..."
if ! docker compose ps postgres &>/dev/null; then
    echo "[WARNING] PostgreSQL 容器未執行！"
    echo "正在啟動資料庫..."
    docker compose up -d postgres
    echo "等待資料庫啟動..."
    sleep 5
fi

# 安裝/更新依賴
echo "[3/4] 檢查 Python 依賴..."
if ! pip list | grep -q "fastapi"; then
    echo "正在安裝依賴..."
    pip install -r requirements.txt
fi

# 啟動伺服器
echo "[4/4] 啟動 FastAPI 伺服器..."
echo ""
echo "========================================"
echo "伺服器正在啟動..."
echo ""
echo "訪問地址:"
echo "  - 主頁: http://localhost:3000"
echo "  - API 文檔: http://localhost:3000/docs"
echo "  - ReDoc: http://localhost:3000/redoc"
echo ""
echo "按 Ctrl+C 停止伺服器"
echo "========================================"
echo ""

python main.py
