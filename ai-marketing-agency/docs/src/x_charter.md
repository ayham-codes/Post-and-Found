# Project Charter

## 1. Project Identification

Table: Table 1: Project identification
| Item | Details |
|---|---|
| Project title | MarketMind: An AI-Powered Virtual Marketing Agency for Egyptian Small and Medium Enterprises |
| Course | Graduation Project 1 (GRAD 1) |
| Supervisor | [Supervisor Name] |
| Team | M1–M4 (Table A.1) |
| Duration | 15 weeks, 6 September – 19 December 2026 |
| Repository | `ai-marketing-agency/` in the team's GitHub repository |

> [TO COMPLETE] Fill in the supervisor, faculty, university and the team members' names and IDs.

## 2. Background and Problem Statement

Egyptian SMEs depend on social media to reach customers but rarely can afford a marketing agency. Owners write posts themselves, often in only one language, publish at arbitrary times, boost posts without evidence, and sometimes use exaggerated claims that mislead customers. Existing AI tools are English-first, priced for international markets and limited to text generation. MarketMind will give SMEs the core services of an agency — bilingual content, engagement prediction, scheduling, campaign planning, responsible-advertising checks and results tracking — in one affordable web application.

## 3. Objectives

1. Generate brand-consistent Arabic and English posts from a short brief using a large language model.
2. Estimate the probability of high engagement for a planned post and explain how to improve it.
3. Turn a business objective into a multi-week content calendar with slots and a boost-budget split.
4. Detect risky advertising claims in both languages and require human approval.
5. Deliver a low-cost web app that works offline and compares predicted with actual results.

## 4. Scope

**In scope:** web application with authentication and roles; brand profiles; LLM-based bilingual generation with offline fallback; bilingual guardrails; ML engagement predictor with counterfactual tips; best-slot scheduler; campaign planner; content library and approval workflow; manual result logging and dashboard; admin panel with audit log and model card.

**Out of scope:** automatic publishing and insights import through platform APIs; image/video generation; ad bidding and targeting; payments; fine-tuning an LLM; native mobile apps.

## 5. Stakeholders

Table: Table 2: Stakeholders
| Stakeholder | Interest | Involvement |
|---|---|---|
| SME owners (e.g., persona Mona Hassan) | Faster, better, safer marketing at low cost | Interviews, usability test |
| Freelance social-media managers (e.g., persona Karim Adel) | Producing content for several clients faster | Interviews, usability test |
| Consumers | Honest advertising | Protected by guardrails |
| Supervisor and examiners | Academic quality, working MVP | Weekly reviews, defense |
| Project team | Learning, grade, portfolio | Development |

## 6. Deliverables and Milestones

The 13 required deliverables, their planned weeks and acceptance criteria are listed in Table A.2, and the schedule is shown in the Gantt chart (Figure A.1).

## 7. Team Roles

See Table A.1. Decisions are taken in a weekly team meeting; technical disputes are settled by the lead of the affected area, and scope changes require the supervisor's agreement and an entry in the change log.

## 8. Success Criteria

See Section A.3. In short: a complete brief-to-approved-post and brief-to-campaign flow; ROC-AUC at least 0.20 above a majority baseline; risky posts cannot be approved; the system runs without the LLM; all Must requirements pass their tests.

## 9. Assumptions and Constraints

- A public dataset of real brand posts with outcomes is available (UCI Facebook Metrics).
- LLM access through an API may be limited; the system must work without it.
- The team has no budget for paid infrastructure; everything must run on a laptop.
- Publishing remains manual this semester.

## 10. Budget

Table: Table 3: Estimated budget
| Item | Estimated cost |
|---|---|
| Development tools (Python, FastAPI, scikit-learn, VS Code, GitHub) | Free / open source |
| LLM API usage for development and evaluation (~1,000 short generations) | Low (a few US dollars at current API prices; verify before use) |
| Hosting for the MVP demo | Free (local laptop) |
| Printing the poster | ~300 EGP |

## 11. Approval

Table: Table 4: Approval
| Name | Role | Signature | Date |
|---|---|---|---|
| [Supervisor Name] | Supervisor | | |
| M1 — [Student Name] | Team leader | | |
| M2 — [Student Name] | Team member | | |
| M3 — [Student Name] | Team member | | |
| M4 — [Student Name] | Team member | | |
