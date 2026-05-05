----
name:          "QUICKSTART.md"
description:   "Redis Submemory (ARS) 快速上手指南 - 新手小白專用"
created_date:  "2026/05/05 19:00:00"
modified_date: "2026/05/05 19:00:00"
project_version: "1.5.0"
document_version: "1.0.0"
agent_sign: ['gemini-cli']
----

# 🚀 Redis Submemory (ARS) 快速上手指南

歡迎來到 Redis Submemory！這份文件將帶領您在 3 分鐘內完成環境建置，並開始體驗「AI 結構化記憶」系統的強大功能。

## 🛠 1. 前置準備 (Pre-requisites)

### A. 啟動 Redis 資料庫
本系統需要 Redis 作為記憶儲存空間。如果您已安裝 Docker，請執行以下指令啟動容器（此配置與您的 `myredis` 環境一致）：

```bash
# 啟動 Redis 容器 (Docker)
docker run -d --name myredis -p 6379:6379 redis:8.6.2-alpine
```

### B. 安裝 Python 必要套件
請確保您的電腦已安裝 Python 3.8 或更高版本。在終端機執行以下指令安裝 Redis 客戶端：

```bash
pip install redis
```

---

## 📂 2. 安裝與檔案目錄結構

請將專案檔案按照以下結構放置在您的工作目錄中，這能確保「自動推論邏輯」正常運作：

```text
您的專案根目錄/
├── redis-submemory/          <-- 技能核心資料夾
│   ├── SKILL.md              <-- 技能定義文件
│   └── scripts/
│       └── redis_submemory.py <-- 核心執行腳本 (ARS 介面)
├── README.md                 <-- 專案簡介
├── SPEC.md                   <-- 技術規格書
└── QUICKSTART.md             <-- 本快速上手指南
```

---

## 🏃 3. 快速開始 (First Run)

進入您的專案根目錄後，直接執行以下「狀態取回」指令。由於內建了**智能推論**，您不需要輸入複雜的 URL 或專案名稱：

```bash
python3 ./redis-submemory/scripts/redis_submemory.py status
```

### 🎉 預期結果 (Expected Output)
如果您看到下方的 JSON 格式輸出，且 `connectivity` 顯示為 `healthy`，代表系統已成功就緒：
```json
{
  "connectivity": "healthy",
  "inferred_project": "您的目錄名稱",
  "identity": { ... },
  "latest_checkpoint": { ... }
}
```

---

## 💡 4. 常見問題 (FAQ)

**Q: 我該如何設定自定義的 Redis 連線字串？**
A: 腳本預設連線至 `localhost:6379`。若需變更，請設定環境變數：`export REDIS_URL=redis://your-ip:6379`。

**Q: 為什麼我執行指令時不用輸入專案名稱？**
A: 系統會自動感應您目前的「資料夾名稱」作為專案 ID，這能大幅減少輸入錯誤並節省 Token 成本。

**Q: 我想手動測試存入記憶，該怎麼做？**
A: 執行以下 `set` 指令即可：
```bash
python3 ./redis-submemory/scripts/redis_submemory.py set --entity "test_note" --attr "content" --data '{"msg": "你好，Redis！"}'
```

---

## English Version (英文版)

# 🚀 Redis Submemory (ARS) Quick Start Guide

Welcome to Redis Submemory! This guide will help you set up and start using the "AI Structured Memory" system in under 3 minutes.

## 🛠 1. Environment Setup

### A. Start Redis
Ensure Redis is running. If you have Docker:
```bash
docker run -d --name myredis -p 6379:6379 redis:8.6.2-alpine
```

### B. Install Python Dependencies
```bash
pip install redis
```

## 📂 2. Installation & File Structure
Place the files as follows:
- `./redis-submemory/` (Core logic)
- `./redis-submemory/scripts/redis_submemory.py` (Main script)

## 🏃 3. First Run
```bash
python3 ./redis-submemory/scripts/redis_submemory.py status
```
If you see a JSON output with `"connectivity": "healthy"`, you're all set!
