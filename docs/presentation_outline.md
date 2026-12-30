# Final team presentation — outline
Presentation and individual defence: 6 January 2027, about 25 minutes per group (provisional). Save the slides as `docs/presentation.pdf`.

| # | Section | Key points | Source |
|---|---|---|---|
| 1 | Problem | National road planner; monthly VMT; 12 months ahead | README |
| 2 | Data | 681 months with no gaps; strong yearly pattern; April 2020 down 39% | Notebook 01 |
| 3 | Models | Naive and seasonal naive baselines; SES, drift and Holt variants, and why seasonality must be modelled | Notebooks 03 to 05 |
| 4 | Validation | 229 rolling origins; 194 used for selection; rule fixed first; MAE and RMSE | Notebook 05 |
| 5 | Results | Selected 5-year drift: validation MAE 3,557.7, test MAE 4,566.7, 6th of 9 on test | Notebook 05 |
| 6 | Forecast | 3,386,179 million miles, up 1.49%; intervals; likely on the high side | Notebook 06 |
| 7 | Demonstration and contributions | Run a notebook; each member explains their part | [Team contributions](team_contributions.md) |

## Questions to prepare for
- **Why did the selected model do worse than seasonal naive on the test?** Its drift was estimated largely from the COVID recovery, so it forecast too high.
- **Why not switch to the 10-year drift?** Choosing after seeing the test result would be tuning on the test data.
- **Why did SES look good in notebook 04 but not in 05?** Notebook 04 used one origin. Notebook 05 used 194.
- **How is leakage prevented?** Everything learned from data uses only observations up to the forecast origin.

Every member should be able to explain the whole workflow and defend their own contribution.
