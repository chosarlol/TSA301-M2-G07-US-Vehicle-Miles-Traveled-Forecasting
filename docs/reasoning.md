# Explain your reasoning

The reasoning behind each notebook, grouped by notebook and section. "This notebook" means the notebook named in the heading, and the tables and plots mentioned are in that notebook.

## Notebook 02: [Data preparation](../notebooks/02_data_preparation.ipynb)

### The split, as one function

**Explain your reasoning:** How can another group reproduce your dataset and split?

Download the CSV from `https://fred.stlouisfed.org/series/TRFVOLUSM227NFWA` into `data/raw/`, then run the two functions above. Nothing else is needed: there are no manual edits, no typed-in boundary dates and no random numbers anywhere in the pipeline, so the result is identical on any machine.

The only thing that would change the split is downloading the file **later**, because FRED adds a new month roughly monthly and the boundaries are counted backwards from the end. Our committed copy ends at 2026-09, and `split_record.csv` below pins the dates we actually used, so a grader can confirm which months we meant.

### Why there is no transformation step

**Explain your reasoning:** Which rules are learned from training? Could any rule use future information?

The only learned rule is the set of 12 multiplicative seasonal indices used by the deseasonalized SES model. It is estimated by the ratio-to-moving-average method from data **up to the forecast origin only**, and re-estimated from scratch at every origin in the rolling validation in notebook 05.

Nothing in this notebook is learned from data, so nothing here can leak. The steps are parsing, sorting, setting a calendar frequency and slicing by position — all of them fixed operations that do not look at values.

The one place future information could have entered is the split itself, if we had chosen the boundaries after seeing which period was easy to forecast. We did not: the boundaries are the last 12 and the previous 12 months, fixed by rule at A3.1 before any model was fitted.

### Save the prepared series and the split record

**Explain your reasoning:** How will notebooks 03–06 reproduce this preparation consistently?

Each later notebook repeats the same few lines (parse → sort → `asfreq('MS')` → slice the last 12 and previous 12 months) and then asserts the result: that there are no gaps, that the split is strictly chronological, and in notebook 04 onwards that the evaluation months match what the earlier notebook saved in `results/validation_predictions.csv`. If any notebook ever disagreed, it would stop with an error rather than quietly produce a non-comparable number.

## Notebook 03: [Baseline forecasting](../notebooks/03_baseline_forecasting.ipynb)

### Declare forecast protocol

**Explain your reasoning:** Would the intended user issue a new forecast each period or a multi-step forecast at one origin?

A transport planner budgets road capacity, maintenance and staffing for a year at a time. They need all 12 monthly numbers **now**, before any of those months has happened — not one month at a time. So we match the decision with a fixed 12-step forecast from a single origin.

This is the harder and stricter setting. In a rolling one-step evaluation the model would see each actual month before predicting the next one. Here it does not: the prediction for month 12 uses the same information as the prediction for month 1. That is what the planner actually faces, so it is the honest protocol to report.

The test period was set aside before we explored any pattern. Its values appear only in the file checks above and are not used in any forecast or metric here.

### Implement a baseline

**Explain your reasoning:** Why is the baseline a fair benchmark? What happens if seasonal history is insufficient?

Seasonal naive is a fair benchmark because it is the cheapest sensible answer to the planner's question: "assume next year looks like last year". Any model we propose must beat it, otherwise the extra complexity buys nothing. It is also fair in the technical sense: it uses the same origin, the same 12 target months and the same information as every other model we compare.

It is a *strong* baseline here, not a weak one, because this series repeats its yearly shape closely. That makes it a demanding test for our later model.

If seasonal history were insufficient — less than one full year before the origin — seasonal naive could not be computed at all, and with only two or three cycles it would simply copy whatever happened in one particular year, including one-off events. We have about 56 cycles, so this is not a problem for us. The real weakness is different: seasonal naive copies a single year, so it carries that year's noise, and it assumes no growth between the two years.

### Evaluate preliminary accuracy

**Explain your reasoning:** What do the errors mean for the decision-maker?

Seasonal naive is wrong by about **4,092 million miles per month on average (MAE)**, which is about **1.5%** of monthly travel. Plain naive is wrong by about **15,618 million miles (5.7%)**, almost four times worse. The gap between the two is the value of knowing the yearly pattern: almost all of the predictable movement in this series is seasonal, so any model that ignores seasonality will be poor.

For the planner, a 1.5% average error is usable. Monthly travel is around 280,000 million miles, so being out by roughly 4,000 would rarely change a decision about annual road capacity or maintenance budgets.

The error-by-horizon plot shows the more important point. Seasonal naive is **biased low**: it under-forecasts in almost every month, because it assumes this year equals last year while traffic has in fact kept growing. A planner using it would consistently under-provide slightly. That bias, rather than the average error size, is what our additional model should try to fix.

## Notebook 04: [Model implementation](../notebooks/04_model_implementation.ipynb)

### Select and justify a model

**Explain your reasoning:** Why does this method suit the data? What assumptions may fail?

Honestly, **SES on its own does not suit this data**, and the training evidence above says so before we fit anything. February is about 14% below an average month and August about 9% above — a swing of roughly 27% between the quietest and busiest month. SES only estimates a level and forecasts a flat line, so it cannot reproduce any of that. We still fit it on the raw series because it is the method we were taught and because showing *why* it fails is part of the evidence.

Deseasonalizing first is what makes SES usable. After dividing out the seasonal indices, what remains is a slow-moving level, which is the kind of series SES is designed for. We then multiply the seasonal index back in for each target month.

Assumptions that may fail:

- **The seasonal pattern is stable and multiplicative.** We assume each August is a roughly constant *percentage* above trend. Over 55 years the pattern has drifted a little (the summer peak has flattened), so indices estimated from the whole training period are not exactly right for 2025.
- **SES has no trend.** The level is assumed flat over the whole 12 months. This series is growing, so we should expect SES to under-forecast at the longer horizon steps.
- **One origin.** We fit once at 2024-09. A different origin could rank the models differently.

### Implement and forecast

**Explain your reasoning:** Explain the main implementation steps, fitted parameters and information used at each origin.

**Steps.** Estimate seasonal indices from training data (ratio to a centred 12-month moving average, median per calendar month) → divide the training series by them → fit SES to the result → forecast a flat level 12 months ahead → multiply each forecast by the seasonal index of its target month.

**Fitted parameters (SES).** Alpha is about 0.79 on the raw series and about 0.97 on the deseasonalized series. Alpha controls how much weight the most recent observation gets. An alpha near 1 means the model is putting nearly all its weight on the latest deseasonalized month and almost ignoring older history — in effect it is saying "the current level is whatever last month implied, once the season is taken out". That is close to a naive forecast of the level, and it tells us the deseasonalized series has very little left to smooth.

**Information used.** Only observations up to the origin, 2024-09. The seasonal indices, the SES level and alpha are all estimated on data ending at the origin. The only thing used about the 12 target months is their calendar dates, which are known in advance. The model is not refitted inside the horizon and no actual value from the validation period enters any prediction.

**ARIMA and SARIMA.** We fit three orders on the same training data. ARIMA(1,1,0) uses a regular difference, and its AR parameter is about −0.24. SARIMA(1,0,0)(0,1,0)₁₂ uses a seasonal difference, and its AR parameter is about 0.67: about two thirds of this month's year-on-year change carries into next month. SARIMA(0,1,1)(0,1,1)₁₂ uses both differences, with a regular MA parameter of about 0.02 and a seasonal one of about −0.70. All three orders were fixed before any validation score was computed.

### Compare preliminary results

**Explain your reasoning:** How does the additional model compare to the baseline? Is the improvement practically meaningful?

**SES on the raw series fails, as predicted.** MAE 14,293 and RMSE 17,873 — barely better than plain naive (15,618 / 17,982) and more than three times worse than seasonal naive. The plot shows why: it is a flat line at about 278,000 across months that actually range from 239,000 to 297,000. This is the clearest result in the notebook, and it is a negative one. It confirms that on this series the seasonal pattern, not the level, is what has to be modelled.

**SES on the deseasonalized series is competitive with the baseline, but we cannot claim it wins.** The two metrics disagree:

| Model | Validation MAE | Validation RMSE |
|---|---:|---:|
| Seasonal naive | 4,091.92 | **4,531.87** |
| SES (deseasonalized) | **3,765.02** | 4,630.60 |

SES is better on MAE by about 327 (8% lower), and worse on RMSE by about 99 (2% higher). MAE is an average error, RMSE punishes large individual misses. So SES is slightly more accurate in a typical month but makes one or two larger misses — mainly February 2025, where it predicted about 233,600 against an actual 238,700, while seasonal naive was closer. Averaging 55 years of seasonal behaviour gives a smoother, less noisy seasonal shape than copying one year, but it is less able to follow a month that departs from the long-run pattern.

**ARIMA without a seasonal part fails; SARIMA works.** ARIMA(1,1,0) has a MAE of 14,280, about the same as SES on the raw series, because its forecast is almost flat. SARIMA(1,0,0)(0,1,0)₁₂ has a MAE of 3,945 and the lowest RMSE of all seven models, 4,352. SARIMA(0,1,1)(0,1,1)₁₂ is more complex but does worse here: MAE 5,273 and RMSE 6,371. A more complex model is not automatically better.

**Is the SES gain practically meaningful? No, not yet.** The difference between SES (deseasonalized) and seasonal naive is about 330 million miles per month, around 0.1% of monthly travel, measured on 12 months from a single origin. That is well inside the noise we would expect from choosing a different origin, and the sensitivity table makes this concrete: simply estimating the seasonal indices from the last 30 years instead of all 55 moves the MAE from 3,765 to 2,669 — a change several times larger than the gap we are trying to interpret. A planner would not act differently under either model.

**What we can state with confidence:** modelling seasonality matters enormously (a 4x error reduction over plain naive); the choice between the leading seasonal models is not settled on this evidence. We are not declaring a winner at A3.2. Notebook 05 will re-run the comparison over several origins so the ranking rests on more than one year before we freeze a selection.

## Notebook 05: [Model evaluation](../notebooks/05_model_evaluation.ipynb)

### Rolling-origin validation

**Explain your reasoning:** what does the rolling validation change?

**It changes the ranking from notebook 04.** At the single origin 2024-09, SES on the deseasonalized series had the lowest MAE. Across the 194 non-COVID origins, all SES versions are clearly worse than seasonal naive. SARIMA(0,1,1)(0,1,1)₁₂ moves the other way: it was weak at that one origin but is second over all of them. One origin cannot rank models.

**SARIMA(1,0,0)(0,1,0)₁₂ comes first.** Its mean MAE is 3,541, which is 5.6% below seasonal naive. It also has the lowest mean RMSE (4,076) and beats seasonal naive at 72% of origins.

**ARIMA(1,1,0) does badly.** Its mean MAE is 16,535, close to plain naive. Differencing from month to month does not remove the yearly pattern. This is direct evidence that the seasonal part is what matters.

**The top of the table is close.** The first three models are within 0.5% of each other on mean MAE, and the windows overlap, so the origins are not independent. MAE alone does not separate them strongly.

**The two summaries agree on the winner.** With COVID windows included, SARIMA(1,0,0)(0,1,0)₁₂ is still first, with a mean MAE of 6,422 against 6,923 for seasonal naive. The first version of the project did not have this agreement: its selected model, seasonal naive with 5-year drift, lost its lead when COVID windows were included.

### Final comparison table

**Explain your reasoning:** interpret the test result.

**The frozen model did well.** SARIMA(1,0,0)(0,1,0)₁₂ has a test MAE of about 1,880 and an RMSE of about 2,346. It ranks 2nd of 12. It is better than plain seasonal naive (2,008), and only seasonal naive with 10-year drift is lower (1,753).

**The errors are small and mostly balanced.** The mean error is about −486 million miles per month, and the average error is about 0.7% of monthly travel. The largest miss is February 2026, where the forecast was 5,406 too low.

**Why it did better than the 5-year drift.** The drift model added the same 5,936 to every month, estimated largely from the COVID recovery, and it was too high by about 4,533 on average. SARIMA adds only a share of the latest change, and that share fades, so it did not carry the recovery forward for the whole year.

**This test is weaker evidence than it looks.** In the first version of the project we had already scored nine models on this period. We added ARIMA and SARIMA later, with the selection rule unchanged, the orders fixed in advance and the choice made on validation only. Still, the period was not fully unseen. New months of data are needed for an independent check.

**We do not switch to the 10-year drift.** It is slightly better on the test, but choosing it for that reason would be tuning on the test data.

**For the planner.** An average error of 0.7% is small enough for national annual planning. The model tends to run slightly low, so the upper part of the interval deserves attention.
