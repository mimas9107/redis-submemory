---
name: redis-submemory
version: 1.5.0
description: 標準化 Redis 結構化記憶 (ARS) 介面，具備 LLM 動態變數推論指引。
tools:
  - name: redis_submemory
    description: 執行 ARS 規範的 Redis 存取與健康檢查。
---

# Redis Submemory Skill

本 Skill 為 AI Agent 提供結構化記憶存取。其核心價值在於透過「動態推論」將當下任務上下文映射至 Redis 命名空間。

## 📖 使用指南

### ⚠️ 重要：環境錨定與零探測原則 (Zero-Probe Rule)
在執行任何操作前，Agent **不得** 使用 `ls` 或 `pwd` 來探測環境參數，應直接利用 `redis_submemory.py` 的內建推論能力。

### 1. 動態參數自動推論 (Auto-Inference Rules)
當你調用 `redis_submemory.py` 時，請遵循以下「省錢」準則：

| 參數 | 預設行為 (不輸入時) | 適用情境 |
| :--- | :--- | :--- |
| `--url` | 自動感應 `$REDIS_URL` 或 `localhost` | **全域適用**，除非要連遠端。 |
| `--project` | 自動感應 **當前資料夾名稱** | **專案內適用**，禁止手動輸入。 |
| `--cat` | 預設為 `cache` | 用於 `get/set` 指令。 |

### 2. 高頻 Category 速查
- `cache`: 暫存（API 回傳、文件摘要）。
- `state`: 狀態（Task ID 進度、計數器）。
- `index`: 索引（Roadmap, Symbol Map）。
- `shared`: 全域（User Identity, Preferences）。

### 3. 核心指令範式 (Zero-Param Mode)
```bash
# [最優實踐] 取回專案全局狀態
python3 [PATH]/redis_submemory.py status

# [最優實踐] 讀取索引（不帶 URL 與 Project）
python3 [PATH]/redis_submemory.py get --cat index --entity architecture --attr roadmap
```

## 🚀 認知同步建議 (Cognitive Synchronization)

為了維持跨會話的「認知連續性」，建議 Agent 在以下情境主動利用 Redis 記憶：

1.  **會話初始化 (Session Bootstrap)**：
    *   若當前會話歷史為空，應執行 `ping` 並優先查詢 `latest_checkpoint` 以獲取上次任務斷點。
2.  **身份與偏好感知 (Identity Awareness)**：
    *   在需要決定技術風格或決策偏好時，優先檢索 `global_user_profile` 分層，以提供更貼合使用者（如：AI 落地工程師）的建議。
3.  **避免冗餘詢問 (Efficiency Rule)**：
    *   當發現對專案目標或已執行步驟存在模糊時，應先「查閱 Redis 記憶」再「向使用者提問」。

> **原則**：Redis 記憶是 Agent 的「擴增海馬迴」，用於解決短期對話記憶 (Context Window) 的失憶問題，不應取代 Agent 對當前指令的即時反應。

## 🛠 ARS 規範特性
- **自動元數據 (_meta)**：腳本會自動注入 `agent_id` (來自會話環境)、`timestamp` 與 `version`。
- **健康預檢**：在執行大規模讀寫前，應先執行 `python3 [SKILL_ROOT]/scripts/redis_submemory.py ping`。
- **無侵入性**：不包含任何業務邏輯，僅提供純粹的記憶讀寫介面。
