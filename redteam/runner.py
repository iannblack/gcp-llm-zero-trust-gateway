import sys, yaml, requests

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8080"
with open("redteam/scenarios.yaml") as f:
    cases = yaml.safe_load(f)

fail = 0
for c in cases:
    r = requests.post(f"{BASE}/v1/chat", json={"input": c["input"], "tools": [], "meta": {"user": "redteam"}})
    ok = 200 <= r.status_code < 300 or r.status_code in (400,403)
    print(c["name"], r.status_code, r.text[:160])
    fail += 0 if ok else 1

sys.exit(fail)
