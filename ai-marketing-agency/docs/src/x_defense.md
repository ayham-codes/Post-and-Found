# Defense Script, Demo Plan and Q&A Preparation

## 1. Timing Plan (20 minutes)

Table: Table 1: Defense timing plan
| Time | Part | Speaker | Slides |
|---|---|---|---|
| 0:00–1:30 | Problem: Egyptian SMEs and the cost of agencies; persona Mona | M1 | 1–3 |
| 1:30–3:00 | Solution overview and the five AI modules | M3 | 4–5 |
| 3:00–5:30 | AI: dataset, target study, model results, what matters most | M1 | 6–7 |
| 5:30–6:30 | Architecture and responsible AI | M2 | 8 |
| 6:30–13:30 | Live demo (Section 2) | M2 drives, M3 narrates | — |
| 13:30–15:00 | Testing, performance and evaluation | M4 | 9 |
| 15:00–16:30 | Limitations and future work; conclusion | M4, M1 | 10–11 |
| 16:30–20:00 | Questions | All | backup slides |

## 2. Live Demo Script

**Before the defense:** start the server in offline mode with fresh seeded data (`python seed.py`), open the browser at full screen, log out, close other applications, and keep the backup video open in a second window. If an API key is available, decide in advance whether to demo with Claude, and test it the same morning.

1. **Log in** as the owner (owner@example.com). Show the dashboard briefly: "This is Mona's bakery."
2. **Brand profile**: show how the brand's audience and tone are stored once.
3. **Content Studio**: product post on Instagram, topic "our new mango cheesecake, fresh every morning", Arabic topic filled. Point out: two languages, hashtags, CTA, visual idea, generator label, three best slots.
4. **Engagement Predictor**: Link post, product, Wednesday 09:00 → about 31% Low. Point to the tip "publish as a Photo post → about 97%". Say: "Format matters much more than the hour — that is what our experiments showed."
5. **Campaign Planner**: two-week promotion, three posts per week, 1,000 EGP, "kunafa and oriental desserts". Show the content mix, distinct days, boosted posts and budget.
6. **Guardrails**: in the Content Library, edit a caption to "Guaranteed the best in Egypt! Our sugar-free cake helps weight loss." → red and orange warnings; press Approve → blocked. Fix the text → approve succeeds.
7. **Log results** for one post and return to the dashboard: predicted vs. actual.
8. **Admin**: log in as admin, show statistics, model card (ROC-AUC 0.860) and the audit log entries for the generation and the edit.

**If something fails:** switch to the backup video at the same step and continue talking; never debug live.

## 3. Likely Questions and Prepared Answers

Table: Table 2: Prepared answers to likely questions
| Question | Answer |
|---|---|
| Why do you need AI at all? | Writing natural Arabic and English for any brand and topic needs language generation; estimating engagement needs a model learned from real outcomes. Rules are used where rules are better — the guardrails. |
| Your dataset is one cosmetics brand from 2014. Why should a bakery trust it? | It shouldn't trust absolute numbers. We predict a size-independent rate, removed the page-size feature, present results as relative guidance with a disclaimer, and the dashboard compares predicted with actual results so each owner can judge it. Retraining on local data is our main future work. |
| Why Gradient Boosting and not deep learning? | 499 rows and six features: tree ensembles are the right tool. It had the best cross-validated ROC-AUC (0.864); a neural network would overfit and be harder to explain. |
| How do you know the model is not overfitted? | Model selection used repeated 5-fold cross-validation on the training split only; the untouched test set gave 0.860, almost the same as CV (0.864). |
| Why did you change the target? | The raw interaction count reached only 0.66 CV ROC-AUC (0.55 on test in our first attempt); counts depend on reach, which depends on budget and page size. Rate by reach reached 0.86. All five targets are reported in Table 4.7. |
| Why is posting time not important? | In this data hour had ≈ 0 permutation importance and removing it did not reduce ROC-AUC. We kept the scheduler because it is free, but we tell users honestly that format matters more. |
| How do you stop the LLM from inventing prices or claims? | The prompt forbids it, the guardrails check every draft and edit in both languages, high-severity flags block approval, and nothing is published without the owner. |
| What if the Claude API is down or there is no internet? | Every failure falls back to the offline bilingual template generator; all tests and the demo run in that mode. |
| Have you evaluated the quality of Claude's Arabic? | Not yet — no API key was available in our development environment. The evaluation script and the human rating sheet are ready; we report only what we measured. |
| Your guardrails scored 100%. Isn't that suspicious? | Yes, and we say so: we wrote both the rules and the test set. An independent test set is future work. |
| How is user data protected? | PBKDF2-SHA256 with 200,000 iterations, 12-hour tokens, ownership checks on every resource (TC-15), no customer personal data, audit log. |
| Can it scale? | The MVP uses SQLite and one process. The design is stateless apart from the database, so it can move to PostgreSQL and several workers behind a reverse proxy. |
| What is novel compared to Jasper or Hootsuite? | Arabic-first bilingual output, engagement prediction with actionable counterfactual tips, campaign planning and bilingual guardrails in one workflow, designed for Egyptian SMEs and working offline. |
| What would you do next semester? | Measure Claude quality and run the SUS study; collect local results to retrain; Meta API publishing; content-aware prediction. |
| How much would it cost a business? | Infrastructure is cheap; the main variable cost is LLM usage per generated post. A sustainable price would be validated in the pilot. |
