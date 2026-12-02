# Appendix H: Installation and Deployment Guide

## H.1 Requirements

- Python 3.10 or newer (tested with 3.13), on Windows, macOS or Linux; no GPU required.
- About 500 MB of free disk space for the Python packages.
- Optional: an Anthropic API key to enable the Claude writer.
- Optional (only to regenerate screenshots and diagrams): Node.js 20 with Playwright and Mermaid CLI.

## H.2 Installation Steps

1. Get the source code: clone the repository and open the `ai-marketing-agency` folder.
2. Create and activate a virtual environment:

```
python -m venv .venv
source .venv/bin/activate          (Windows: .venv\Scripts\activate)
```

3. Install the dependencies:

```
pip install -r requirements.txt
```

4. (Optional) Re-train the engagement model. A trained model is already included in `ml/models/`:

```
python ml/train_engagement.py
```

5. Create the database with the demo accounts and brand:

```
cd backend
python seed.py
```

6. Start the server:

```
uvicorn app.main:app --port 8000
```

7. Open `http://localhost:8000` in a browser and log in with a demo account (Table H.1). The interactive API documentation is at `http://localhost:8000/docs`.

Table: Table H.1: Demo accounts
| Role | E-mail | Password |
|---|---|---|
| Business owner | owner@example.com | Demo@1234 |
| Administrator | admin@example.com | Admin@1234 |

## H.3 Enabling the Claude Writer

Set the API key in the environment before starting the server (never write it in the code or commit it to Git):

```
export ANTHROPIC_API_KEY=<your key>         (PowerShell: $env:ANTHROPIC_API_KEY="<your key>")
export MARKETMIND_LLM_MODEL=claude-opus-5-5 (optional; this is the default)
```

`GET /api/health` reports `"llm_enabled": true` when a key is configured. If the key is missing or the service fails, the system automatically uses the offline template writer.

## H.4 Running Tests and Evaluations

```
python -m pytest -q tests          (19 automated tests)
python scripts/benchmark.py        (latency → ml/reports/performance.json)
python ml/eval_content.py          (content and guardrail evaluation)
```

To regenerate the screenshots, start the server and run `node scripts/screenshots.js docs/screenshots`. To rebuild all documents, run `python scripts/build_docs.py`.

## H.5 Production Deployment Notes

For a public deployment: run the application behind an HTTPS reverse proxy (for example, Nginx with a Let's Encrypt certificate); run Uvicorn under a process manager (systemd or a container) with several workers; replace SQLite with PostgreSQL for concurrent users; store the API key in the host's secret manager; schedule daily database backups; and restrict the administrator account to trusted staff with a strong password.

## H.6 Resetting the Demo

Stop the server, delete `backend/marketmind.db`, run `python seed.py` again and restart the server.
