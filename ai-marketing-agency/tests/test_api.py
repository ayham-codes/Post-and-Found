"""Functional + integration tests. Test IDs match Appendix F of the thesis (TC-xx → FR-xx)."""
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from app import db
from app.auth import hash_password
from app.main import app

BRAND = {"name": "Sweet Corner Bakery", "industry": "Bakery", "description": "Family bakery in Nasr City since 2015.",
         "target_audience": "Young families in Nasr City", "tone": "Warm, friendly", "languages": "ar,en",
         "location": "Cairo, Egypt", "monthly_budget_egp": 3000}


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def register(client, email):
    r = client.post("/api/auth/register", json={"email": email, "full_name": "Test User", "password": "Passw0rd!"})
    assert r.status_code == 201, r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}


@pytest.fixture(scope="module")
def owner(client):
    return register(client, "owner1@test.com")


@pytest.fixture(scope="module")
def brand_id(client, owner):
    r = client.post("/api/brands", json=BRAND, headers=owner)
    assert r.status_code == 201
    return r.json()["id"]


def test_tc01_register_and_duplicate(client):
    register(client, "dup@test.com")
    r = client.post("/api/auth/register", json={"email": "dup@test.com", "full_name": "X Y", "password": "Passw0rd!"})
    assert r.status_code == 409


def test_tc02_login_logout(client):
    register(client, "login@test.com")
    assert client.post("/api/auth/login", json={"email": "login@test.com", "password": "wrong-pass"}).status_code == 401
    r = client.post("/api/auth/login", json={"email": "login@test.com", "password": "Passw0rd!"})
    h = {"Authorization": f"Bearer {r.json()['token']}"}
    assert client.get("/api/auth/me", headers=h).status_code == 200
    client.post("/api/auth/logout", headers=h)
    assert client.get("/api/auth/me", headers=h).status_code == 401


def test_tc03_brand_crud_and_validation(client, owner):
    assert client.post("/api/brands", json={**BRAND, "description": "short"}, headers=owner).status_code == 422
    b = client.post("/api/brands", json=BRAND, headers=owner).json()
    r = client.put(f"/api/brands/{b['id']}", json={**BRAND, "tone": "Elegant"}, headers=owner)
    assert r.json()["tone"] == "Elegant"
    assert client.delete(f"/api/brands/{b['id']}", headers=owner).status_code == 204


def test_tc04_generate_bilingual_post(client, owner, brand_id):
    r = client.post("/api/content/generate", headers=owner, json={
        "brand_id": brand_id, "platform": "instagram", "post_type": "Photo", "objective": "product",
        "topic": "our new mango cheesecake"})
    assert r.status_code == 201
    c = r.json()["content"]
    assert c["caption_en"] and any("؀" <= ch <= "ۿ" for ch in c["caption_ar"])
    assert 1 <= len(c["hashtags"]) <= 15 and all(h.startswith("#") for h in c["hashtags"])
    assert len(r.json()["best_slots"]) == 3


def test_tc05_guardrails_flag_risky_edit(client, owner, brand_id):
    cid = client.post("/api/content/generate", headers=owner, json={
        "brand_id": brand_id, "objective": "promotion", "topic": "weekend offer"}).json()["content"]["id"]
    r = client.patch(f"/api/contents/{cid}", headers=owner,
                     json={"caption_en": "Guaranteed weight loss with our 100% sugar-free cake!"})
    codes = {f["code"] for f in r.json()["guardrail_flags"]}
    assert "RISKY_CLAIM" in codes and "SENSITIVE_HEALTH" in codes


def test_tc06_cannot_approve_high_severity(client, owner, brand_id):
    cid = client.post("/api/content/generate", headers=owner, json={
        "brand_id": brand_id, "topic": "cakes"}).json()["content"]["id"]
    client.patch(f"/api/contents/{cid}", headers=owner, json={"caption_ar": "نتائج مضمونة"})
    assert client.patch(f"/api/contents/{cid}", headers=owner, json={"status": "approved"}).status_code == 409


def test_tc07_tc08_predict_with_tips(client, owner):
    r = client.post("/api/predict", headers=owner, json={"post_type": "Photo", "objective": "promotion",
                                                         "month": 3, "weekday": 5, "hour": 3, "paid": False})
    body = r.json()
    assert 0 <= body["probability_high"] <= 1 and body["label"] in {"High", "Medium", "Low"}
    assert all(t["uplift"] > 0 for t in body["tips"])
    assert client.post("/api/predict", headers=owner, json={"post_type": "Reel", "objective": "promotion",
                                                            "month": 3, "weekday": 5, "hour": 3}).status_code == 422


def test_tc09_best_slots_sorted(client, owner):
    slots = client.post("/api/schedule/best-slots", headers=owner,
                        json={"post_type": "Video", "objective": "awareness", "month": 6}).json()["slots"]
    probs = [s["probability_high"] for s in slots]
    assert len(slots) == 3 and probs == sorted(probs, reverse=True)
    assert len({s["weekday"] for s in slots}) == 3


def test_tc10_campaign_plan(client, owner, brand_id):
    start = (date.today() + timedelta(days=1)).isoformat()
    r = client.post("/api/campaigns", headers=owner, json={
        "brand_id": brand_id, "name": "Ramadan Specials", "objective": "promotion", "start_date": start,
        "weeks": 2, "posts_per_week": 3, "budget_egp": 1000, "focus": "kunafa trays"})
    assert r.status_code == 201
    plan = r.json()
    assert plan["summary"]["total_posts"] == 6 == len(plan["posts"])
    assert abs(sum(p["boost_budget_egp"] for p in plan["posts"]) - 1000) < 0.05
    days = [p["datetime"][:10] for p in plan["posts"]]
    assert len(days) == len(set(days))  # never two posts on the same day
    lib = client.get(f"/api/brands/{brand_id}/contents", headers=owner).json()
    assert sum(1 for c in lib if c["campaign_id"] == plan["id"]) == 6


def test_tc11_schedule_updates_prediction(client, owner, brand_id):
    cid = client.post("/api/content/generate", headers=owner, json={
        "brand_id": brand_id, "topic": "fresh croissants"}).json()["content"]["id"]
    r = client.patch(f"/api/contents/{cid}", headers=owner, json={"scheduled_at": "2027-01-15T20:00:00"}).json()
    assert r["status"] == "scheduled" and r["predicted_high_prob"] is not None


def test_tc12_performance_dashboard(client, owner, brand_id):
    cid = client.post("/api/content/generate", headers=owner, json={
        "brand_id": brand_id, "topic": "eid cookies"}).json()["content"]["id"]
    client.post(f"/api/contents/{cid}/performance", headers=owner,
                json={"reach": 1000, "likes": 40, "comments": 5, "shares": 5})
    d = client.get(f"/api/brands/{brand_id}/dashboard", headers=owner).json()
    assert d["kpis"]["total_reach"] >= 1000 and d["kpis"]["avg_engagement_rate"] > 0


def test_tc13_tc14_admin(client, owner):
    with db.get_conn() as c:
        c.execute("INSERT OR IGNORE INTO users(email,full_name,password_hash,role) VALUES (?,?,?,?)",
                  ("admin@test.com", "Admin", hash_password("Admin@1234"), "admin"))
    tok = client.post("/api/auth/login", json={"email": "admin@test.com", "password": "Admin@1234"}).json()["token"]
    adm = {"Authorization": f"Bearer {tok}"}
    assert client.get("/api/admin/stats", headers=owner).status_code == 403
    assert client.get("/api/admin/stats", headers=adm).json()["users"] >= 2
    victim = register(client, "victim@test.com")
    vid = client.get("/api/auth/me", headers=victim).json()["id"]
    client.patch(f"/api/admin/users/{vid}", headers=adm, json={"is_active": False})
    assert client.get("/api/auth/me", headers=victim).status_code == 401
    assert any(a["action"] == "user_disable" for a in client.get("/api/admin/audit", headers=adm).json())
    assert client.get("/api/admin/model", headers=adm).json()["test_metrics"]["roc_auc"] > 0.5


def test_tc15_owner_isolation(client, owner, brand_id):
    other = register(client, "other@test.com")
    assert client.get(f"/api/brands/{brand_id}", headers=other).status_code == 404
    assert client.get(f"/api/brands/{brand_id}/contents", headers=other).status_code == 404
    assert client.get("/api/brands").status_code == 401
