# A3.1 — Project proposal

- **Group:** G07 — Sreng Thormiteytechosar, Eng Soeunphirak, Eang Leangseang, Meu Panharathanak, Seng kimhour, Sov Kenpagna
- **Team leader:** Eng Soeunphirak
- **Title:** Forecasting Monthly US Vehicle Miles Traveled
- **Repository:** https://github.com/chosarlol/TSA301-M2-G07-US-Vehicle-Miles-Traveled-Forecasting

## Problem
- **Decision-maker:** a transport planner or road agency working at national level.
- **Why a forecast is useful:** capacity, maintenance and budget plans are set in advance and depend on expected travel, which changes strongly through the year.
- **Target:** total monthly vehicle miles traveled on all US highways, in millions of miles.
- **Frequency and horizon:** monthly, 12 months ahead, covering one full planning year.

## Data
- **Source and licence:** FRED series [TRFVOLUSM227NFWA](https://fred.stlouisfed.org/series/TRFVOLUSM227NFWA), U.S. Federal Highway Administration, public domain with citation requested.
- **Coverage:** January 1970 to September 2026, 681 observations.
- **Quality checks:** no duplicates, gaps, missing values or non-positive values.
- **Plots:** see [notebook 01](../notebooks/01_data_exploration.ipynb).
- **Reserved test dates:** October 2025 to September 2026, set aside before pattern exploration.

## Initial observations and risks
- Travel grew about 3.5 times between 1970 and 2025.
- The yearly pattern is strong: February is about 15% below the year average, and July and August are 9% to 10% above it.
- April 2020 fell 39% year on year, and annual travel recovered only in October 2024. Growth estimated from recent years may be misleading.
- The data is a national total, so it cannot support decisions about a specific road or state.

## Methods
- **Baselines:** naive and seasonal naive.
- **Candidates:** SES on the raw and deseasonalized series. Seasonal naive with drift and Holt's damped trend were added at A3.3 because the earlier models forecast too low. ARIMA and SARIMA were added after they were taught on 23 December 2026.

## Team roles
See the [team table](../README.md#team) and [team contributions](team_contributions.md).

## Topic registration
**Status: Approved**

| Field | Preferred topic | Alternative topic |
|---|---|---|
| Topic | Forecasting monthly US vehicle miles traveled | Forecasting monthly US retail sales |
| Category | Transport and mobility | Retail and sales |
| Dataset | [TRFVOLUSM227NFWA](https://fred.stlouisfed.org/series/TRFVOLUSM227NFWA) | Not listed in the registration sheet |
| Target | Monthly vehicle miles traveled | Monthly US retail sales |
| Frequency and horizon | Monthly, 12 months | Not listed separately |

- **Duplicate check:** no duplicate warning shown in the registration sheet.
- **Category capacity:** available.

### Lecturer feedback and our response
> Confirm the historical coverage and units. Investigate seasonality and COVID-19 disruptions, and evaluate 12-month forecasts using chronological validation.

| Request | Response | Evidence |
|---|---|---|
| Confirm coverage and units | January 1970 to September 2026, 681 months with no gaps, in millions of miles | [Notebook 01](../notebooks/01_data_exploration.ipynb) |
| Investigate seasonality | Strong 12-month pattern: February about 15% below the year average, July and August 9% to 10% above | [Notebook 01](../notebooks/01_data_exploration.ipynb) |
| Investigate COVID-19 | April 2020 fell 39% year on year; annual travel recovered in October 2024 | [Notebook 01](../notebooks/01_data_exploration.ipynb) |
| Evaluate 12-month forecasts chronologically | 229 rolling 12-month origins, then one held-out test from October 2025 to September 2026 | [Notebook 05](../notebooks/05_model_evaluation.ipynb) |
