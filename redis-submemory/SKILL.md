---
name:             "SKILL.md"
description:      "標準化 Redis 結構化記憶 (ARS) 介面，具備 LLM 動態變數推論指引。"
created_date:     "2026/05/12"
modified_date:    "2026/05/12"
project_version:  "1.5.0"
document_version: "1.0.1"
agent_sign:       ['human/justin', 'claude/claude-sonnet-4-6']
tools:
  - name: redis_submemory
    description: 執行 ARS 規範的 Redis 存取與健康檢查。
---

# Redis Submemory Skill

本 Skill 為 AI Agent 提供結構化記憶存取。其核心價值在於透過「動態推論」將當下任務上下文映射至 Redis 命名空間。

## ⚠️ 重要：環境錨定與零探測原則 (Zero-Probe Rule)

在執行任何操作前，Agent **不得** 使用 `ls` 或 `pwd` 來探測環境參數，應直接利用腳本的內建推論能力。

**腳本路徑**：`~/.agents/skills/redis-submemory/scripts/redis_submemory.py`

## 1. 動態參數自動推論 (Auto-Inference Rules)

| 參數 | 預設行為 (不輸入時) | 適用情境 |
| :--- | :--- | :--- |
| `--url` | 自動感應 `$REDIS_URL` 或 `localhost` | **全域適用**，除非要連遠端。 |
| `--project` | 自動感應 **當前資料夾名稱** | **專案內適用**，禁止手動輸入。 |
| `--cat` | 預設為 `cache` | 用於 `get/set` 指令。 |
| `--agent` | 自動感應 `$AGENT_NAME` 或 `unknown-agent` | 寫入 `_meta.agent`，識別來源。 |

## 2. 高頻 Category 速查

- `cache`: 暫存（API 回傳、文件摘要）。
- `state`: 狀態（Task ID 進度、計數器）。
- `index`: 索引（Roadmap, Symbol Map）。
- `shared`: 全域（User Identity, Preferences）。

## 3. 核心指令範式 (Zero-Param Mode)

```bash
SKILL=~/.agents/skills/redis-submemory/scripts/redis_submemory.py

# 健康檢查
python3 $SKILL ping

# 取回專案全局狀態
python3 $SKILL status

# 讀取索引
python3 $SKILL get --cat index --entity architecture --attr roadmap

# 寫入快取（需指定 --agent 以正確記錄來源）
python3 $SKILL set --cat cache --entity doc --attr summary \
  --data '{"content": "..."}' --agent claude-code
```

## 4. 認知同步建議 (Cognitive Synchronization)

1. **會話初始化 (Session Bootstrap)**：若當前會話歷史為空，執行 `ping` 並查詢 `latest_checkpoint` 以獲取上次任務斷點。
2. **身份與偏好感知 (Identity Awareness)**：在需要決定技術風格或決策偏好時，優先檢索 `global_user_profile` 分層。
3. **避免冗餘詢問 (Efficiency Rule)**：對專案目標或已執行步驟存在模糊時，先查閱 Redis 記憶再向使用者提問。

> **原則**：Redis 記憶是 Agent 的「擴增海馬迴」，用於解決 Context Window 失憶問題，不應取代 Agent 對當前指令的即時反應。

## 5. ARS 規範特性

- **自動元數據 (_meta)**：腳本自動注入 `agent`（來自 `--agent` 或 `$AGENT_NAME`）、`timestamp`、`version`。
- **健康預檢**：大規模讀寫前先執行 `ping`，失敗時腳本會以非零狀態退出。
- **對稱讀寫**：`get` 與 `set` 均支援 `--project` 跨專案存取。
- **無侵入性**：不包含任何業務邏輯，僅提供純粹的記憶讀寫介面。

## 6. 常見錯誤模式（禁止）

- `ls` / `pwd` 探測環境 → 違反 Zero-Probe Rule，腳本會自動推論
- 硬編碼 `--project myproject` → 省略即可，從 cwd 自動推論
- 不 ping 就直接大量 set → Redis 掛掉時靜默失敗，session 開始必須先 ping
- 分三次 get 取 identity / checkpoint / roadmap → 用 `status` 一次取回
- 省略 `--agent` → `_meta.agent` 變成 `unknown-agent`，來源無法追蹤

## 7. Session 正確啟動順序

1. `ping` — 確認 Redis 存活，失敗則中止並通知使用者
2. `status` — 一次取回身份、斷點、路線圖
3. 執行任務，適時 `set --cat state` 寫入 checkpoint
4. 下次 session 重複從步驟 1 開始
