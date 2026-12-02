# MarketMind — AI-Powered Virtual Marketing Agency for Egyptian SMEs

Graduation project (GRAD 1). MarketMind gives small businesses the core services of a marketing agency:
bilingual (Arabic/English) content writing, engagement prediction, smart scheduling, campaign planning,
responsible-AI guardrails and a results dashboard.

| Module | What it does | Code |
|---|---|---|
| Brand Profile | Stores the business's identity, audience, tone, languages, budget | `backend/app/main.py` (brands) |
| AI Content Studio | Generates bilingual posts with Claude (template fallback offline) | `backend/app/ai/content_studio.py` |
| Content Guardrails | Flags risky claims, sensitive topics, length/hashtag problems | `backend/app/ai/guardrails.py` |
| Engagement Predictor | Gradient-boosting model (ROC-AUC 0.86) + counterfactual tips | `backend/app/ai/engagement.py`, `ml/train_engagement.py` |
| Smart Scheduler | Ranks weekday/hour slots with the predictor | `backend/app/ai/scheduler.py` |
| Campaign Planner | Multi-week calendar: content mix → slots → captions → boost budget | `backend/app/ai/campaign_planner.py` |
| Performance Dashboard | Logs real results, KPIs, predicted vs. actual | `backend/app/main.py` (dashboard) |
| Admin Panel | Users, stats, model card, audit log | `backend/app/main.py` (admin) |

## Folder structure
```
ai-marketing-agency/
├── backend/app/        FastAPI app (main.py, db.py, auth.py, schemas.py, ai/)
├── backend/seed.py     demo accounts + sample brand
├── frontend/           single-page web app (HTML/CSS/vanilla JS, served by FastAPI)
├── ml/                 dataset, training & evaluation scripts, trained model, reports & figures
├── tests/              pytest functional/integration/unit tests (19 tests)
├── scripts/            benchmark, screenshots, diagram & document generators
└── docs/               all graduation deliverables (thesis, charter, manuals, deck, poster, …)
```

## How to run (Python 3.10+)
```bash
cd ai-marketing-agency
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python ml/train_engagement.py        # optional: re-trains the model (a trained model is already in ml/models)
cd backend && python seed.py         # creates marketmind.db with demo data
uvicorn app.main:app --reload --port 8000
```
Open http://localhost:8000 — the frontend is served by the backend (no separate build).
Interactive API docs: http://localhost:8000/docs

### Demo accounts
| Role | Email | Password |
|---|---|---|
| Business owner | owner@example.com | Demo@1234 |
| Admin | admin@example.com | Admin@1234 |

### Enabling the LLM (Claude)
Without credentials the Content Studio uses its offline bilingual template generator (labelled "Template").
To use Claude, set an Anthropic API key before starting the server:
```bash
export ANTHROPIC_API_KEY=sk-ant-...           # Windows PowerShell: $env:ANTHROPIC_API_KEY="sk-ant-..."
export MARKETMIND_LLM_MODEL=claude-opus-5-5   # optional, this is the default
```
The request uses JSON-schema structured output and the API's server-side refusal fallback; any failure
falls back to templates so the demo never breaks.

### Database
SQLite file `backend/marketmind.db` (override with `MARKETMIND_DB=/path/file.db`). Schema is created on startup
(`backend/app/db.py`). Delete the file and re-run `seed.py` to reset.

### AI inference service
The AI runs in-process inside the API (no separate service): the trained scikit-learn pipeline is loaded once
from `ml/models/engagement_model.joblib` (override with `MARKETMIND_MODEL_PATH`).

## Tests & evaluation
```bash
python -m pytest -q tests               # 19 functional, integration and unit tests
python scripts/benchmark.py             # latency → ml/reports/performance.json
python ml/eval_content.py               # content checks + guardrail precision/recall → ml/reports/content_eval.json
```

## Dataset
UCI "Facebook metrics" (Moro, Rita & Vala, 2016), 500 real brand posts, CC BY 4.0 — see `ml/data/DATA_SOURCE.md`.

## Graduation deliverables (`docs/deliverables/`)
| # | Deliverable | File(s) |
|---|---|---|
| 1 | Project Charter + Risk/Ethics + Gantt | `01_Project_Charter_Risk_Ethics_Gantt.docx/.pdf` |
| 2 | Phase 1 Report | `02_Phase1_Report.docx/.pdf` |
| 3 | Literature Survey | `03_Literature_Survey.docx/.pdf` |
| 4 | System Analysis & Architecture Pack | `04_System_Analysis_Architecture_Pack.docx/.pdf` |
| 5 | AI Design Dossier | `05_AI_Design_Dossier.docx/.pdf` |
| 6 | Methodology & Implementation | `06_Methodology_Implementation.docx/.pdf` |
| 7 | MVP (code in this folder + package doc) | `07_MVP_Package.docx/.pdf`, `docs/screenshots/`, `ml/reports/` |
| 8 | Risk/Change Log + Weekly Logs + Gantt | `08_Risk_Change_Log_Weekly_Logs_Gantt.docx/.pdf` |
| 9 | Final Thesis | `09_Final_Thesis.docx/.pdf` |
| 10 | User/Admin Manual | `10_User_Admin_Manual.docx/.pdf` |
| 11 | Pitch Deck (11 slides) | `11_Pitch_Deck.pptx/.pdf` |
| 12 | Poster / One-pager (A3) | `12_Poster_A3.pdf/.png` |
| 13 | Defense script, demo plan, Q&A | `13_Defense_Script_QA.docx/.pdf` |

Sources are in `docs/src/` (markup) and rebuilt with:
```bash
python scripts/make_gantt.py
python scripts/build_docs.py                    # all .docx + .pdf (needs LibreOffice for PDF/TOC)
NODE_PATH=<node_modules with pptxgenjs> node scripts/make_pitch_deck.js
node scripts/make_poster.js                     # needs Playwright
```
Placeholders such as `[Student Name]`, `[Supervisor Name]`, `[University Name]` and highlighted
`[TO COMPLETE]` notes must be filled in by the team before submission.
