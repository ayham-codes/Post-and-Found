# Appendix B: Weekly Progress Logs

> [TO COMPLETE] These logs are a draft reconstructed from the project plan and the repository history. Each week, correct the dates, attendance and details so that they reflect what really happened, and get the supervisor's signature where required.

Table B.1 summarises the work, problems, decisions and next steps of each week.

Table: Table B.1: Weekly progress logs
| Week | Dates (2026) | Work completed | Problems / decisions | Next steps |
|---|---|---|---|---|
| W1 | 6–12 Sep | Team formed; roles agreed; three project ideas compared; "AI marketing agency for SMEs" chosen | Scope too broad initially (ads, images, publishing) | Draft charter and risk sheet |
| W2 | 13–19 Sep | Charter, risk and ethics sheet, first Gantt; supervisor meeting | Decided: no automatic publishing this semester (API approval risk) | Problem research, interviews |
| W3 | 20–26 Sep | Informal talks with SME owners and a freelancer; personas drafted | Owners care most about Arabic content and "what to boost" | Phase 1 report; start literature |
| W4 | 27 Sep–3 Oct | Phase 1 report submitted; objectives and scope fixed | Chose bilingual output as a core requirement | Literature and competitor survey |
| W5 | 4–10 Oct | Literature survey; competitor table; gap analysis | Few public datasets with real post outcomes | Requirements and use cases |
| W6 | 11–17 Oct | FR/NFR list; use cases; dataset (UCI Facebook Metrics) obtained via mirror | UCI site unreachable from dev environment; mirror verified | EDA and baseline |
| W7 | 18–24 Oct | Architecture, sequence, activity, DFD and ER diagrams; EDA | Raw-interaction target gives test ROC-AUC 0.55 | Investigate other targets |
| W8 | 25–31 Oct | Target study → engagement rate (CV ROC-AUC 0.86); four models compared; AI dossier | Selected Gradient Boosting; dropped page-likes feature | Implementation plan; backend skeleton |
| W9 | 1–7 Nov | Methodology document; FastAPI skeleton; database schema; authentication | Chose SQLite + single process for the MVP | Brands, content and AI endpoints |
| W10 | 8–14 Nov | Content Studio (Claude + template fallback); guardrails; predictor API with tips | No API key in dev environment → template mode for tests | Frontend; scheduler and planner |
| W11 | 15–21 Nov | Frontend SPA; Smart Scheduler; Campaign Planner; content library | Hour has negligible importance → tips focus on format | Testing; dashboard |
| W12 | 22–28 Nov | Dashboard, admin panel; 19 automated tests; benchmarks | Arabic template mixed English words → added Arabic topic field | Screenshots; content evaluation |
| W13 | 29 Nov–5 Dec | Content and guardrail evaluation; screenshots; user manual; thesis chapters 1–5 | Guardrail test set is in-sample → stated as limitation | Final thesis, deck, poster |
| W14 | 6–12 Dec | Final thesis; pitch deck; poster; risk/change log update | User study and Claude evaluation still pending | Rehearse defense |
| W15 | 13–19 Dec | Defense rehearsal; backup demo video | — | Defense |

## B.1 Change Log

Table B.2 records the changes made to the original plan and their reasons.

Table: Table B.2: Change log
| ID | Week | Change | Reason | Impact |
|---|---|---|---|---|
| CH-01 | W2 | Automatic publishing to Facebook/Instagram moved out of scope | Meta app review takes weeks and needs a business account | Owners copy approved posts manually |
| CH-02 | W8 | Prediction target changed from interaction count to engagement rate | Count target ROC-AUC 0.55–0.66; rate 0.86 | Predictor is useful; documented in Table 4.7 |
| CH-03 | W8 | "Page total likes" feature removed | Page-specific; does not transfer to SME pages | Slightly more general model |
| CH-04 | W10 | Offline template generator added as fallback | No guaranteed LLM access in demos | System always works (NFR-03) |
| CH-05 | W11 | UI emphasises format tips over posting time | Hour has ~0 importance | More honest advice |
| CH-06 | W12 | Optional Arabic topic field added to Content Studio | Mixed-script Arabic captions | Bilingual completeness 86.7% → 100% |
