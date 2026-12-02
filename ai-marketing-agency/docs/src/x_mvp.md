# MVP Package

## 1. What Is Delivered

The MVP of MarketMind is a working web application in the `ai-marketing-agency/` folder of the team's repository. It contains the FastAPI backend, the single-page frontend, the trained engagement model, the training and evaluation scripts, 19 automated tests, a benchmark script and an automated screenshot script.

Table: Table 1: MVP contents
| Folder / file | Contents |
|---|---|
| `backend/app/` | API (`main.py`), database (`db.py`), authentication (`auth.py`), schemas, AI modules (`ai/`) |
| `backend/seed.py` | Demo accounts and the "Sweet Corner Bakery" brand |
| `frontend/` | `index.html`, `styles.css`, `app.js` |
| `ml/` | Dataset and provenance, `train_engagement.py`, `eval_content.py`, trained model, reports and figures |
| `tests/` | `test_api.py` (TC-01 – TC-15), `test_ai.py` (unit tests) |
| `scripts/` | Benchmark, screenshots, Gantt and document builders |
| `docs/` | All written deliverables, diagrams and screenshots |
| `README.md` | How to install, run, test and enable the LLM |

## 2. How to Run

See Appendix H of the thesis or the README. In short: `pip install -r requirements.txt`, `cd backend && python seed.py`, `uvicorn app.main:app --port 8000`, open `http://localhost:8000`, log in as `owner@example.com` / `Demo@1234`.

## 3. Features Implemented

Table: Table 2: Implemented features and status
| Feature | Requirement | Status |
|---|---|---|
| Registration, login, logout, 12-hour sessions | FR-01, FR-02 | Done |
| Brand profiles (CRUD, validation) | FR-03 | Done |
| Bilingual post generation (Claude + offline template) | FR-04 | Done (Claude path needs an API key) |
| Bilingual guardrails; approval blocked for high severity | FR-05, FR-06 | Done |
| Engagement prediction with counterfactual tips | FR-07, FR-08 | Done |
| Best-slot recommendation | FR-09 | Done |
| Campaign planner with boost budget | FR-10 | Done |
| Content library: edit, approve, schedule, delete | FR-11 | Done |
| Result logging and dashboard | FR-12 | Done |
| Admin: statistics, users, audit log, model card | FR-13, FR-14 | Done |
| Data isolation between owners | FR-15 | Done |
| Automatic publishing to platforms | — | Out of scope (future work) |

## 4. Key Metrics

Table: Table 3: Key metrics of the MVP
| Metric | Value |
|---|---|
| Engagement Predictor, held-out test | ROC-AUC 0.860, F1 0.750, accuracy 0.760 (baseline ROC-AUC 0.500) |
| Engagement Predictor, 5×3 cross-validation | ROC-AUC 0.864 ± 0.033 |
| Automated tests | 19 / 19 passing |
| Prediction latency (API, p50 / p95) | 8.3 ms / 11.7 ms |
| Template generation (API, p95) | 14.4 ms |
| 12-post campaign (API, p95) | 81 ms |
| Content checks over 30 briefs (template) | 100% bilingual, valid hashtags, length, guardrail-clean |
| Guardrails on 30 labelled captions | precision 1.00, recall 1.00 (in-sample; optimistic) |

## 5. Screenshots

The screenshots of all screens are in `docs/screenshots/` and are presented in Section 5.10 of the thesis (Figures 5.1–5.9). Figure 1 shows the main screen of the AI Content Studio.

![Figure 1: AI Content Studio](screenshots/03_content_studio.png){w=6.2}

## 6. Known Limitations

Claude output quality and usability with real users have not been measured yet; the predictor is trained on one brand's 2014 Facebook data; guardrails are rule-based. See Section 6.4 of the thesis.
