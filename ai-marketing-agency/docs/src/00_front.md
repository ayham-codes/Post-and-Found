# Abstract

Small and medium-sized enterprises (SMEs) in Egypt increasingly depend on social media to reach customers, yet most cannot afford a marketing agency or a dedicated marketing employee. Owners therefore write posts in the little time they have, publish at arbitrary times, and have no way to estimate whether a post is likely to perform well. Existing AI writing tools are largely English-first, priced in US dollars, and stop at text generation: they do not plan campaigns, they do not predict engagement, and they do not warn the owner about misleading advertising claims.

This thesis presents **MarketMind**, an AI-powered virtual marketing agency for Egyptian SMEs. MarketMind combines five intelligent modules behind one web application: (1) an **AI Content Studio** that uses a large language model (Anthropic Claude) with JSON-schema-constrained output to write bilingual Arabic/English posts in the brand's voice, with an offline bilingual template fallback; (2) **Content Guardrails** that flag unverifiable claims, sensitive health and finance topics and platform-rule violations in both languages and block approval until high-severity issues are fixed; (3) an **Engagement Predictor**, a gradient-boosting classifier trained on 499 real brand posts from the public UCI Facebook Metrics dataset to estimate the probability that a post achieves an above-median engagement rate, explained through actionable counterfactual tips; (4) a **Smart Scheduler** that ranks publishing slots with the predictor; and (5) a **Campaign Planner** that turns a business objective into a multi-week content calendar with captions, slots and a paid-boost budget split.

On a held-out test set the Engagement Predictor reached a ROC-AUC of 0.860, an F1-score of 0.750 and an accuracy of 0.760, against 0.500 for a majority baseline; repeated five-fold cross-validation gave a ROC-AUC of 0.864 ± 0.033. An experiment comparing five target definitions showed that predicting the engagement *rate* (interactions per person reached) is considerably more learnable than predicting raw interaction counts (ROC-AUC 0.864 vs. 0.659), and that content category and post format matter far more than posting hour. The minimum viable product passed all 19 automated functional, integration and unit tests, served predictions with a median latency of 8 ms and generated a complete 12-post campaign in under 90 ms in offline mode. The thesis also discusses the system's limitations — the single-brand, single-country origin of the training data, the small number of video posts, and the need for a user study with real Egyptian business owners — and proposes concrete future work.

**Keywords:** Artificial intelligence in marketing; large language models; social media marketing; engagement prediction; gradient boosting; Arabic natural language generation; small and medium enterprises; Egypt; responsible AI; campaign planning.

# Acknowledgment

We would like to express our sincere gratitude to our supervisor, [Supervisor Name], for continuous guidance, constructive feedback and support throughout this project. We also thank the Faculty of [Faculty Name] at [University Name] for the knowledge and resources provided during our studies, and the small-business owners who shared their marketing challenges with us. Finally, we thank our families for their patience and encouragement.

> [TO COMPLETE] Replace the bracketed names with the real supervisor, faculty and university names.

# Table of Contents

[[TOC]]

# List of Figures

[[LOF]]

# List of Tables

[[LOT]]

# List of Abbreviations

Table 0.1 lists the abbreviations used in this thesis.

Table: Table 0.1: List of abbreviations
| Abbreviation | Meaning |
|---|---|
| AI | Artificial Intelligence |
| API | Application Programming Interface |
| AUC | Area Under the (ROC) Curve |
| CTA | Call to Action |
| CV | Cross-Validation |
| DFD | Data Flow Diagram |
| EGP | Egyptian Pound |
| ERD | Entity Relationship Diagram |
| FR / NFR | Functional / Non-Functional Requirement |
| GB | Gradient Boosting |
| JSON | JavaScript Object Notation |
| LLM | Large Language Model |
| ML | Machine Learning |
| MSME / SME | Micro, Small and Medium Enterprise / Small and Medium Enterprise |
| MVP | Minimum Viable Product |
| NLG | Natural Language Generation |
| PBKDF2 | Password-Based Key Derivation Function 2 |
| REST | Representational State Transfer |
| ROC | Receiver Operating Characteristic |
| RTL | Right-to-Left (script direction) |
| SPA | Single-Page Application |
| SQL | Structured Query Language |
| SUS | System Usability Scale |
| UI / UX | User Interface / User Experience |
