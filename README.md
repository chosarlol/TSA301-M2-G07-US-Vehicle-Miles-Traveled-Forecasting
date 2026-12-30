# TSA301 — Forecasting Monthly US Vehicle Miles Traveled

DSE Year 3 — M2 | Group G07

## Project overview
A transport planner or road agency needs a 12-month-ahead estimate of road travel demand (vehicle miles traveled, VMT) to support planning. This project compares nine simple forecasting methods on monthly US data using chronological, rolling-origin validation, tests the chosen method once on held-out data, and forecasts October 2026 to September 2027.

**Main results**
- **Forecast:** 3,386,179 million miles over the 12 months, 1.49% above the previous 12 months.
- **Selected method:** seasonal naive plus a 5-year drift, chosen by a rule fixed before the results were computed.
- **Main caution:** on the held-out test the selected method ranked 6th of 9 and ran too high. Treat the forecast as near the top of the plausible range.

## Team
| Name | GitHub username | Primary responsibility |
|---|---|---|
| Sreng Thormiteytechosar | chosarlol | Data lead |
| Eng Soeunphirak | esphirak | EDA lead |
| Eang Leangseang | seangcha | Baseline lead |
| Meu Panharathanak | meupanharathanak | Modelling lead |
| Seng kimhour | KimhourSeng | Evaluation lead |
| Sov Kenpagna | sovkenpagna-cmyk | GitHub and documentation lead |

## Data and forecasting task
- **Source:** FRED series [TRFVOLUSM227NFWA](https://fred.stlouisfed.org/series/TRFVOLUSM227NFWA), published by the U.S. Federal Highway Administration. Public domain with citation requested, accessed 23 December 2026.
- **Target:** total monthly vehicle miles traveled, all US highways, in millions of miles, not seasonally adjusted.
- **Coverage:** January 1970 to September 2026, 681 monthly observations.
- **Horizon:** 12 months, issued as one fixed forecast from a single origin.
- **Quality:** no duplicate months, gaps, missing values or non-positive values. Nothing was removed or filled.
- **Limitations:** national total only, with no split by state, road or vehicle type. April 2020 fell 39% year on year (COVID-19) and is kept as genuine data. Annual travel regained its pre-COVID level only in October 2024, so recent growth is partly a rebound.

Full record: [data/README.md](data/README.md).

## Methodology
**Split** (chronological, counted back from the end of the series):

| Part | Period | Months |
|---|---|---:|
| Train | 1970-01 to 2024-09 | 657 |
| Validation | 2024-10 to 2025-09 | 12 |
| Test | 2025-10 to 2026-09 | 12 |

Notebooks 01, 02, 04 and 05 use this split. Notebook 03 currently does not; see [Known issues](#known-issues).

**Models**

| Model | Idea |
|---|---|
| `naive` | Last value, held flat |
| `seasonal_naive` | Same month last year |
| `seasonal_naive_drift3y`, `5y`, `10y` | Same month last year plus the average year-on-year change over the last 3, 5 or 10 years |
| `ses_raw` | Simple exponential smoothing (SES) on the raw series |
| `ses_deseason`, `ses_deseason_30y` | SES after removing seasonality, with indices from all history or the last 30 years |
| `holt_damped_deseason` | Holt's damped trend on the deseasonalized series |

**Validation and selection.** Notebook 05 repeats the 12-month forecast from 229 monthly origins (2005-09 to 2024-09) and refits every model each time. The rule was to pick the lowest mean MAE over the 194 origins whose target months do not overlap January 2020 to December 2021. The choice was then frozen and evaluated on the test period.

**Leakage safeguards in notebooks 04 and 05.** There is no shuffling, and seasonal indices, drift and smoothing parameters use only data up to each origin.

**Metrics.** MAE (primary) and RMSE, in millions of miles.

## Results
All errors are in millions of miles. Bias is forecast minus actual, so a positive value means the forecast was too high.

| Model | Validation MAE | Validation RMSE | Test MAE | Test RMSE | Test bias |
|---|---:|---:|---:|---:|---:|
| **Seasonal naive + 5y drift (selected)** | **3,557.7** | **4,148.2** | **4,566.7** | **5,022.5** | **+4,532.7** |
| Seasonal naive + 3y drift | 3,633.9 | 4,224.2 | 2,596.0 | 2,925.0 | +1,968.5 |
| Seasonal naive + 10y drift | 3,659.2 | 4,241.0 | 1,753.0 | 2,248.6 | +613.1 |
| Seasonal naive | 3,750.2 | 4,286.4 | 2,008.3 | 2,578.8 | −1,403.5 |
| SES deseasonalized, 30y indices | 5,045.2 | 6,012.7 | 5,307.1 | 6,086.0 | +5,080.3 |
| Holt damped, deseasonalized | 6,023.8 | 7,164.6 | 3,470.3 | 4,198.0 | +504.7 |
| SES deseasonalized | 6,046.4 | 7,173.9 | 3,449.9 | 4,149.1 | +386.2 |
| SES on raw series | 16,434.0 | 20,090.7 | 13,491.7 | 17,468.1 | +5,095.7 |
| Naive | 17,157.8 | 20,971.1 | 13,760.8 | 16,787.5 | +1,628.3 |

Validation is the mean over 194 rolling origins. Test is one forecast from September 2025.

**What the results show**
- **Seasonality matters most.** Models that ignore it have more than twice the error of every model that includes it.
- **One origin is not enough to rank models.** From the single origin 2024-09, deseasonalized SES had a slightly lower MAE than seasonal naive (3,765.0 against 4,091.9) but a higher RMSE (4,630.6 against 4,531.9). Over 194 origins it was clearly worse.
- **The selection margin was thin.** The chosen model had 5.1% lower mean MAE than seasonal naive and beat it at 54.6% of origins. The windows overlap, so this is weak evidence. With COVID windows included, the 10-year drift ranks first.
- **The selected model did worse on the test than seasonal naive.** Its 5-year drift was estimated largely from the COVID recovery (+5,936 per month), so it forecast too high in 11 of 12 months. Its average test error was still about 1.6% of monthly travel.

We did not change the selection after seeing the test result, because that would mean tuning on the test data.

## Final forecast and decision support
Notebook 06 applies the frozen method to all 681 months.

| October 2026 to September 2027 | Millions of miles |
|---|---:|
| 12-month total | 3,386,179 |
| Previous 12 months (actual) | 3,336,332 |
| Busiest month (July 2027) | 301,843 |
| Quietest month (February 2027) | 249,022 |
| Average width of the 80% interval | 10,169 |

- **Uncertainty:** the 80% and 95% intervals come from the method's own validation errors at each horizon step. They describe normal conditions and exclude COVID-scale shocks.
- **Known bias:** this forecast adds a drift of +4,154 per month, still measured partly over the COVID recovery. The 5-year window gives the highest total of all windows tried. A 10-year window gives about 32,000 million miles (1.0%) less.
- **Use it for:** national capacity, maintenance and budget planning, and timing work around the February low and the July to August peak.
- **Do not use it for:** a specific road, state or vehicle type, or for congestion.
- **Assumptions:** the seasonal pattern stays similar, growth resembles the last five years, and there is no major shock or data revision.

**Next improvements:** re-estimate drift on a COVID-free window and validate it with a new held-out period; compare seasonal ARIMA once it has been taught; test whether the seasonal pattern is changing.

## Known issues
Found on 30 December 2026 by running the notebooks in order from a clean copy.

1. **Notebook 04 stops on a clean run.** It needs `results/validation_predictions.csv`, which the current notebook 03 does not create. Notebooks 05 and 06 do not depend on 03 or 04 and run correctly.
2. **Notebook 03 uses a different split.** It validates on January 2024 to December 2025, which includes three months of the project's test period (October to December 2025). Its results are therefore not comparable with the table above and are not used there.
3. **Notebook 03's saved output came from a different data file.** That file ended in October 2026. With the committed CSV, MAE is 3,592.96 and RMSE is 4,190.80, not the 3,597.17 and 4,192.80 written in the notebook.

## Repository setup and reproduction
```sh
git clone https://github.com/chosarlol/TSA301-M2-G07-US-Vehicle-Miles-Traveled-Forecasting.git
cd TSA301-M2-G07-US-Vehicle-Miles-Traveled-Forecasting
python -m pip install -r requirements.txt
jupyter notebook
```
Run the notebooks in `notebooks/` in number order. Notebook 06 needs a file written by 05. Colab steps are in [docs/getting_started.md](docs/getting_started.md).

Tested with Python 3.14.0, pandas 2.3.3, numpy 2.3.5, matplotlib 3.10.8 and statsmodels 0.14.6.

| Notebook | Purpose | Checkpoint |
|---|---|---|
| [01_data_exploration](notebooks/01_data_exploration.ipynb) | Data checks, trend, seasonality, COVID-19 | A3.1 |
| [02_data_preparation](notebooks/02_data_preparation.ipynb) | Preparation and split | A3.2 |
| [03_baseline_forecasting](notebooks/03_baseline_forecasting.ipynb) | Seasonal naive baseline | A3.2 |
| [04_model_implementation](notebooks/04_model_implementation.ipynb) | SES, raw and deseasonalized | A3.2 |
| [05_model_evaluation](notebooks/05_model_evaluation.ipynb) | Rolling validation, selection, test | A3.3 |
| [06_final_forecast](notebooks/06_final_forecast.ipynb) | 12-month forecast and intervals | A4.1 / A4.2 |

The notebooks write tables to `results/` and plots to `results/figures/`. These files are not committed yet, so run the notebooks to create them. See [results/README.md](results/README.md).

## Project documents
- [Project proposal](docs/project_proposal.md)
- [Checkpoint checklist](docs/checkpoint_checklist.md)
- [Team contributions](docs/team_contributions.md)
- [Presentation outline](docs/presentation_outline.md)
- [Assessment rubrics](docs/assessment_rubrics.md)
- [Learning resources](docs/resources.md)
- [Scaffold instructions](docs/scaffold_workflow.md)

| Assessment | Course weight | Deadline |
|---|---:|---|
| A3.1 — Problem and data suitability | 5% | 16 Dec 2026 |
| A3.2 — Baseline and models | 5% | 23 Dec 2026 |
| A3.3 — Validation and evaluation | 5% | 30 Dec 2026 |
| A4.1 — Final forecasting portfolio | 20% | 6 Jan 2027 |
| A4.2 — Individual defence | 10% | 6 Jan 2027 |

## References and AI use
- Data: U.S. Federal Highway Administration, Vehicle Miles Traveled [TRFVOLUSM227NFWA], retrieved from FRED, Federal Reserve Bank of St. Louis, accessed 23 December 2026.
- Methods: Hyndman & Athanasopoulos, *Forecasting: Principles and Practice* (3rd ed.); statsmodels documentation.
- Template: TSA301 Project Scaffold v6 and Final Project Guide v5.
- AI assistance: Claude (Anthropic) helped draft notebook code and documentation. The team ran the notebooks, checked the split dates and the metrics, and each member can explain the code.
