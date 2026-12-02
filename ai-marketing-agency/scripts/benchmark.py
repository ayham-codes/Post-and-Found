"""Performance test (NFR-01/02): latency of key endpoints via the in-process ASGI client.
Run from project root: python scripts/benchmark.py  → ml/reports/performance.json"""
import json, os, statistics, sys, tempfile, time
from datetime import date, timedelta
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
os.environ["MARKETMIND_DB"] = str(Path(tempfile.mkdtemp()) / "bench.db")
os.environ["MARKETMIND_DISABLE_LLM"] = "1"
sys.path.insert(0, str(ROOT / "backend"))
from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402

def timeit(fn, n):
    xs = []
    for _ in range(n):
        t = time.perf_counter(); r = fn(); xs.append((time.perf_counter() - t) * 1000)
        assert r.status_code < 300, r.text
    xs.sort()
    return {"n": n, "mean_ms": round(statistics.mean(xs), 2), "p50_ms": round(xs[n // 2], 2),
            "p95_ms": round(xs[int(n * 0.95) - 1], 2), "max_ms": round(xs[-1], 2)}

with TestClient(app) as c:
    tok = c.post("/api/auth/register", json={"email": "b@b.com", "full_name": "Bench", "password": "Passw0rd!"}).json()["token"]
    h = {"Authorization": f"Bearer {tok}"}
    bid = c.post("/api/brands", headers=h, json={"name": "Bench Cafe", "industry": "Cafe", "description": "A cafe in Giza for testing.",
          "target_audience": "Students", "tone": "Friendly"}).json()["id"]
    start = (date.today() + timedelta(days=1)).isoformat()
    res = {
        "POST /api/auth/login": timeit(lambda: c.post("/api/auth/login", json={"email": "b@b.com", "password": "Passw0rd!"}), 30),
        "POST /api/predict": timeit(lambda: c.post("/api/predict", headers=h, json={"post_type": "Photo", "objective": "product", "month": 5, "weekday": 3, "hour": 20}), 100),
        "POST /api/schedule/best-slots": timeit(lambda: c.post("/api/schedule/best-slots", headers=h, json={"post_type": "Photo", "objective": "product", "month": 5}), 100),
        "POST /api/content/generate (template)": timeit(lambda: c.post("/api/content/generate", headers=h, json={"brand_id": bid, "topic": "iced latte"}), 50),
        "GET /api/brands/{id}/dashboard": timeit(lambda: c.get(f"/api/brands/{bid}/dashboard", headers=h), 100),
        "POST /api/campaigns (4 weeks x 3 posts)": timeit(lambda: c.post("/api/campaigns", headers=h, json={"brand_id": bid, "name": "Bench", "objective": "product", "start_date": start, "weeks": 4, "posts_per_week": 3, "budget_egp": 1200, "focus": "coffee"}), 10),
    }
out = ROOT / "ml" / "reports" / "performance.json"
out.write_text(json.dumps(res, indent=2)); print(json.dumps(res, indent=2))
