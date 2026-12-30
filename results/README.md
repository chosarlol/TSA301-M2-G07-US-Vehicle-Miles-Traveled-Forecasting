# Results
The notebooks create every file below. All values are in millions of miles unless a column says otherwise. The results are interpreted in the [main README](../README.md#results).

## Tables
| File | Created by | Content |
|---|---|---|
| `split_record.csv` | 02 and 03 | Train, validation and test dates |
| `validation_predictions.csv` | 03, then 04 adds SES, ARIMA and SARIMA | Single-origin predictions for 2024-10 to 2025-09 |
| `rolling_validation.csv` | 05 | MAE, RMSE and bias for each origin and model |
| `rolling_validation_summary.csv` | 05 | Mean validation metrics, COVID windows excluded |
| `model_comparison.csv` | 03 and 04, then replaced by 05 | Final comparison: rolling validation and test metrics for 12 models |
| `test_predictions.csv` | 05 | Selected model against actuals, 2025-10 to 2026-09 |
| `validation_errors_selected.csv` | 05 | Errors by horizon step, used for the intervals in 06 |
| `forecasts.csv` | 06 | Final forecast, 2026-10 to 2027-09, with 80% and 95% intervals |

## Figures in `figures/`
| File | Shows |
|---|---|
| `01_series_full.png`, `01_series_recent.png` | Full series and the last ten years |
| `01_seasonal_subseries.png`, `01_acf.png` | Seasonal pattern and autocorrelation |
| `01_covid.png` | COVID-19 drop and recovery |
| `03_baseline_validation.png`, `03_baseline_error_by_horizon.png` | Baselines against actuals and their errors |
| `04_seasonal_indices.png` | Seasonal indices from training data |
| `04_differencing_acf.png` | Autocorrelation after regular and seasonal differencing |
| `04_model_validation.png`, `04_model_comparison.png` | Single-origin model comparison |
| `05_rolling_validation.png` | Rolling-origin comparison |
| `05_test_evaluation.png`, `05_residuals.png` | Test result and error checks |
| `06_final_forecast.png` | Final forecast with intervals |

If you rerun 03 or 04 after 05, run 05 again so that `model_comparison.csv` holds the final table.
