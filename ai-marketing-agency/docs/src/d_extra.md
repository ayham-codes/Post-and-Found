# Appendix D: Additional Diagrams and Model Card

## D.1 Deployment Diagram

Figure D.1 shows how the MVP is deployed: a browser communicates with a single application host that runs the API, the frontend and the AI modules in one process, with the database and the model file on local disk; the Claude API is the only, optional, external dependency.

![Figure D.1: Deployment diagram of the MVP](diagrams/figD_1_deployment.png){w=6.4}

## D.2 Post Life-Cycle State Diagram

Figure D.2 shows the states of a post in the Content Library and the events that move it between them. Approval is only possible when the post has no high-severity guardrail flag.

![Figure D.2: Post life-cycle state diagram](diagrams/figD_2_states.png){w=3.6}

## D.3 Model Card of the Engagement Predictor

Table D.1 is the model card of the deployed model, following Mitchell et al. [39]. The same information is available to administrators in the Admin Panel.

Table: Table D.1: Model card — Engagement Predictor
| Field | Value |
|---|---|
| Model | Gradient Boosting classifier (scikit-learn), 200 trees, depth 2, learning rate 0.05, subsample 0.8 |
| Version / file | `ml/models/engagement_model.joblib`, produced by `ml/train_engagement.py` (seed 42) |
| Intended use | Relative guidance for SME owners on the format, category and timing of social media posts |
| Not intended for | Guaranteeing results, budget decisions without human judgement, any decision about people |
| Inputs | Post type, content category (from objective), month, weekday (1 = Sunday), hour, paid flag |
| Output | Probability that engagement rate (interactions / reach) is at or above 0.0212 (training median) |
| Training data | UCI Facebook Metrics, 499 posts of one cosmetics brand, 2014, CC BY 4.0 |
| Evaluation | Held-out 100 posts: accuracy 0.760, precision 0.783, recall 0.720, F1 0.750, ROC-AUC 0.860; CV ROC-AUC 0.864 ± 0.033 |
| Main drivers | Content category and post type; hour and weekday negligible |
| Known limitations | Single brand/country/year; only 7 video posts; no text or image understanding; not calibrated for SME pages |
| Ethical considerations | May discourage offers and videos if followed blindly; shown with disclaimer and predicted-vs-actual comparison |
