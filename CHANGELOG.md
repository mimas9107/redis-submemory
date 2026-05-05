----
name:          "CHANGELOG.md"
description:   "專案變更日誌"
created_date:  "2026/05/05 18:00:00"
modified_date: "2026/05/05 18:00:00"
project_version: "1.5.0"
document_version: "1.0.0"
agent_sign: ['gemini-cli']
----

# 變更日誌 (Changelog)

## [1.5.0] - 2026-05-05
### 新增 (Added)
- 實作「零參數執行」功能，具備 URL 與專案名稱的自動推論邏輯。
- 新增 `status` 指令，用於聚合認知狀態的一鍵恢復。
- 在 `redis_submemory.py` 中整合了 Heredoc 說明文件。
- 新增 `exercises.md` 用於「重啟挑戰 (Reboot Challenge)」驗證。

### 變更 (Changed)
- 重構 `RedisARSClient` 以支援動態專案切換。
- 更新 `SKILL.md`，加入「零探測原則 (Zero-Probe Rule)」與推論指引。

## [1.3.0] - 2026-05-01
### 新增 (Added)
- 初步實作 Redis Submemory (ARS) 介面。
- 基礎的 `get`、`set` 與 `ping` 指令。

---

## English Version

## [1.5.0] - 2026-05-05
### Added
- Implemented "Zero-Param Execution" with auto-inference for URL and Project.
- Added `status` command for aggregated cognitive state recovery.
- Integrated Heredoc documentation within `redis_submemory.py`.
- Added `exercises.md` for Reboot Challenge validation.

### Changed
- Refactored `RedisARSClient` to support dynamic project switching.
- Updated `SKILL.md` with "Zero-Probe Rule" and inference guidelines.

## [1.3.0] - 2026-05-01
### Added
- Initial implementation of the Redis Submemory (ARS) interface.
- Basic `get`, `set`, and `ping` commands.
