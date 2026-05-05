----
name:          "SPEC.md"
description:   "Redis Submemory (ARS) 技術規格書"
created_date:  "2026/05/05 18:30:00"
modified_date: "2026/05/05 18:30:00"
project_version: "1.5.0"
document_version: "1.0.0"
agent_sign: ['gemini-cli']
----

# Redis Submemory (ARS) 技術規格書 (Technical Specification)

## 1. 概述 (Overview)
Redis Submemory 是一個基於 Redis 的結構化記憶系統，旨在為 AI Agent 提供跨會話 (Cross-session) 的認知連續性。它採用 **ARS (Agent Redis Schema)** 規範，確保不同 Agent 分身能以統一的邏輯存取任務狀態。

## 2. 核心架構：ARS 規範 (Core Architecture)
ARS 採用層次化的 Key 命名空間：
`[Project]:[Category]:[Entity]:[Attribute]`

### 2.1 分類範疇 (Category)
- **cache**: 暫存數據（如大型檔案摘要、API 回傳）。
- **state**: 任務狀態（如 Checkpoints、計數器、進度標記）。
- **index**: 索引資訊（如 Roadmap、符號表、檔案映射）。
- **shared**: 全域共用（如使用者偏好、身分定義）。

## 3. 智能推論邏輯 (Auto-Inference)
為了最小化 Token 消耗並簡化指令，系統實作了腳本級的推論：
- **Redis URL**: 優先讀取 `$REDIS_URL` -> 預設 `redis://localhost:6379/0`。
- **專案名稱 (Project Name)**: 自動識別當前執行目錄的名稱 (basename)。
- **實體 (Entity)**: 在自動化情境下可感應當前操作的文件名。

## 4. CLI 介面規格 (CLI Interface)
腳本路徑：`./redis-submemory/scripts/redis_submemory.py`

### 4.1 指令集 (Commands)
- `ping`: 測試 Redis 連通性。
- `status`: 一鍵取回專案狀態（聚合 Identity, Checkpoint, Roadmap）。
- `get`: 讀取特定節點資料。
- `set`: 儲存特定節點資料（支援 TTL）。

### 4.2 資料封裝格式 (Data Metadata)
所有存入 Redis 的資料均會封裝 `_meta` 標頭：
```json
{
  "_meta": {
    "agent": "agent-id",
    "version": "1.5.0",
    "timestamp": 1714900000,
    "schema": "category_schema"
  },
  "data": { ... }
}
```

## 5. 設計哲學 (Design Philosophy)
- **零探測原則 (Zero-Probe)**: Agent 應優先使用推論而非執行 `ls/pwd`。
- **Heredoc 自解釋**: 代碼內建架構說明，提升 Agent 的理解效率。
- **中性化 (Neutral)**: 不綁定特定業務邏輯，僅提供純粹的記憶存取介面。

---

## English Version

## 1. Overview
Redis Submemory is a structured memory system based on Redis, designed to provide cross-session cognitive continuity for AI Agents. It employs the **ARS (Agent Redis Schema)** specification to ensure that different agent instances can access task states with a unified logic.

## 2. Core Architecture: ARS Specification
ARS uses a hierarchical Key namespace:
`[Project]:[Category]:[Entity]:[Attribute]`

### 2.1 Category Taxonomy
- **cache**: Transient data (e.g., large file summaries, API responses).
- **state**: Task status (e.g., Checkpoints, counters, progress markers).
- **index**: Index information (e.g., Roadmap, symbol tables, file mappings).
- **shared**: Global shared data (e.g., user preferences, identity definitions).

## 3. Auto-Inference Logic
To minimize token consumption and simplify commands, the system implements script-level inference:
- **Redis URL**: Prioritizes `$REDIS_URL` -> defaults to `redis://localhost:6379/0`.
- **Project Name**: Automatically identifies the `basename` of the current execution directory.
- **Entity**: Can sense the current file name in automated contexts.

## 4. CLI Interface Specification
Script Path: `./redis-submemory/scripts/redis_submemory.py`

### 4.1 Command Set
- `ping`: Test Redis connectivity.
- `status`: One-click retrieval of project status (aggregates Identity, Checkpoint, Roadmap).
- `get`: Read specific node data.
- `set`: Store specific node data (supports TTL).

### 4.2 Data Metadata
All data stored in Redis is encapsulated with a `_meta` header.

## 5. Design Philosophy
- **Zero-Probe Principle**: Agents should prioritize inference over executing `ls/pwd`.
- **Heredoc Self-Explanation**: Built-in architecture notes in the code to improve agent comprehension efficiency.
- **Neutrality**: Not bound to specific business logic, providing only a pure memory access interface.

