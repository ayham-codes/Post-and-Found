# Appendix C: Risk and Ethics Sheet

## C.1 Project Risk Register

Likelihood (L) and impact (I) are rated 1 (low) to 3 (high); the score is L × I. Status reflects the end of week 14.

Table C.1 lists the project risks.

Table: Table C.1: Project risk register
| ID | Risk | L | I | Score | Mitigation | Owner | Status |
|---|---|---|---|---|---|---|---|
| R-01 | LLM API unavailable, rate-limited or too costly during development or the demo | 3 | 3 | 9 | Offline template fallback; LLM disabled in tests; backup demo video | M1 | Mitigated |
| R-02 | No suitable dataset to train an engagement model | 2 | 3 | 6 | Use public UCI Facebook Metrics data; document limitations; dashboard collects local data | M1 | Mitigated |
| R-03 | Model accuracy too low to be useful | 2 | 3 | 6 | Baseline comparison, target study, repeated CV | M1 | Closed (ROC-AUC 0.86) |
| R-04 | Poor Arabic quality | 2 | 3 | 6 | Arabic-specific prompt rules; Arabic topic field; human rating sheet | M3 | Open (LLM ratings pending) |
| R-05 | Scope creep (images, ads, auto-publishing) | 3 | 2 | 6 | Explicit out-of-scope list; change log | M1 | Mitigated |
| R-06 | Security weakness (passwords, access to other users' data) | 2 | 3 | 6 | PBKDF2 hashing, token expiry, ownership checks, TC-02, TC-15 | M2 | Mitigated |
| R-07 | Team member unavailable (exams, illness) | 2 | 2 | 4 | Shared repository, documented code, pair ownership of modules | M4 | Open |
| R-08 | Integration problems between frontend and backend late in the semester | 2 | 2 | 4 | API-first design; automated API tests from week 10 | M2 | Closed |
| R-09 | Not enough participants for the user study | 2 | 2 | 4 | Recruit via family businesses and freelancer groups early; remote sessions | M3 | Open |
| R-10 | Demo failure on defense day (network, laptop) | 2 | 3 | 6 | Runs fully offline; seeded demo data; second laptop; recorded video | All | Mitigated |

## C.2 Ethics and Responsible-AI Assessment

Table C.2 lists the ethical concerns raised by the system, who could be harmed, and the safeguards implemented.

Table: Table C.2: Ethical risks and safeguards
| Concern | Who could be harmed | Safeguard in MarketMind |
|---|---|---|
| Misleading advertising (invented prices, guarantees, health claims) | Consumers; the brand's reputation | Prompt forbids invented facts; bilingual guardrails; approval blocked for high-severity flags; human approval always required |
| Over-trust in predictions | Business owner (wasted boost budget) | Probability shown with label, explanation and disclaimer; predicted-vs-actual dashboard; limitations stated in the UI and manual |
| Bias from training data (one brand, one country, 2014) | Owners whose audience differs; video-first businesses | Rate target, page-size feature removed, limitations documented, model card in the admin panel; future retraining on local data |
| Homogenised content (everyone follows the same advice) | Owners; audiences | Tips are suggestions; owner can edit everything; content mix keeps variety |
| Stereotypes or offensive text from the LLM | Audiences; brand | Tone constrained by brand profile; owner review; guardrails; audit log |
| Privacy | Owners and their customers | No customer personal data stored; no social-media credentials stored; passwords hashed; complies in spirit with Egypt's Personal Data Protection Law No. 151 of 2020 |
| Transparency about AI | Audiences | Each draft is labelled with its generator; owners are advised in the manual to follow platform rules on disclosing AI-generated content |
| Misuse (deceptive campaigns, spam) | Consumers | Guardrails, audit log, administrator can disable accounts |
| Data licensing | Dataset authors | Dataset used under CC BY 4.0 with citation |
