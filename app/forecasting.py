"""Data loading and forecasting functions, taken from notebooks 04 to 06.

No Streamlit code here, so the results can be checked against the notebooks (see check_app.py).
"""
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import Holt, SimpleExpSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "TRFVOLUSM227NFWA.csv"
RESULTS = ROOT / "results"

UNITS = "millions of miles"
HORIZON = SEASON = 12
SELECTED = "sarima_100_010"
FIRST_ORIGIN = pd.Timestamp("2005-09-01")  # first rolling origin in notebook 05

MODELS = {
    "sarima_100_010": "SARIMA(1,0,0)(0,1,0)₁₂",
    "sarima_011_011": "SARIMA(0,1,1)(0,1,1)₁₂",
    "seasonal_naive": "Seasonal naive",
    "seasonal_naive_drift3y": "Seasonal naive + 3y drift",
    "seasonal_naive_drift5y": "Seasonal naive + 5y drift",
    "seasonal_naive_drift10y": "Seasonal naive + 10y drift",
    "ses_deseason": "SES deseasonalized",
    "ses_deseason_30y": "SES deseasonalized, 30y indices",
    "holt_damped_deseason": "Holt damped, deseasonalized",
    "arima_110": "ARIMA(1,1,0)",
    "ses_raw": "SES on raw series",
    "naive": "Naive",
}

SARIMA_ORDERS = {
    "arima_110": ((1, 1, 0), (0, 0, 0, 0)),
    "sarima_100_010": ((1, 0, 0), (0, 1, 0, SEASON)),
    "sarima_011_011": ((0, 1, 1), (0, 1, 1, SEASON)),
}


def load_series():
    df = pd.read_csv(DATA_FILE, parse_dates=["observation_date"])
    y = df.set_index("observation_date")["TRFVOLUSM227NFWA"].astype(float).sort_index().asfreq("MS")
    y.index.name, y.name = "month", "vmt"
    if y.isna().any():
        raise ValueError("The series has missing months.")
    return y


def last_years(y, years):
    return y.loc[y.index.max() - pd.DateOffset(years=years) + pd.DateOffset(months=1):]


def target_months(origin):
    return pd.date_range(origin + pd.DateOffset(months=1), periods=HORIZON, freq="MS")


def seasonal_indices(y):
    """Ratio-to-moving-average seasonal indices, median per calendar month, averaging 1."""
    ma = y.rolling(SEASON + 1, center=True).apply(
        lambda w: (w[0] / 2 + w[1:SEASON].sum() + w[SEASON] / 2) / SEASON, raw=True)
    ratio = (y / ma).dropna()
    idx = ratio.groupby(ratio.index.month).median()
    return idx / idx.mean()


def forecast_model(name, history):
    """12-month forecast from the last month of `history`, using only `history`."""
    targets = target_months(history.index.max())

    if name == "naive":
        values = np.repeat(history.iloc[-1], HORIZON)
    elif name.startswith("seasonal_naive"):
        values = history.reindex(targets - pd.DateOffset(years=1)).to_numpy()
        if "drift" in name:
            years = int(name.removeprefix("seasonal_naive_drift").removesuffix("y"))
            values = values + last_years(history.diff(SEASON).dropna(), years).mean()
    elif name == "ses_raw":
        values = SimpleExpSmoothing(history, initialization_method="estimated").fit().forecast(HORIZON).to_numpy()
    elif name in ("ses_deseason", "ses_deseason_30y", "holt_damped_deseason"):
        idx = seasonal_indices(last_years(history, 30) if name.endswith("_30y") else history)
        deseasonalized = history / history.index.month.map(idx).to_numpy()
        if name == "holt_damped_deseason":
            model = Holt(deseasonalized, damped_trend=True, initialization_method="estimated")
        else:
            model = SimpleExpSmoothing(deseasonalized, initialization_method="estimated")
        values = model.fit().forecast(HORIZON).to_numpy() * targets.month.map(idx).to_numpy()
    else:
        order, seasonal_order = SARIMA_ORDERS[name]
        values = (SARIMAX(history, order=order, seasonal_order=seasonal_order)
                  .fit(disp=False, maxiter=200).forecast(HORIZON).to_numpy())

    return pd.Series(values, index=targets, name=name)


def scores(actual, forecast):
    """MAE, RMSE and bias (forecast minus actual) over the months present in `actual`."""
    error = forecast.reindex(actual.index) - actual
    return {"MAE": error.abs().mean(), "RMSE": np.sqrt((error ** 2).mean()), "Bias": error.mean()}
