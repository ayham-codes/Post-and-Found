# Appendix E: API Documentation

All endpoints are under `/api`, accept and return JSON, and — except health, register and login — require the header `Authorization: Bearer <token>`. Interactive documentation with request and response schemas is generated automatically by FastAPI at `http://localhost:8000/docs`. Error responses use the standard FastAPI form `{"detail": ...}` with status 401 (not authenticated), 403 (not an administrator), 404 (not found or not owned), 409 (conflict) or 422 (validation error).

## E.1 Endpoint Reference

Table E.1 lists all endpoints.

Table: Table E.1: REST API endpoints
| Method | Path | Role | Description |
|---|---|---|---|
| GET | /api/health | Public | Service status and whether the LLM is enabled |
| POST | /api/auth/register | Public | Create an owner account (full_name, email, password ≥ 8 chars) → 201 |
| POST | /api/auth/login | Public | Returns `token` (valid 12 h) and the user |
| POST | /api/auth/logout | User | Deletes the current session |
| GET | /api/auth/me | User | Current user |
| GET | /api/brands | Owner | List own brands |
| POST | /api/brands | Owner | Create brand (name, industry, description, target_audience, tone, languages, location, monthly_budget_egp) → 201 |
| GET | /api/brands/{id} | Owner | Brand details |
| PUT | /api/brands/{id} | Owner | Update brand |
| DELETE | /api/brands/{id} | Owner | Delete brand and its campaigns, posts and results → 204 |
| POST | /api/content/generate | Owner | Generate a post: brand_id, platform, post_type, objective, topic, topic_ar?, extra? → content, rationale, best_slots |
| GET | /api/brands/{id}/contents | Owner | Content library of a brand |
| PATCH | /api/contents/{id} | Owner | Edit captions/hashtags, status, scheduled_at, paid; re-runs guardrails / prediction; 409 if approving with high-severity flags |
| DELETE | /api/contents/{id} | Owner | Delete a post → 204 |
| POST | /api/predict | User | Engagement prediction: post_type, objective, month, weekday (1 = Sunday), hour, paid |
| POST | /api/schedule/best-slots | User | Top-k slots: post_type, objective, month, paid, top_k (1–7) |
| POST | /api/campaigns | Owner | Create campaign: brand_id, name, objective, start_date, weeks (1–8), posts_per_week (1–7), budget_egp, focus → 201 |
| GET | /api/brands/{id}/campaigns | Owner | List campaigns of a brand |
| POST | /api/contents/{id}/performance | Owner | Log reach, likes, comments, shares → 201; post marked published |
| GET | /api/brands/{id}/dashboard | Owner | KPIs, posts by status, upcoming schedule, predicted vs. actual |
| GET | /api/admin/stats | Admin | Counts of users, brands, posts, campaigns, flagged posts, LLM vs. template posts |
| GET | /api/admin/users | Admin | List users |
| PATCH | /api/admin/users/{id} | Admin | Enable/disable a user (`is_active`); disabling ends sessions; cannot disable self |
| GET | /api/admin/audit | Admin | Latest audit-log entries (`limit`, default 100) |
| GET | /api/admin/model | Admin | Model card of the deployed engagement model |

## E.2 Example: Generate a Post

Request:

```
POST /api/content/generate
Authorization: Bearer <token>
{"brand_id": 1, "platform": "instagram", "post_type": "Photo",
 "objective": "product", "topic": "our new mango cheesecake"}
```

Response (201, template mode, shortened):

```
{"content": {"id": 1, "status": "draft", "generator": "template",
   "caption_en": "Discover our new mango cheesecake at Sweet Corner Bakery. ...",
   "caption_ar": "اكتشف منتجنا الجديد في Sweet Corner Bakery. ...",
   "hashtags": ["#SweetCornerBakery", "#BakeryDesserts", "#CairoEgypt",
                "#Mango", "#Cheesecake", "#مصر"],
   "call_to_action": "Tap the link to order",
   "image_prompt": "Bright, natural-light photo of our new mango cheesecake ...",
   "guardrail_flags": [], "predicted_high_prob": 0.973},
 "rationale": "Template for a 'product' objective ...",
 "best_slots": [{"weekday_name": "Wednesday", "hour": 11, "probability_high": 0.973, "label": "High"},
                {"weekday_name": "Thursday", "hour": 11, "probability_high": 0.969, "label": "High"},
                {"weekday_name": "Friday", "hour": 11, "probability_high": 0.962, "label": "High"}]}
```

## E.3 Example: Engagement Prediction

```
POST /api/predict
{"post_type": "Link", "objective": "product", "month": 12, "weekday": 4, "hour": 9, "paid": false}

200 OK
{"probability_high": 0.311, "label": "Low",
 "explanation": "A link post for product showcase published on Wednesday at 09:00 has an
                 estimated 31% chance of an above-median engagement rate.",
 "tips": [{"change": "publish as a Photo post", "new_probability": 0.968, "uplift": 0.657},
          {"change": "publish at 11:00", "new_probability": 0.373, "uplift": 0.062}],
 "disclaimer": "Estimate learned from historical Facebook brand-page data; use as guidance,
                not a guarantee."}
```
