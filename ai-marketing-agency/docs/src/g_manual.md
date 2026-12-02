# Appendix G: User and Administrator Manual

## G.1 About MarketMind

MarketMind is your virtual marketing agency. It writes Arabic and English social media posts in your brand's voice, estimates how likely a post is to engage your audience, suggests when to publish, plans whole campaigns and warns you about risky wording. **MarketMind never publishes anything by itself**: you review, approve and publish every post. Its estimates are guidance learned from historical data, not guarantees.

## G.2 Getting Started

1. Open MarketMind in your browser (for the local demo: `http://localhost:8000`).
2. **New user:** choose *Create account*, enter your full name, e-mail and a password of at least 8 characters, then press *Create account*. **Existing user:** enter your e-mail and password and press *Log in* (Figure 5.1).
3. The first time you log in you are asked to create a brand profile (Section G.3).
4. The left menu takes you to every screen. The *Active brand* selector at the top of the menu chooses which brand you are working on.
5. Press *Log out* at the bottom of the menu when you finish. Sessions end automatically after 12 hours.

## G.3 Brand Profiles

Open **Brand Profiles** (Figure 5.8) and fill in: business name, industry, description (at least 10 characters — what you sell and what makes you special), target audience, tone of voice (for example, "warm, playful"), languages (Arabic and English, or one of them), city and monthly marketing budget in EGP. Press *Save brand*. The better the description, audience and tone, the better the generated posts. You can create several brands — useful for freelancers who manage multiple clients.

## G.4 Creating a Post (AI Content Studio)

1. Open **Content Studio** (Figure 5.3).
2. Choose the platform (Facebook, Instagram, X, LinkedIn or TikTok), the format (Photo, Video, Link or Status) and the objective: *promotion* (offers, sales), *product* (showcase a product) or *awareness* (brand story, values).
3. Write the topic or offer details in English, for example "our new mango cheesecake, fresh every morning". For the best Arabic text, also fill *Topic in Arabic (optional)*. Add extra instructions if needed (for example "mention free delivery in Nasr City" — only if it is true).
4. Press *Generate post*. After a few seconds you see the English and Arabic captions, hashtags, a call to action, a visual idea for your photo or video, a short rationale, any warnings, and the three best times to publish.
5. The label shows who wrote the draft: **AI (Claude)** or **Template (offline)**. The draft is saved in the Content Library as *draft*; press *Edit in library* to change it.

## G.5 Checking a Post Idea (Engagement Predictor)

1. Open **Engagement Predictor** (Figure 5.4).
2. Choose the format, objective, month, day, hour and whether you plan to pay to boost the post, then press *Predict*.
3. You see the chance (0–100%) that the post achieves a higher-than-typical engagement rate, labelled **High** (green, 65% or more), **Medium** (orange, 45–64%) or **Low** (red, below 45%), a sentence explaining it, and up to three *How to improve* tips, each with the new chance if you make that single change.
4. Format and type of message usually matter much more than the hour. Use the estimate to compare options, not as a promise.

## G.6 Planning a Campaign (Campaign Planner)

1. Open **Campaign Planner** (Figures 5.5 and 5.6).
2. Enter a campaign name, the objective, the start date, the number of weeks (1–8), posts per week (1–7), the total boost budget in EGP, and the focus product or service.
3. Press *Generate campaign*. MarketMind builds the content mix for your objective, chooses a format and the best day and time for each post (never two posts on the same day), writes every caption, selects at most one post per week to boost and divides the budget between those posts.
4. The calendar shows each post's date, format, pillar, captions, predicted chance and boost amount. All posts are added to the Content Library as drafts for your review.

## G.7 Reviewing and Approving Posts (Content Library)

Open **Content Library** (Figure 5.7). Each row shows the post's format, objective, platform, captions, warnings, status, schedule and predicted chance.

- **Edit** — change the English or Arabic caption, the hashtags (separated by spaces), the schedule date and time, or the paid-boost option, then press *Save*. Warnings are checked again and the prediction is updated for the new time.
- **Warnings** — red warnings are serious (for example "guaranteed", "best in Egypt", "100% cure"); orange warnings mean sensitive health or finance topics; grey warnings are minor (length, hashtags, missing language). **A post with a red warning cannot be approved** until you rephrase it.
- **Approve** — marks the post as ready. Then publish it yourself on the platform at the scheduled time.
- **Log results** — after publishing, enter the reach, likes, comments and shares from the platform's insights. The post becomes *published* and appears on the dashboard.
- **Delete** — removes the post permanently.

## G.8 Dashboard

The **Dashboard** (Figure 5.2) shows total posts, the reach of posts with logged results, your average engagement rate, the number of posts needing review, posts by status, the upcoming schedule with predicted chances, and a *Predicted vs. actual* table. Use this table to learn how well the estimates match your own audience.

## G.9 Administrator Guide

Log in with an administrator account to see the **Admin Panel** (Figure 5.9):

- **Statistics** — numbers of users, brands, posts, campaigns, posts with warnings, and posts written by the AI or by templates.
- **Users** — enable or disable accounts. Disabling a user logs them out immediately. You cannot disable your own account.
- **AI model card** — the deployed engagement model, its target, training size, test ROC-AUC and F1, and the dataset. Check this after retraining.
- **Recent audit log** — registrations, logins and failed logins, generation, edits and approvals, campaign creation and account changes, with time and user.

Routine administration tasks: back up `backend/marketmind.db` regularly; retrain the model with `python ml/train_engagement.py` and restart the server; set or rotate the `ANTHROPIC_API_KEY` environment variable to enable the AI writer.

## G.10 Troubleshooting

Table G.1 lists common problems and their solutions.

Table: Table G.1: Troubleshooting
| Problem | Cause | Solution |
|---|---|---|
| "Invalid email or password" | Wrong credentials or disabled account | Check the e-mail and password; ask the administrator |
| Returned to the login screen | Session expired (12 h) | Log in again |
| Drafts are labelled "Template (offline)" | No AI key configured or AI service unreachable | Ask the administrator to set the API key; templates still work |
| "Resolve high-severity guardrail flags before approving" | The text contains a risky claim | Edit the caption to remove or rephrase the flagged words |
| Field shows a validation error | Value too short, too long or out of range | Follow the hint (e.g., description ≥ 10 characters, weeks 1–8) |
