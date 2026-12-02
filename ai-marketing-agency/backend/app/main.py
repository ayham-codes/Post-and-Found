"""MarketMind REST API (FastAPI). Run: uvicorn app.main:app --reload  (from backend/)."""
from __future__ import annotations

import json
from contextlib import asynccontextmanager
from datetime import date, datetime
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from . import db
from .ai import campaign_planner, content_studio, engagement, guardrails, scheduler
from .auth import create_session, current_user, hash_password, require_admin, verify_password
from .schemas import (BrandIn, CampaignIn, ContentPatch, GenerateIn, LoginIn, PerformanceIn, PredictIn,
                      RegisterIn, SlotsIn, UserPatch)

@asynccontextmanager
async def lifespan(_: FastAPI):
    db.init_db()
    yield


app = FastAPI(title="MarketMind API", version="1.0.0", lifespan=lifespan,
              description="AI-powered virtual marketing agency for Egyptian SMEs")
FRONTEND = Path(__file__).resolve().parents[2] / "frontend"


# ------------------------------------------------------------------ helpers
def _own_brand(conn, brand_id: int, user: dict) -> dict:
    row = conn.execute("SELECT * FROM brands WHERE id=?", (brand_id,)).fetchone()
    if row is None or (row["user_id"] != user["id"] and user["role"] != "admin"):
        raise HTTPException(404, "Brand not found")
    return dict(row)


def _own_content(conn, content_id: int, user: dict) -> dict:
    row = conn.execute("SELECT c.*, b.user_id, b.languages FROM contents c JOIN brands b ON b.id=c.brand_id "
                       "WHERE c.id=?", (content_id,)).fetchone()
    if row is None or (row["user_id"] != user["id"] and user["role"] != "admin"):
        raise HTTPException(404, "Content not found")
    return db.row_to_dict(row)


def _predict_for(post_type: str, objective: str, when: datetime, paid: bool) -> float:
    return engagement.predict(post_type, objective, when.month, scheduler.weekday_index(when.date()),
                              when.hour, paid)["probability_high"]


# ------------------------------------------------------------------ health & auth
@app.get("/api/health")
def health():
    meta = engagement.model_info()
    return {"status": "ok", "model": meta["model_name"], "llm_enabled": content_studio._has_credentials()}


@app.post("/api/auth/register", status_code=201)
def register(body: RegisterIn):
    with db.get_conn() as c:
        if c.execute("SELECT 1 FROM users WHERE email=?", (body.email.lower(),)).fetchone():
            raise HTTPException(409, "Email already registered")
        cur = c.execute("INSERT INTO users(email, full_name, password_hash) VALUES (?,?,?)",
                        (body.email.lower(), body.full_name, hash_password(body.password)))
        token = create_session(c, cur.lastrowid)
        db.audit(c, cur.lastrowid, "register", body.email.lower())
    return {"token": token, "user": {"id": cur.lastrowid, "email": body.email.lower(), "full_name": body.full_name,
                                     "role": "owner"}}


@app.post("/api/auth/login")
def login(body: LoginIn):
    with db.get_conn() as c:
        row = c.execute("SELECT * FROM users WHERE email=?", (body.email.lower(),)).fetchone()
        if row is None or not verify_password(body.password, row["password_hash"]):
            db.audit(c, None, "login_failed", body.email.lower())
            raise HTTPException(401, "Invalid email or password")
        if not row["is_active"]:
            raise HTTPException(403, "Account disabled")
        token = create_session(c, row["id"])
        db.audit(c, row["id"], "login")
    return {"token": token, "user": {k: row[k] for k in ("id", "email", "full_name", "role")}}


@app.post("/api/auth/logout")
def logout(user: dict = Depends(current_user)):
    with db.get_conn() as c:
        c.execute("DELETE FROM sessions WHERE token=?", (user["token"],))
    return {"ok": True}


@app.get("/api/auth/me")
def me(user: dict = Depends(current_user)):
    return {k: user[k] for k in ("id", "email", "full_name", "role")}


# ------------------------------------------------------------------ brands
@app.get("/api/brands")
def list_brands(user: dict = Depends(current_user)):
    with db.get_conn() as c:
        rows = c.execute("SELECT * FROM brands WHERE user_id=? ORDER BY id DESC", (user["id"],)).fetchall()
    return [dict(r) for r in rows]


@app.post("/api/brands", status_code=201)
def create_brand(body: BrandIn, user: dict = Depends(current_user)):
    with db.get_conn() as c:
        cur = c.execute(
            "INSERT INTO brands(user_id,name,industry,description,target_audience,tone,languages,location,"
            "monthly_budget_egp) VALUES (?,?,?,?,?,?,?,?,?)",
            (user["id"], body.name, body.industry, body.description, body.target_audience, body.tone,
             body.languages, body.location, body.monthly_budget_egp))
        db.audit(c, user["id"], "brand_create", body.name)
        return dict(c.execute("SELECT * FROM brands WHERE id=?", (cur.lastrowid,)).fetchone())


@app.get("/api/brands/{brand_id}")
def get_brand(brand_id: int, user: dict = Depends(current_user)):
    with db.get_conn() as c:
        return _own_brand(c, brand_id, user)


@app.put("/api/brands/{brand_id}")
def update_brand(brand_id: int, body: BrandIn, user: dict = Depends(current_user)):
    with db.get_conn() as c:
        _own_brand(c, brand_id, user)
        c.execute("UPDATE brands SET name=?,industry=?,description=?,target_audience=?,tone=?,languages=?,"
                  "location=?,monthly_budget_egp=? WHERE id=?",
                  (body.name, body.industry, body.description, body.target_audience, body.tone, body.languages,
                   body.location, body.monthly_budget_egp, brand_id))
        return dict(c.execute("SELECT * FROM brands WHERE id=?", (brand_id,)).fetchone())


@app.delete("/api/brands/{brand_id}", status_code=204)
def delete_brand(brand_id: int, user: dict = Depends(current_user)):
    with db.get_conn() as c:
        _own_brand(c, brand_id, user)
        c.execute("DELETE FROM brands WHERE id=?", (brand_id,))
        db.audit(c, user["id"], "brand_delete", str(brand_id))


# ------------------------------------------------------------------ AI: content studio
@app.post("/api/content/generate", status_code=201)
def generate_content(body: GenerateIn, user: dict = Depends(current_user)):
    with db.get_conn() as c:
        brand = _own_brand(c, body.brand_id, user)
    req = body.model_dump()
    out = content_studio.generate(brand, req)
    langs = brand["languages"].split(",")
    flags = guardrails.check(out["caption_en"], out["caption_ar"], out["hashtags"], body.platform, langs)
    month = date.today().month
    slots = scheduler.best_slots(body.post_type, body.objective, month, paid=False, top_k=3)
    with db.get_conn() as c:
        cur = c.execute(
            "INSERT INTO contents(brand_id,platform,objective,post_type,topic,caption_en,caption_ar,hashtags,"
            "call_to_action,image_prompt,generator,guardrail_flags,predicted_high_prob) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (brand["id"], body.platform, body.objective, body.post_type, body.topic, out["caption_en"],
             out["caption_ar"], json.dumps(out["hashtags"], ensure_ascii=False), out["call_to_action"],
             out["image_prompt"], out["generator"], json.dumps(flags), slots[0]["probability_high"]))
        db.audit(c, user["id"], "content_generate", f"brand={brand['id']} generator={out['generator']}")
        content = db.row_to_dict(c.execute("SELECT * FROM contents WHERE id=?", (cur.lastrowid,)).fetchone())
    return {"content": content, "rationale": out.get("rationale", ""), "best_slots": slots}


@app.get("/api/brands/{brand_id}/contents")
def list_contents(brand_id: int, user: dict = Depends(current_user)):
    with db.get_conn() as c:
        _own_brand(c, brand_id, user)
        rows = c.execute("SELECT * FROM contents WHERE brand_id=? ORDER BY COALESCE(scheduled_at, created_at)",
                         (brand_id,)).fetchall()
    return [db.row_to_dict(r) for r in rows]


@app.patch("/api/contents/{content_id}")
def patch_content(content_id: int, body: ContentPatch, user: dict = Depends(current_user)):
    with db.get_conn() as c:
        cur = _own_content(c, content_id, user)
        upd = {k: v for k, v in body.model_dump().items() if v is not None}
        merged = {**cur, **upd}
        if "scheduled_at" in upd:
            try:
                when = datetime.fromisoformat(upd["scheduled_at"])
            except ValueError:
                raise HTTPException(422, "scheduled_at must be ISO datetime")
            upd["predicted_high_prob"] = _predict_for(merged["post_type"], merged["objective"], when,
                                                      bool(merged["paid"]))
            upd.setdefault("status", "scheduled")
        elif "paid" in upd and merged.get("scheduled_at"):
            upd["predicted_high_prob"] = _predict_for(merged["post_type"], merged["objective"],
                                                      datetime.fromisoformat(merged["scheduled_at"]), bool(upd["paid"]))
        if {"caption_en", "caption_ar", "hashtags"} & upd.keys():
            upd["guardrail_flags"] = guardrails.check(merged["caption_en"], merged["caption_ar"], merged["hashtags"],
                                                      merged["platform"], cur["languages"].split(","))
        if upd.get("status") == "approved" and any(f["severity"] == "high" for f in
                                                    upd.get("guardrail_flags", cur["guardrail_flags"])):
            raise HTTPException(409, "Resolve high-severity guardrail flags before approving")
        for k in ("hashtags", "guardrail_flags"):
            if k in upd:
                upd[k] = json.dumps(upd[k], ensure_ascii=False)
        if "paid" in upd:
            upd["paid"] = int(upd["paid"])
        if upd:
            sets = ", ".join(f"{k}=?" for k in upd)
            c.execute(f"UPDATE contents SET {sets} WHERE id=?", (*upd.values(), content_id))
            db.audit(c, user["id"], "content_update", f"id={content_id} fields={','.join(upd)}")
        return db.row_to_dict(c.execute("SELECT * FROM contents WHERE id=?", (content_id,)).fetchone())


@app.delete("/api/contents/{content_id}", status_code=204)
def delete_content(content_id: int, user: dict = Depends(current_user)):
    with db.get_conn() as c:
        _own_content(c, content_id, user)
        c.execute("DELETE FROM contents WHERE id=?", (content_id,))


# ------------------------------------------------------------------ AI: predictor & scheduler
@app.post("/api/predict")
def predict(body: PredictIn, user: dict = Depends(current_user)):
    return engagement.predict(**body.model_dump())


@app.post("/api/schedule/best-slots")
def best_slots(body: SlotsIn, user: dict = Depends(current_user)):
    return {"slots": scheduler.best_slots(**body.model_dump())}


# ------------------------------------------------------------------ AI: campaign planner
@app.post("/api/campaigns", status_code=201)
def create_campaign(body: CampaignIn, user: dict = Depends(current_user)):
    with db.get_conn() as c:
        brand = _own_brand(c, body.brand_id, user)
    result = campaign_planner.plan(brand, body.name, body.objective, body.start_date, body.weeks,
                                   body.posts_per_week, body.budget_egp, body.focus, body.platform)
    with db.get_conn() as c:
        cur = c.execute("INSERT INTO campaigns(brand_id,name,objective,start_date,weeks,posts_per_week,budget_egp,"
                        "plan_json) VALUES (?,?,?,?,?,?,?,?)",
                        (brand["id"], body.name, body.objective, body.start_date.isoformat(), body.weeks,
                         body.posts_per_week, body.budget_egp, json.dumps(result["summary"])))
        cid = cur.lastrowid
        for p in result["posts"]:
            c.execute(
                "INSERT INTO contents(brand_id,campaign_id,platform,objective,post_type,topic,caption_en,caption_ar,"
                "hashtags,call_to_action,image_prompt,generator,guardrail_flags,status,scheduled_at,paid,"
                "predicted_high_prob) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (brand["id"], cid, p["platform"], p["objective"], p["post_type"], p["topic"], p["caption_en"],
                 p["caption_ar"], json.dumps(p["hashtags"], ensure_ascii=False), p["call_to_action"],
                 p["image_prompt"], p["generator"], json.dumps(p["guardrail_flags"]), "draft", p["datetime"],
                 int(p["paid"]), p["probability_high"]))
        db.audit(c, user["id"], "campaign_create", f"id={cid} posts={len(result['posts'])}")
    result["id"] = cid
    return result


@app.get("/api/brands/{brand_id}/campaigns")
def list_campaigns(brand_id: int, user: dict = Depends(current_user)):
    with db.get_conn() as c:
        _own_brand(c, brand_id, user)
        return [db.row_to_dict(r) for r in
                c.execute("SELECT * FROM campaigns WHERE brand_id=? ORDER BY id DESC", (brand_id,)).fetchall()]


# ------------------------------------------------------------------ performance dashboard
@app.post("/api/contents/{content_id}/performance", status_code=201)
def add_performance(content_id: int, body: PerformanceIn, user: dict = Depends(current_user)):
    with db.get_conn() as c:
        _own_content(c, content_id, user)
        c.execute("INSERT INTO performance(content_id,reach,likes,comments,shares) VALUES (?,?,?,?,?)",
                  (content_id, body.reach, body.likes, body.comments, body.shares))
        c.execute("UPDATE contents SET status='published' WHERE id=?", (content_id,))
    return {"ok": True}


@app.get("/api/brands/{brand_id}/dashboard")
def dashboard(brand_id: int, user: dict = Depends(current_user)):
    with db.get_conn() as c:
        _own_brand(c, brand_id, user)
        status = {r["status"]: r["n"] for r in c.execute(
            "SELECT status, COUNT(*) n FROM contents WHERE brand_id=? GROUP BY status", (brand_id,))}
        perf = c.execute(
            "SELECT c.id, c.post_type, c.objective, c.predicted_high_prob, p.reach, p.likes, p.comments, p.shares "
            "FROM performance p JOIN contents c ON c.id=p.content_id WHERE c.brand_id=? ORDER BY p.id",
            (brand_id,)).fetchall()
        flagged = c.execute("SELECT COUNT(*) FROM contents WHERE brand_id=? AND guardrail_flags!='[]'",
                            (brand_id,)).fetchone()[0]
        upcoming = [db.row_to_dict(r) for r in c.execute(
            "SELECT id, scheduled_at, post_type, objective, predicted_high_prob, status FROM contents "
            "WHERE brand_id=? AND scheduled_at IS NOT NULL ORDER BY scheduled_at LIMIT 10", (brand_id,))]
    rows = [dict(r) for r in perf]
    for r in rows:
        r["engagement_rate"] = round((r["likes"] + r["comments"] + r["shares"]) / r["reach"], 4) if r["reach"] else 0
    reach = sum(r["reach"] for r in rows)
    inter = sum(r["likes"] + r["comments"] + r["shares"] for r in rows)
    return {
        "posts_by_status": status, "flagged_posts": flagged, "upcoming": upcoming,
        "kpis": {"published_with_results": len(rows), "total_reach": reach, "total_interactions": inter,
                 "avg_engagement_rate": round(inter / reach, 4) if reach else 0},
        "results": rows,
    }


# ------------------------------------------------------------------ admin
@app.get("/api/admin/stats")
def admin_stats(admin: dict = Depends(require_admin)):
    with db.get_conn() as c:
        q = lambda sql: c.execute(sql).fetchone()[0]  # noqa: E731
        return {
            "users": q("SELECT COUNT(*) FROM users"), "brands": q("SELECT COUNT(*) FROM brands"),
            "contents": q("SELECT COUNT(*) FROM contents"), "campaigns": q("SELECT COUNT(*) FROM campaigns"),
            "flagged_contents": q("SELECT COUNT(*) FROM contents WHERE guardrail_flags!='[]'"),
            "llm_generated": q("SELECT COUNT(*) FROM contents WHERE generator='claude'"),
            "template_generated": q("SELECT COUNT(*) FROM contents WHERE generator='template'"),
        }


@app.get("/api/admin/users")
def admin_users(admin: dict = Depends(require_admin)):
    with db.get_conn() as c:
        return [dict(r) for r in c.execute(
            "SELECT u.id,u.email,u.full_name,u.role,u.is_active,u.created_at,COUNT(b.id) brands FROM users u "
            "LEFT JOIN brands b ON b.user_id=u.id GROUP BY u.id ORDER BY u.id")]


@app.patch("/api/admin/users/{user_id}")
def admin_patch_user(user_id: int, body: UserPatch, admin: dict = Depends(require_admin)):
    if user_id == admin["id"]:
        raise HTTPException(400, "Admins cannot disable themselves")
    with db.get_conn() as c:
        c.execute("UPDATE users SET is_active=? WHERE id=?", (int(body.is_active), user_id))
        if not body.is_active:
            c.execute("DELETE FROM sessions WHERE user_id=?", (user_id,))
        db.audit(c, admin["id"], "user_" + ("enable" if body.is_active else "disable"), str(user_id))
    return {"ok": True}


@app.get("/api/admin/audit")
def admin_audit(limit: int = 100, admin: dict = Depends(require_admin)):
    with db.get_conn() as c:
        return [dict(r) for r in c.execute("SELECT * FROM audit_log ORDER BY id DESC LIMIT ?", (min(limit, 500),))]


@app.get("/api/admin/model")
def admin_model(admin: dict = Depends(require_admin)):
    return engagement.model_info()


# ------------------------------------------------------------------ frontend (single-page app)
if FRONTEND.exists():
    app.mount("/static", StaticFiles(directory=FRONTEND), name="static")

    @app.get("/")
    def index():
        return FileResponse(FRONTEND / "index.html")
