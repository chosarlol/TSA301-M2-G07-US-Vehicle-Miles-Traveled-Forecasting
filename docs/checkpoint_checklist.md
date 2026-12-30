# Project checkpoints
Status on 30 December 2026. A ticked item was confirmed in the repository. Items marked _confirm_ depend on something the repository cannot show.

## Registration — due 11 Dec (ungraded)
- [x] Preferred and alternative topics and categories registered; no duplicate warning shown
- [x] Category limit checked: capacity available
- [x] Approval status recorded: Approved

## A3.1 — due 16 Dec (5%)
Notebook 01.
- [x] Decision, target, units, frequency and horizon
- [x] Source, licence, date range, observation count, missing values, duplicates and gaps
- [x] Test dates reserved before target-pattern exploration
- [x] Labelled time plot, interpretation and dataset justification
- [x] README, proposal, roles, contribution log and data documentation

## A3.2 — due 23 Dec (5%)
Notebooks 02 to 04.
- [x] Chronological train, validation and test split with dates (notebook 02)
- [x] Test period not used for modelling or scoring in notebooks 01 to 04
- [x] Seasonal naive baseline suited to the horizon
- [x] Additional learned models justified: SES, then ARIMA and SARIMA (added after the 23 December class)
- [x] Comparable validation predictions, MAE/RMSE and plots: 03 and 04 score the same 12 months
- [x] Notebooks run in order
- [x] Completed notebook 04 committed (`cad28c7`)
- [ ] A3.2 commit or tag recorded — the `checkpoint-2` tag points to the starter files (`e151999`), not the finished A3.2 work

## A3.3 — due 30 Dec (5%)
Notebook 05.
- [x] Origins, horizon and timestamp alignment documented for all models
- [x] Twelve models compared; SARIMA(1,0,0)(0,1,0)₁₂ selected on validation data only
- [x] Disclosed that the first version, without SARIMA, had already used the test year
- [x] MAE, RMSE, comparison table, plots, residual checks, limitations and decision use
- [ ] Contributions checked by every member — _confirm_
- [x] A3.3 tag recorded: `checkpoint-3` (`30286a1`), pushed. It holds the first version, without ARIMA and SARIMA
- [ ] ARIMA/SARIMA update committed
- [ ] Notebook 05 run to the end and saved (the saved copy has no execution numbers)

## A4.1 / A4.2 — due 6 Jan 2027 (20% + 10%)
Notebook 06 and the full workflow.
- [x] README, data record, dependency versions and run order
- [x] Forecast dates, units, decision, uncertainty and limitations explained
- [x] AI assistance and data sources acknowledged
- [ ] Notebook 06 rerun after notebook 05 (the saved copy stops with an error)
- [ ] Updated `results/model_comparison.csv`, `results/forecasts.csv` and figures committed (`30286a1` has the first version)
- [x] `docs/presentation.pptx` and `docs/presentation.pdf` created with the SARIMA results (17 slides)
- [ ] Presentation files committed
- [x] Full workflow, including ARIMA and SARIMA, runs from a clean copy (30 December 2026)
- [ ] Lecturer has access; final commit or tag recorded — _confirm_
- [ ] Every member prepared for the individual defence — _confirm_

For each checkpoint, submit the repository link with a dated commit or tag through the lecturer-announced channel. Criteria are in [assessment_rubrics.md](assessment_rubrics.md).
