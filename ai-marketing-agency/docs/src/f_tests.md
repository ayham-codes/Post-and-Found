# Appendix F: Test Cases and User-Study Protocol

## F.1 Detailed Functional Test Cases

All functional test cases run against a fresh temporary database with the LLM disabled. The common precondition is that the API is running and, for TC-03 to TC-15, an owner account is logged in and owns a brand. Table F.1 gives the steps for each test case summarised in Table 5.5.

Table: Table F.1: Functional test case steps
| ID | Requirement | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-01 | FR-01 | No account with the e-mail | 1. POST /auth/register with a new e-mail. 2. Repeat with the same e-mail | 201, then 409 "Email already registered" |
| TC-02 | FR-02 | Registered account | 1. Login with wrong password. 2. Login correctly. 3. GET /auth/me. 4. Logout. 5. GET /auth/me | 401; token; 200; ok; 401 |
| TC-03 | FR-03 | Logged-in owner | 1. Create brand with 5-character description. 2. Create valid brand. 3. Change tone to "Elegant". 4. Delete | 422; 201; tone updated; 204 |
| TC-04 | FR-04 | Owner with brand | Generate Instagram Photo post for "our new mango cheesecake" | 201; EN caption; AR caption with Arabic letters; hashtags start with "#"; 3 slots |
| TC-05 | FR-05 | Generated post | PATCH caption_en = "Guaranteed weight loss with our 100% sugar-free cake!" | Flags include RISKY_CLAIM and SENSITIVE_HEALTH |
| TC-06 | FR-06 | Generated post | 1. PATCH caption_ar = "نتائج مضمونة". 2. PATCH status = approved | 409 Conflict; status unchanged |
| TC-07 | FR-07 | Logged-in user | 1. POST /predict for Photo/promotion/March/Thursday/03:00. 2. POST with post_type "Reel" | Probability in [0, 1] and label; 422 |
| TC-08 | FR-08 | As TC-07 | Inspect tips | Every tip has uplift > 0; at most 3 tips |
| TC-09 | FR-09 | Logged-in user | POST /schedule/best-slots for Video/awareness/June | 3 slots on 3 different weekdays, descending probability |
| TC-10 | FR-10 | Owner with brand | Create a 2-week, 3-posts-per-week promotion campaign with 1,000 EGP | 6 posts on 6 different days; boosts sum to 1,000 EGP; posts in library |
| TC-11 | FR-11 | Generated post | PATCH scheduled_at = 2027-01-15T20:00:00 | Status "scheduled"; predicted_high_prob recomputed |
| TC-12 | FR-12 | Generated post | 1. Log reach 1,000, likes 40, comments 5, shares 5. 2. GET dashboard | Total reach ≥ 1,000; average engagement rate > 0; post appears in predicted vs. actual |
| TC-13 | FR-13 | Admin and owner accounts | 1. Owner GET /admin/stats. 2. Admin GET /admin/stats. 3. Admin disables a user. 4. Disabled user calls /auth/me | 403; stats; ok; 401 |
| TC-14 | FR-14 | After TC-13 | Admin GET /admin/audit and /admin/model | Audit contains "user_disable"; model card ROC-AUC > 0.5 |
| TC-15 | FR-15 | Two owners; owner A has a brand | 1. Owner B GET A's brand. 2. Owner B GET A's contents. 3. GET /brands without token | 404; 404; 401 |

## F.2 Content Generation Test Set

The content evaluation (`ml/eval_content.py`) uses 10 fictional Egyptian businesses — a bakery, a cotton-fashion brand, a dental clinic, a gym, a koshary restaurant, a furniture shop, a children's coding school, an organic-food brand, a car-maintenance centre and a handmade-accessories shop — each with all three objectives (30 briefs). Each output is checked automatically for bilingual completeness, hashtag validity, length, brand mention, guardrail flags, CTA and visual idea (Table 4.9). The guardrail test set contains 30 captions: 13 acceptable and 17 problematic (English and Arabic risky claims, health and finance topics, missing Arabic caption, too long for X).

The human rating sheet (`ml/reports/human_rating_sheet.csv`) has one row per generated post with columns for Arabic fluency (1–5), English fluency (1–5), tone fit (1–5), relevance to the brief (1–5), publish-ready (yes/no) and comments. Each post should be rated by at least two team members independently; disagreements of more than one point are discussed and resolved.

## F.3 Usability Test Protocol (SUS)

**Participants.** 5–8 people: Egyptian SME owners or staff who manage social media, and at least two freelance social-media managers. Participation is voluntary, anonymous and can be stopped at any time; verbal consent is recorded on the session sheet.

**Setup.** Laptop with the demo system (offline mode or Claude mode — record which), seeded with an empty owner account. Sessions last about 30 minutes, in Arabic or English as the participant prefers.

**Tasks.**

1. Create a brand profile for your own (or a given) business.
2. Generate a bilingual post for a new product and approve it.
3. Use the Engagement Predictor to check a Link post and follow one tip.
4. Create a two-week campaign for an offer with a 500 EGP boost budget.
5. A post has been blocked by a warning; fix it and approve it.

For each task record: completed (yes / with help / no), time in seconds and number of errors.

**Questionnaire.** After the tasks, the participant answers the ten SUS statements on a 1 (strongly disagree) to 5 (strongly agree) scale [44]:

1. I think that I would like to use this system frequently.
2. I found the system unnecessarily complex.
3. I thought the system was easy to use.
4. I think that I would need the support of a technical person to be able to use this system.
5. I found the various functions in this system were well integrated.
6. I thought there was too much inconsistency in this system.
7. I would imagine that most people would learn to use this system very quickly.
8. I found the system very cumbersome to use.
9. I felt very confident using the system.
10. I needed to learn a lot of things before I could get going with this system.

**Scoring.** For odd items subtract 1 from the answer; for even items subtract the answer from 5; sum the ten values and multiply by 2.5 to obtain a score from 0 to 100. A score above 68 is considered above average.

**Open questions.** (a) How natural was the Arabic text? (b) Would you trust the engagement estimate when deciding which post to boost? Why? (c) Would you pay for this service, and how much per month?

> [TO COMPLETE] Record the results in a table (participant, task completion, times, SUS score, key comments) and summarise them in Section 5.11.4.
