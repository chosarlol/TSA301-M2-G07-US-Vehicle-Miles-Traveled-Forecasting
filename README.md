# TSA301 — Forecasting Monthly US Vehicle Miles Traveled

DSE Year 3 — M2 | Group G07

## Project overview
A transport planner or road agency needs a 12-month-ahead estimate of road travel demand (vehicle miles traveled, VMT) to support planning. This project compares 12 forecasting methods, including ARIMA and SARIMA, on monthly US data using chronological, rolling-origin validation, tests the chosen method once on held-out data, and forecasts October 2026 to September 2027.

**Main results**
- **Forecast:** 3,338,931 million miles over the 12 months, 0.08% above the previous 12 months.
- **Selected method:** SARIMA(1,0,0)(0,1,0)₁₂, with the lowest average validation error. It ranked 2nd of 12 on the test period.
- **Main caution:** the model has no lasting growth term, so it tends to forecast slightly too low.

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

Notebooks 01 to 05 all use this split.

**Models**

| Model | Idea |
|---|---|
| `naive` | Last value, held flat |
| `seasonal_naive` | Same month last year |
| `seasonal_naive_drift3y`, `5y`, `10y` | Same month last year plus the average year-on-year change over the last 3, 5 or 10 years |
| `ses_raw` | Simple exponential smoothing (SES) on the raw series |
| `ses_deseason`, `ses_deseason_30y` | SES after removing seasonality, with indices from all history or the last 30 years |
| `holt_damped_deseason` | Holt's damped trend on the deseasonalized series |
| `arima_110` | ARIMA(1,1,0): regular difference, no seasonal part |
| `sarima_100_010` | SARIMA(1,0,0)(0,1,0)₁₂: seasonal difference and one AR term |
| `sarima_011_011` | SARIMA(0,1,1)(0,1,1)₁₂: both differences and two MA terms |

**Validation and selection.** Notebook 05 repeats the 12-month forecast from 229 monthly origins (2005-09 to 2024-09) and refits every model each time. The rule was to pick the lowest mean MAE over the 194 origins whose target months do not overlap January 2020 to December 2021. The choice was then frozen and evaluated on the test period.

**Two versions.** The first version compared nine models without ARIMA and SARIMA, and evaluated its choice (5-year drift, 6th of 9) on the test period. After ARIMA and SARIMA were taught on 23 December 2026, we added three models with orders fixed in advance and applied the same rule. The test period had therefore been seen once before the final selection.

**Leakage safeguards.** There is no shuffling, and seasonal indices, drift, smoothing and ARIMA/SARIMA parameters use only data up to each origin.

**Metrics.** MAE (primary) and RMSE, in millions of miles.

## Results
All errors are in millions of miles. Bias is forecast minus actual, so a positive value means the forecast was too high.

| Model | Validation MAE | Validation RMSE | Test MAE | Test RMSE | Test bias |
|---|---:|---:|---:|---:|---:|
| **SARIMA(1,0,0)(0,1,0)₁₂ (selected)** | **3,541.2** | **4,076.2** | **1,880.2** | **2,345.8** | **−486.1** |
| SARIMA(0,1,1)(0,1,1)₁₂ | 3,551.4 | 4,199.1 | 2,412.5 | 2,811.0 | +484.0 |
| Seasonal naive + 5y drift | 3,557.7 | 4,148.2 | 4,566.7 | 5,022.5 | +4,532.7 |
| Seasonal naive + 3y drift | 3,633.9 | 4,224.2 | 2,596.0 | 2,925.0 | +1,968.5 |
| Seasonal naive + 10y drift | 3,659.2 | 4,241.0 | 1,753.0 | 2,248.6 | +613.1 |
| Seasonal naive | 3,750.2 | 4,286.4 | 2,008.3 | 2,578.8 | −1,403.5 |
| SES deseasonalized, 30y indices | 5,045.2 | 6,012.7 | 5,307.1 | 6,086.0 | +5,080.3 |
| Holt damped, deseasonalized | 6,023.8 | 7,164.6 | 3,470.3 | 4,198.0 | +504.7 |
| SES deseasonalized | 6,046.4 | 7,173.9 | 3,449.9 | 4,149.1 | +386.2 |
| SES on raw series | 16,434.0 | 20,090.7 | 13,491.7 | 17,468.1 | +5,095.7 |
| ARIMA(1,1,0) | 16,535.4 | 20,209.4 | 13,412.9 | 17,349.4 | +4,896.1 |
| Naive | 17,157.8 | 20,971.1 | 13,760.8 | 16,787.5 | +1,628.3 |

Validation is the mean over 194 rolling origins. Test is one forecast from September 2025.

**What the results show**
- **Seasonality matters most.** Models that ignore it, including ARIMA(1,1,0), have more than twice the error of every model that includes it.
- **SARIMA(1,0,0)(0,1,0)₁₂ is first in validation.** It has the lowest MAE and RMSE, beats seasonal naive at 72.2% of origins, and stays first when COVID windows are included.
- **The lead is narrow.** The first three models are within 0.5% on mean MAE, and the validation windows overlap.
- **It held up on the test.** Its MAE of 1,880.2 is about 0.7% of monthly travel. Only the 10-year drift was lower, and we did not switch to it, because that would mean tuning on the test data.
- **The test is not fully independent**, because we had seen this period in the first version. New months of data are needed for that.

## Final forecast and decision support
Notebook 06 refits the frozen model on all 681 months.

| October 2026 to September 2027 | Millions of miles |
|---|---:|
| 12-month total | 3,338,931 |
| Previous 12 months (actual) | 3,336,332 |
| Busiest month (July 2027) | 297,712 |
| Quietest month (February 2027) | 245,041 |
| Average width of the 80% interval | 9,935 |

- **How it works:** each forecast is the same month last year plus a fading share of the latest year-on-year change.
- **Uncertainty:** the 80% and 95% intervals come from the model's own validation errors at each horizon step. They describe normal conditions and exclude COVID-scale shocks.
- **Known bias:** the model tends to run low, by 1,678 per month on average in validation and 486 on the test. The other leading models give totals between 0.00% and 1.49% above the previous 12 months.
- **Use it for:** national capacity, maintenance and budget planning, and timing work around the February low and the July peak.
- **Do not use it for:** a specific road, state or vehicle type, or for congestion.
- **Assumptions:** the seasonal pattern stays similar, there is no strong new growth or decline, and there is no major shock or data revision.

**Next improvements:** check the forecast against new months; compare a SARIMA model with a growth term; test whether the seasonal pattern is changing.

## Repository setup and reproduction
```sh
git clone https://github.com/chosarlol/TSA301-M2-G07-US-Vehicle-Miles-Traveled-Forecasting.git
cd TSA301-M2-G07-US-Vehicle-Miles-Traveled-Forecasting
python -m pip install -r requirements.txt
jupyter notebook
```
Run the notebooks in `notebooks/` in number order: 04 needs a file written by 03, and 06 needs one written by 05. All six ran in order from a clean copy on 30 December 2026. Colab steps are in [docs/getting_started.md](docs/getting_started.md).

Tested with Python 3.14.0, pandas 2.3.3, numpy 2.3.5, matplotlib 3.10.8 and statsmodels 0.14.6.

| Notebook | Purpose | Checkpoint |
|---|---|---|
| [01_data_exploration](notebooks/01_data_exploration.ipynb) | Data checks, trend, seasonality, COVID-19 | A3.1 |
| [02_data_preparation](notebooks/02_data_preparation.ipynb) | Preparation and split | A3.2 |
| [03_baseline_forecasting](notebooks/03_baseline_forecasting.ipynb) | Naive and seasonal naive baselines | A3.2 |
| [04_model_implementation](notebooks/04_model_implementation.ipynb) | SES, ARIMA and SARIMA | A3.2 |
| [05_model_evaluation](notebooks/05_model_evaluation.ipynb) | Rolling validation, selection, test | A3.3 |
| [06_final_forecast](notebooks/06_final_forecast.ipynb) | 12-month forecast and intervals | A4.1 / A4.2 |

The notebooks write tables to `results/` and plots to `results/figures/`. See [results/README.md](results/README.md).

## Streamlit app
```sh
python -m streamlit run app/streamlit_app.py
```
The app opens in the browser and reads the saved files in `data/` and `results/`, so the notebooks do not need to be run first. Its pages show the final forecast, the data, the comparison of the 12 models, and the method and limits. "Try a forecast" refits chosen models from any month since September 2005.

`python app/check_app.py` checks that the app's models reproduce the results of notebooks 05 and 06. Tested with streamlit 1.69.0 and plotly 7.3.0.

## Project documents
- [Project proposal](docs/project_proposal.md)
- [Explain your reasoning](docs/reasoning.md)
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
