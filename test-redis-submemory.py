#!/usr/bin/env python3
"""
redis-submemory 技能測試與 Agent 工作流程示範
=============================================
用途：
  1. 驗證 redis_submemory.py 各指令正確運作
  2. 示範 Agent 應如何正確利用此技能（認知同步工作流程）
  3. 暴露 Agent 常見的錯誤使用模式

執行方式：
  python3 test_redis_submemory.py [--skill-path PATH] [--agent AGENT_NAME]

前提：
  - Redis 在 localhost:6379 運行，或設定 $REDIS_URL
  - redis-submemory skill 已安裝
"""

import subprocess
import json
import os
import sys
import argparse
import time
from pathlib import Path

# ─────────────────────────────────────────────
# 設定
# ─────────────────────────────────────────────

DEFAULT_SKILL_PATH = Path.home() / ".agents/skills/redis-submemory/scripts/redis_submemory.py"
TEST_PROJECT = "ars-test-project"
TEST_AGENT   = "test-runner"

PASS = "✅"
FAIL = "❌"
WARN = "⚠️ "
INFO = "ℹ️ "

# ─────────────────────────────────────────────
# 執行器
# ─────────────────────────────────────────────

def run(skill: Path, *args, project=TEST_PROJECT, agent=TEST_AGENT, env_agent=None) -> dict:
    """
    呼叫 redis_submemory.py，回傳 {ok, stdout, stderr, returncode}。
    env_agent: 若設定則透過環境變數傳入 AGENT_NAME，模擬不同 agent。
    """
    cmd = [sys.executable, str(skill)] + list(args)
    if project:
        # 只在不含 --project 的指令裡自動加（ping 不需要）
        if "--project" not in args and "ping" not in args:
            cmd += ["--project", project]
    if agent and "--agent" not in args:
        cmd += ["--agent", agent]

    env = os.environ.copy()
    if env_agent:
        env["AGENT_NAME"] = env_agent

    result = subprocess.run(cmd, capture_output=True, text=True, env=env)
    stdout = result.stdout.strip()
    stderr = result.stderr.strip()

    parsed = None
    if stdout:
        try:
            parsed = json.loads(stdout)
        except json.JSONDecodeError:
            pass

    return {
        "ok":         result.returncode == 0,
        "returncode": result.returncode,
        "stdout":     stdout,
        "stderr":     stderr,
        "parsed":     parsed,
    }


# ─────────────────────────────────────────────
# 測試報告
# ─────────────────────────────────────────────

results = []

def check(name: str, passed: bool, detail: str = ""):
    icon = PASS if passed else FAIL
    print(f"  {icon} {name}")
    if detail:
        print(f"       {detail}")
    results.append((name, passed))


def section(title: str):
    print(f"\n{'─' * 55}")
    print(f"  {title}")
    print(f"{'─' * 55}")


# ─────────────────────────────────────────────
# Phase 0：前提確認
# ─────────────────────────────────────────────

def phase_prerequisites(skill: Path):
    section("Phase 0 — 前提確認")

    check("skill 腳本存在", skill.exists(), str(skill))

    r = run(skill, "ping", project=None)
    check(
        "Redis 連通性 (ping)",
        r["ok"],
        r["stderr"] if not r["ok"] else r["stdout"],
    )
    if not r["ok"]:
        print(f"\n{FAIL} Redis 無法連線，後續測試無法執行。請確認 Redis 已啟動。")
        sys.exit(1)


# ─────────────────────────────────────────────
# Phase 1：基本 CRUD
# ─────────────────────────────────────────────

def phase_crud(skill: Path):
    section("Phase 1 — 基本 CRUD")

    # set
    payload = json.dumps({"content": "hello from test", "ts": int(time.time())})
    r = run(skill, "set", "--cat", "cache", "--entity", "test", "--attr", "basic", "--data", payload)
    check("set cache 寫入", r["ok"] and r["stdout"] == "OK")

    # get
    r = run(skill, "get", "--cat", "cache", "--entity", "test", "--attr", "basic")
    check(
        "get cache 讀回",
        r["ok"] and r["parsed"] is not None and r["parsed"].get("content") == "hello from test",
        r["stdout"][:80] if r["stdout"] else r["stderr"],
    )

    # get 不存在的 key
    r = run(skill, "get", "--cat", "cache", "--entity", "nonexistent", "--attr", "nothing")
    check("get 不存在的 key 回傳 null（非錯誤）", r["ok"] and r["stdout"] == "null")

    # set 帶 ttl
    r = run(skill, "set", "--cat", "state", "--entity", "test", "--attr", "ttl_test",
            "--data", '{"alive": true}', "--ttl", "5")
    check("set 帶 TTL 寫入", r["ok"])
    time.sleep(6)
    r = run(skill, "get", "--cat", "state", "--entity", "test", "--attr", "ttl_test")
    check("TTL 過期後 key 消失", r["ok"] and r["stdout"] == "null")


# ─────────────────────────────────────────────
# Phase 2：自動推論驗證
# ─────────────────────────────────────────────

def phase_inference(skill: Path):
    section("Phase 2 — 自動推論規則")

    # --agent 推論：env var
    r = run(skill, "set", "--cat", "cache", "--entity", "test", "--attr", "agent_env",
            "--data", '{"x":1}', agent=None, env_agent="env-agent-name")
    check("--agent 省略時從 $AGENT_NAME 推論", r["ok"] and r["stdout"] == "OK")

    r = run(skill, "get", "--cat", "cache", "--entity", "test", "--attr", "agent_env")
    if r["parsed"]:
        # 讀出完整 raw 資料需要直接查 Redis，這裡只驗證寫入成功
        check("env agent 寫入後可正常讀回", r["ok"] and r["parsed"] is not None)
    else:
        check("env agent 寫入後可正常讀回", False, r["stdout"])

    # --project 省略時從 cwd 推論
    # 在 TEST_PROJECT 寫一筆，用不同 cwd 去讀（應該讀不到）
    r = run(skill, "set", "--cat", "cache", "--entity", "test", "--attr", "proj_infer",
            "--data", '{"proj": "explicit"}')
    check("明確 --project 寫入", r["ok"])

    # 模擬不帶 --project，cwd 不是 TEST_PROJECT → key 不同 → 應回 null
    env = os.environ.copy()
    cmd = [sys.executable, str(skill), "get",
           "--cat", "cache", "--entity", "test", "--attr", "proj_infer",
           "--agent", TEST_AGENT]
    # 在 /tmp 執行，cwd 會被推論為 "tmp"
    r2 = subprocess.run(cmd, capture_output=True, text=True, env=env, cwd="/tmp")
    parsed2 = json.loads(r2.stdout.strip()) if r2.stdout.strip() else "ERROR"
    check(
        "--project 省略時從 cwd 推論（不同 cwd 讀不到另一專案的 key）",
        r2.returncode == 0 and parsed2 is None,
        f"stdout={r2.stdout.strip()!r}",
    )


# ─────────────────────────────────────────────
# Phase 3：跨專案讀寫對稱性
# ─────────────────────────────────────────────

def phase_cross_project(skill: Path):
    section("Phase 3 — 跨專案讀寫對稱性")

    OTHER = "other-test-project"

    # 寫入 other project
    r = run(skill, "set", "--cat", "shared", "--entity", "org", "--attr", "name",
            "--data", '{"name": "ACME"}', project=OTHER)
    check(f"寫入 project={OTHER}", r["ok"])

    # 從 TEST_PROJECT 跨專案讀取
    r = run(skill, "get", "--cat", "shared", "--entity", "org", "--attr", "name",
            "--project", OTHER)
    check(
        "從不同 project 跨專案讀取",
        r["ok"] and r["parsed"] is not None and r["parsed"].get("name") == "ACME",
        r["stdout"][:80],
    )


# ─────────────────────────────────────────────
# Phase 4：status 指令
# ─────────────────────────────────────────────

def phase_status(skill: Path):
    section("Phase 4 — status 指令")

    r = run(skill, "status")
    check("status 執行成功", r["ok"], r["stderr"] if not r["ok"] else "")

    if r["parsed"]:
        check("status 包含 connectivity 欄位", "connectivity" in r["parsed"])
        check("status 包含 inferred_project 欄位", "inferred_project" in r["parsed"])
        check("status.connectivity 值為 healthy", r["parsed"].get("connectivity") == "healthy")
        print(f"\n  {INFO} status 完整輸出：")
        print("  " + json.dumps(r["parsed"], indent=2, ensure_ascii=False).replace("\n", "\n  "))


# ─────────────────────────────────────────────
# Phase 5：錯誤處理
# ─────────────────────────────────────────────

def phase_error_handling(skill: Path):
    section("Phase 5 — 錯誤處理")

    # 無效 JSON data
    r = run(skill, "set", "--cat", "cache", "--entity", "test", "--attr", "bad",
            "--data", "not-valid-json")
    check("無效 JSON --data 回傳非零退出碼", not r["ok"])

    # 錯誤的 Redis URL
    r = subprocess.run(
        [sys.executable, str(skill), "ping", "--url", "redis://localhost:19999"],
        capture_output=True, text=True
    )
    check("無效 Redis URL 時 ping 回傳非零退出碼", r.returncode != 0)


# ─────────────────────────────────────────────
# Phase 6：Agent 認知同步工作流程示範
# 這是 Agent 應該學會的正確使用模式
# ─────────────────────────────────────────────

def phase_agent_workflow(skill: Path):
    section("Phase 6 — Agent 認知同步工作流程示範")

    print(f"""
  {INFO} 此 Phase 示範 Agent 在 session 開始時的正確工作流程。
       這是 Agent 最常用錯的部分。
    """)

    # Step 1: 健康預檢
    print("  [Step 1] Session Bootstrap — 先 ping 確認 Redis 存活")
    r = run(skill, "ping", project=None)
    check("ping 成功才繼續", r["ok"])
    if not r["ok"]:
        print(f"  {FAIL} Redis 不可用，Agent 應該在此中止並通知使用者")
        return

    # Step 2: 讀取 status 一次取得全局狀態
    print("\n  [Step 2] 一次 status 取得身份、斷點、路線圖（不要分三次 get）")
    r = run(skill, "status")
    check("status 一次取回全局狀態", r["ok"])

    # Step 3: 寫入 checkpoint
    print("\n  [Step 3] 任務執行中 — 寫入 checkpoint 供下次 session 恢復")
    checkpoint = {"task": "refactor auth module", "step": "analyzing dependencies", "ts": int(time.time())}
    r = run(skill, "set", "--cat", "state",
            "--entity", "persistence_test", "--attr", "latest_checkpoint",
            "--data", json.dumps(checkpoint))
    check("寫入任務斷點 (latest_checkpoint)", r["ok"])

    # Step 4: 驗證下次 session 能讀回
    print("\n  [Step 4] 模擬下次 session 恢復 — 讀取 latest_checkpoint")
    r = run(skill, "get", "--cat", "state",
            "--entity", "persistence_test", "--attr", "latest_checkpoint")
    check(
        "下次 session 讀回斷點",
        r["ok"] and r["parsed"] is not None and r["parsed"].get("task") == "refactor auth module",
        r["stdout"][:100],
    )

    # Step 5: 示範錯誤模式（Agent 不應該這樣做）
    print(f"\n  {WARN} 常見錯誤模式（Agent 不應該這樣做）：")
    print("       ✗ 每次都先 ls / pwd 來確認環境 → 違反 Zero-Probe Rule")
    print("       ✗ 硬編碼 --project myproject → 應讓腳本從 cwd 自動推論")
    print("       ✗ 不 ping 就直接大量 set → Redis 掛掉時會靜默失敗")
    print("       ✗ 分三次 get 取 identity/checkpoint/roadmap → 應用 status 一次取回")
    print("       ✗ 不帶 --agent → _meta.agent 變成 unknown-agent，無法追蹤來源")


# ─────────────────────────────────────────────
# 總結
# ─────────────────────────────────────────────

def summary():
    section("測試結果總結")
    passed = sum(1 for _, ok in results if ok)
    total  = len(results)
    failed = [(name, ok) for name, ok in results if not ok]

    print(f"\n  {PASS} 通過：{passed} / {total}")
    if failed:
        print(f"  {FAIL} 失敗：{len(failed)}")
        for name, _ in failed:
            print(f"       - {name}")
    print()
    return len(failed) == 0


# ─────────────────────────────────────────────
# 進入點
# ─────────────────────────────────────────────

def main():
    global TEST_AGENT
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--skill-path", default=str(DEFAULT_SKILL_PATH),
                        help=f"redis_submemory.py 路徑（預設：{DEFAULT_SKILL_PATH}）")
    parser.add_argument("--agent", default=TEST_AGENT,
                        help="測試用 agent 名稱")
    args = parser.parse_args()

    skill = Path(args.skill_path)
    TEST_AGENT = args.agent

    print(f"\nredis-submemory 技能測試")
    print(f"skill  : {skill}")
    print(f"agent  : {TEST_AGENT}")
    print(f"project: {TEST_PROJECT}")
    print(f"redis  : {os.getenv('REDIS_URL', 'redis://localhost:6379/0')}")

    phase_prerequisites(skill)
    phase_crud(skill)
    phase_inference(skill)
    phase_cross_project(skill)
    phase_status(skill)
    phase_error_handling(skill)
    phase_agent_workflow(skill)

    ok = summary()
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
