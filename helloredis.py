import redis
import sys

def main():
    print("🚀 Hello from the previous session!")
    try:
        r = redis.from_url("redis://localhost:6379/0", decode_responses=True)
        count = r.incr("reboot_challenge:execution_count")
        print(f"📈 Execution count incremented: {count}")
        print("✅ Redis connectivity verified within the script.")
    except Exception as e:
        print(f"❌ Failed to connect to Redis: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
