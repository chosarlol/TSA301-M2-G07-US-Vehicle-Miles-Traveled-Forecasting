# Final team presentation — outline
Presentation and individual defence: 6 January 2027, about 25 minutes per group (provisional). Save the slides as `docs/presentation.pdf`.

| # | Section | Key points | Source |
|---|---|---|---|
| 1 | Problem | National road planner; monthly VMT; 12 months ahead | README |
| 2 | Data | 681 months with no gaps; strong yearly pattern; April 2020 down 39% | Notebook 01 |
| 3 | Models | Naive and seasonal naive baselines; SES, drift, Holt, ARIMA and SARIMA (12 candidates), and why seasonality must be modelled | Notebooks 03 to 05 |
| 4 | Validation | 229 rolling origins; 194 used for selection; rule fixed first; MAE and RMSE | Notebook 05 |
| 5 | Results | Selected SARIMA(1,0,0)(0,1,0)₁₂: validation MAE 3,541.2, test MAE 1,880.2, 2nd of 12 on test; test year seen before | Notebook 05 |
| 6 | Forecast | 3,338,931 million miles, up 0.08%; intervals; may be slightly low | Notebook 06 |
| 7 | Demonstration and contributions | Run a notebook; each member explains their part | [Team contributions](team_contributions.md) |

## Questions to prepare for
- **Why does SARIMA do much better than ARIMA?** Our ARIMA(1,1,0) has no seasonal part, so its forecast is almost flat.
- **Was the test year fully unseen?** No. The first version, without SARIMA, had already used it. The rule stayed the same and the choice used validation only, but the test is weaker evidence.
- **Is the win large?** No. The top three models are within 0.5% on validation MAE.
- **Why not switch to the 10-year drift, which was best on the test?** Choosing after seeing the test result would be tuning on the test data.
- **Why did SES look good in notebook 04 but not in 05?** Notebook 04 used one origin. Notebook 05 used 194.
- **How is leakage prevented?** Everything learned from data uses only observations up to the forecast origin.

Every member should be able to explain the whole workflow and defend their own contribution.
