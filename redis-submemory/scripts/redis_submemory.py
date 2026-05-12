import os
import sys
import argparse
import json
import time
import redis

# --- [次世代範式：自適應路徑解析] ---
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_ROOT = os.path.dirname(SCRIPT_DIR)


class RedisARSClient:
    """
    中性的 ARS (Agent Redis Schema) 客戶端。
    具備智能推論能力，減少 LLM 指令參數負擔。

    [Heredoc Architecture Note]
    本類別實作了「環境自動感應」：
    - 若無提供 URL，從環境變數或預設值推論。
    - 若無提供 Project，從當前工作目錄名稱推論。
    """

    def __init__(self, redis_url=None, project=None, agent_name=None):
        # [智能推論：URL] 優先順序：參數 > 環境變數 > 預設值
        self.url = redis_url or os.getenv("REDIS_URL", "redis://localhost:6379/0")

        # [智能推論：Project] 優先順序：參數 > 當前資料夾名稱
        self.project = project or os.path.basename(os.getcwd())

        # [智能推論：Agent] 優先順序：參數 > 環境變數 > 未知
        self.agent_name = agent_name or os.getenv("AGENT_NAME", "unknown-agent")

        self.client = redis.from_url(self.url, decode_responses=True)
        self.version = "1.5.0"

    def _get_help_heredoc(self):
        return """
# ARS Quick Reference (Heredoc)
- URL     : ${REDIS_URL:-redis://localhost:6379/0}
- Project : $(basename $(pwd))
- Category: {cache, state, index, shared}
- Logic   : Auto-fills project & URL if omitted.
        """

    def _build_key(self, category: str, entity: str, attribute: str, project: str = None) -> str:
        target_project = project or self.project
        return f"{target_project}:{category}:{entity}:{attribute}"

    def _wrap_data(self, data: dict, schema_name: str) -> str:
        return json.dumps({
            "_meta": {
                "agent": self.agent_name,
                "version": self.version,
                "timestamp": int(time.time()),
                "schema": schema_name
            },
            "data": data
        })

    def set_cache(self, entity: str, attribute: str, data: dict, ttl: int = 3600, category: str = "cache", project: str = None):
        key = self._build_key(category, entity, attribute, project=project)
        self.client.set(key, self._wrap_data(data, f"{category}_schema"), ex=ttl)

    def get_cache(self, entity: str, attribute: str, category: str = "cache", project: str = None) -> dict:
        key = self._build_key(category, entity, attribute, project=project)
        raw = self.client.get(key)
        if not raw:
            return None
        try:
            full_data = json.loads(raw)
            if "_meta" not in full_data or "data" not in full_data:
                return None
            return full_data["data"]
        except (redis.RedisError, json.JSONDecodeError):
            return None

    def ping(self) -> bool:
        try:
            return self.client.ping()
        except redis.RedisError:
            return False


def main():
    """
    [CLI Architecture Heredoc]
    本工具採用「智能參數省略」設計：
    1. ping   : 測試連通性。
    2. status : 取回專案全局狀態（身份、斷點、藍圖）。
    3. get    : 取回特定 ARS 節點資料。
    4. set    : 儲存特定 ARS 節點資料。
    推論邏輯 (Auto-Inference):
    - --url    : 若省略，優先讀取 $REDIS_URL，次之為 redis://localhost:6379/0。
    - --project: 若省略，自動取當前資料夾名稱。
    - --cat    : 預設為 'cache'，可選 {cache, state, index, shared}。
    - --agent  : 若省略，優先讀取 $AGENT_NAME，次之為 'unknown-agent'。
    """
    parser = argparse.ArgumentParser(description="Redis Submemory - Neutral ARS Interface")
    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # 共用參數 helper
    def add_common(p, with_project=False):
        p.add_argument("--url", default=None)
        p.add_argument("--agent", default=None, help="Agent identifier (fallback: $AGENT_NAME)")
        if with_project:
            p.add_argument("--project", default=None)

    # ping
    ping_p = subparsers.add_parser("ping", help="Check Redis connectivity")
    add_common(ping_p)

    # status
    status_p = subparsers.add_parser("status", help="Get full cognitive summary")
    add_common(status_p, with_project=True)

    # get
    get_p = subparsers.add_parser("get", help="Get ARS data")
    add_common(get_p, with_project=True)
    get_p.add_argument("--cat", default="cache", choices=["cache", "state", "index", "shared"])
    get_p.add_argument("--entity", required=True)
    get_p.add_argument("--attr", required=True)

    # set
    set_p = subparsers.add_parser("set", help="Set ARS data")
    add_common(set_p, with_project=True)
    set_p.add_argument("--cat", default="cache", choices=["cache", "state", "index", "shared"])
    set_p.add_argument("--entity", required=True)
    set_p.add_argument("--attr", required=True)
    set_p.add_argument("--data", required=True, help="JSON data string")
    set_p.add_argument("--ttl", type=int, default=3600)

    args = parser.parse_args()

    client = RedisARSClient(
        redis_url=getattr(args, 'url', None),
        project=getattr(args, 'project', None),
        agent_name=getattr(args, 'agent', None),
    )

    if args.command == "ping":
        if client.ping():
            print(json.dumps({"status": "healthy", "url": client.url, "project": client.project}))
        else:
            print(json.dumps({"status": "unreachable", "url": client.url}), file=sys.stderr)
            sys.exit(1)

    elif args.command == "status":
        if not client.ping():
            print(json.dumps({"status": "unreachable", "url": client.url}), file=sys.stderr)
            sys.exit(1)
        summary = {
            "connectivity": "healthy",
            "inferred_project": client.project,
            "identity": client.get_cache("user_preference", "identity", category="shared", project="global_user_profile"),
            "latest_checkpoint": client.get_cache("persistence_test", "latest_checkpoint", category="state"),
            "roadmap": client.get_cache("architecture", "roadmap", category="index")
        }
        print(json.dumps(summary, indent=2, ensure_ascii=False))

    elif args.command == "get":
        data = client.get_cache(args.entity, args.attr, category=args.cat)
        print(json.dumps(data, indent=2, ensure_ascii=False))

    elif args.command == "set":
        try:
            data_dict = json.loads(args.data)
            client.set_cache(args.entity, args.attr, data_dict, ttl=args.ttl, category=args.cat)
            print("OK")
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)


if __name__ == "__main__":
    main()
