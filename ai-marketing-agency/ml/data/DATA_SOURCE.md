# Dataset: Facebook Metrics (UCI Machine Learning Repository, ID 368)

- **Origin:** S. Moro, P. Rita, and B. Vala, "Predicting social media performance metrics and evaluation of the impact on brand building: A data mining approach," *Journal of Business Research*, vol. 69, no. 9, pp. 3341–3351, 2016.
- **Repository:** https://archive.ics.uci.edu/dataset/368/facebook+metrics (licence: CC BY 4.0)
- **Copy used here:** obtained from a public GitHub mirror of the UCI file
  (`pierpaolo28/Data-Visualization`, `Dash/dataset_Facebook.csv`) because the UCI host was not reachable
  from the build environment. 500 rows + header, `;`-separated, identical column set to the UCI release.
- **Content:** 500 posts published in 2014 on the Facebook page of a worldwide cosmetics brand.
  No personal data — only aggregated per-post metrics.

| Column | Meaning |
|---|---|
| Page total likes | Page fans at the time of posting |
| Type | Photo / Status / Link / Video |
| Category | 1 = Action (offers, contests), 2 = Product (direct advertising), 3 = Inspiration (non-explicit brand content) |
| Post Month / Post Weekday / Post Hour | Publication time (weekday coded 1–7 as in the original file) |
| Paid | 1 if the post was boosted with paid promotion |
| Lifetime … (7 columns) | Reach, impressions, engaged users, consumers, consumptions |
| comment / like / share / Total Interactions | Engagement outcomes |
