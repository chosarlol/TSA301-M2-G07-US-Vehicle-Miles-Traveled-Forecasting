"""Check that the app's models reproduce the notebook results. Run: python app/check_app.py"""
import warnings

import numpy as np
import pandas as pd

import forecasting as fc

warnings.filterwarnings("ignore")
series = fc.load_series()

# Final forecast (notebook 06).
saved = pd.read_csv(fc.RESULTS / "forecasts.csv")
assert np.allclose(fc.forecast_model(fc.SELECTED, series), saved["forecast"], rtol=1e-5)
print("Final forecast matches notebook 06.")

# Test period (notebook 05), all 12 models.
test = series.iloc[-12:]
table = pd.read_csv(fc.RESULTS / "model_comparison.csv").set_index("model")
assert set(table.index) == set(fc.MODELS)
for name in fc.MODELS:
    got = fc.scores(test, fc.forecast_model(name, series.iloc[:-12]))
    want = table.loc[name, ["test_MAE", "test_RMSE", "test_bias"]].astype(float)
    assert np.allclose(list(got.values()), want, rtol=1e-3, atol=1), (name, got, want.to_dict())
print("Test scores match notebook 05 for all", len(fc.MODELS), "models.")
