"""US vehicle miles traveled: forecast dashboard. Run: streamlit run app/streamlit_app.py"""
import warnings

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import forecasting as fc
from forecasting import MODELS, RESULTS, SELECTED, UNITS

warnings.filterwarnings("ignore")  # statsmodels convergence messages, as in notebook 05
st.set_page_config(page_title="US road travel forecast", page_icon="🛣️", layout="wide")

DARK = st.context.theme.type == "dark"
HUES = dict(zip(
    ["blue", "orange", "aqua", "yellow", "magenta", "green", "violet", "red"],
    ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263"] if DARK else
    ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]))
INK, MUTED = ("#efefef", "#8a8a8a") if DARK else ("#191919", "#8f8f8f")
BLUE = HUES["blue"]

# Each model keeps the same color and dash on every page.
STYLE = {
    "sarima_100_010": ("blue", "solid"), "sarima_011_011": ("orange", "solid"),
    "seasonal_naive": ("aqua", "solid"),
    "seasonal_naive_drift3y": ("violet", "dot"), "seasonal_naive_drift5y": ("violet", "solid"),
    "seasonal_naive_drift10y": ("violet", "dash"),
    "ses_deseason": ("magenta", "solid"), "ses_deseason_30y": ("magenta", "dash"),
    "holt_damped_deseason": ("green", "solid"), "arima_110": ("red", "solid"),
    "ses_raw": ("yellow", "dash"), "naive": ("yellow", "solid"),
}
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


@st.cache_data
def load_series():
    return fc.load_series()


@st.cache_data
def load_result(name, dates=()):
    return pd.read_csv(RESULTS / name, parse_dates=list(dates))


@st.cache_data(show_spinner="Fitting models…")
def live_forecast(name, origin):
    return fc.forecast_model(name, load_series().loc[:origin])


def month_name(date):
    return f"{date:%B %Y}"


def model_line(name, x, y):
    hue, dash = STYLE[name]
    return go.Scatter(x=x, y=y, name=MODELS[name], mode="lines", line=dict(color=HUES[hue], width=2, dash=dash))


def draw_order(models):
    """Selected model last, so its line is drawn on top."""
    return sorted(models, key=lambda m: m == SELECTED)


def show(fig, ytitle=f"VMT ({UNITS})", height=420, **layout):
    options = dict(height=height, margin=dict(l=10, r=10, t=30, b=10), hovermode="x unified",
                   legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0))
    fig.update_layout(**(options | layout))
    fig.update_yaxes(title=ytitle, tickformat=",", hoverformat=",.0f")
    st.plotly_chart(fig, config={"displaylogo": False})


def forecast_page():
    series = load_series()
    fcst = load_result("forecasts.csv", ["forecast_origin", "target_month"])
    first, last = fcst["target_month"].iloc[[0, -1]]
    st.title("US road travel: 12-month forecast")
    st.write(f"Total monthly vehicle miles traveled (VMT) on all US highways, "
             f"{month_name(first)} to {month_name(last)}, in {UNITS}.")
    if fcst["forecast_origin"].iloc[0] != series.index.max():
        st.warning("The data has changed since this forecast was made. Run notebooks 05 and 06 again.")

    total, previous = fcst["forecast"].sum(), series.iloc[-12:].sum()
    high, low = fcst.loc[fcst["forecast"].idxmax()], fcst.loc[fcst["forecast"].idxmin()]
    cols = st.columns(4)
    cols[0].metric("12-month total", f"{total:,.0f}")
    cols[1].metric("Change on previous 12 months", f"{total / previous - 1:+.2%}")
    cols[2].metric(f"Busiest: {month_name(high['target_month'])}", f"{high['forecast']:,.0f}")
    cols[3].metric(f"Quietest: {month_name(low['target_month'])}", f"{low['forecast']:,.0f}")

    years = st.segmented_control("History shown", [2, 4, 10], default=4, required=True,
                                 format_func=lambda y: f"{y} years")
    history = fc.last_years(series, years)
    fig = go.Figure()
    for level, alpha in ((95, 0.15), (80, 0.25)):
        band = f"rgba(51,140,237,{alpha})"
        fig.add_scatter(x=fcst["target_month"], y=fcst[f"upper_{level}"], mode="lines", line_width=0,
                        showlegend=False, name=f"Upper {level}%", legendgroup=str(level))
        fig.add_scatter(x=fcst["target_month"], y=fcst[f"lower_{level}"], mode="lines", line_width=0,
                        fill="tonexty", fillcolor=band, name=f"{level}% interval", legendgroup=str(level),
                        hoverinfo="skip")
        fig.add_scatter(x=fcst["target_month"], y=fcst[f"lower_{level}"], mode="lines", line_width=0,
                        showlegend=False, name=f"Lower {level}%", legendgroup=str(level))
    fig.add_scatter(x=history.index, y=history, name="Actual", mode="lines", line=dict(color=MUTED, width=2))
    fig.add_scatter(x=fcst["target_month"], y=fcst["forecast"], name="Forecast", mode="lines+markers",
                    line=dict(color=BLUE, width=2), marker_size=8)
    show(fig, height=460)

    st.info("The model tends to forecast slightly low: on average "
            f"{-load_result('validation_errors_selected.csv')['error'].mean():,.0f} per month below actual in "
            "validation. The intervals describe normal conditions, not a COVID-scale shock.")

    st.subheader("Monthly figures")
    table = pd.DataFrame({
        "Month": fcst["target_month"].dt.strftime("%b %Y"),
        "Forecast": fcst["forecast"], "80% low": fcst["lower_80"], "80% high": fcst["upper_80"],
        "95% low": fcst["lower_95"], "95% high": fcst["upper_95"],
        "Same month last year": fcst["same_month_last_year"], "Change": fcst["change_added"]})
    st.dataframe(table.style.format("{:,.0f}", subset=table.columns[1:-1]).format("{:+,.0f}", subset=["Change"]),
                 hide_index=True, height="content")
    st.download_button("Download forecast (CSV)", (RESULTS / "forecasts.csv").read_bytes(),
                       "vmt_forecast.csv", "text/csv")


def data_page():
    series = load_series()
    st.title("Explore the data")
    st.write(f"{len(series)} months from {month_name(series.index[0])} to {month_name(series.index[-1])}, "
             "not seasonally adjusted. Source: FHWA, via FRED series TRFVOLUSM227NFWA.")
    first, last = series.index.year.min(), series.index.year.max()
    start, end = st.slider("Years", first, last, (first, last))
    y = series.loc[str(start):str(end)]

    st.subheader("Monthly travel and 12-month average")
    fig = go.Figure()
    fig.add_scatter(x=y.index, y=y, name="Monthly", mode="lines", line=dict(color=MUTED, width=1))
    average = series.rolling(12).mean().loc[y.index]
    fig.add_scatter(x=y.index, y=average, name="Average of last 12 months", mode="lines",
                    line=dict(color=BLUE, width=2))
    show(fig)

    st.subheader("Change on the same month a year earlier")
    change = (series.pct_change(12) * 100).loc[y.index].dropna()
    if change.empty:
        st.info("The first year of data has no earlier year to compare with.")
    else:
        fig = go.Figure(go.Scatter(x=change.index, y=change, mode="lines", line=dict(color=BLUE, width=2),
                                   hovertemplate="%{y:+.1f}%<extra></extra>"))
        fig.add_hline(y=0, line=dict(color=MUTED, width=1))
        show(fig, "Change (%)", 320)
        st.caption(f"Largest fall in this range: {change.min():+.1f}% in {month_name(change.idxmin())}. "
                   f"Largest rise: {change.max():+.1f}% in {month_name(change.idxmax())}.")

    st.subheader("Seasonal pattern")
    if len(y) < 36:
        st.info("Choose at least three full years to estimate the seasonal pattern.")
    else:
        pattern = (fc.seasonal_indices(y) - 1) * 100
        fig = go.Figure(go.Bar(x=MONTHS, y=pattern, marker_color=[BLUE if v >= 0 else HUES["red"] for v in pattern],
                               text=[f"{v:+.1f}%" for v in pattern], textposition="outside", cliponaxis=False,
                               hovertemplate="%{x}: %{y:+.1f}%<extra></extra>"))
        show(fig, "Difference from an average month (%)", 360, hovermode="closest", bargap=0.35)
        st.caption("Ratio-to-moving-average indices, estimated from the years selected above.")

    with st.expander("Data table"):
        st.dataframe(pd.DataFrame({"Month": y.index.strftime("%Y-%m"), f"VMT ({UNITS})": y.to_numpy()}),
                     hide_index=True)


def models_page():
    st.title("Compare the models")
    st.write("Each of the 12 models was refitted at 229 monthly origins and asked for the next 12 months. "
             "The model with the lowest average validation MAE was selected, then checked on the test period, "
             "October 2025 to September 2026.")
    rolling = load_result("rolling_validation.csv", ["origin"])
    comparison = load_result("model_comparison.csv").set_index("model")

    left, middle, right = st.columns(3, vertical_alignment="bottom")
    period = left.segmented_control("Period", ["Validation", "Test"], default="Validation", required=True)
    metric = middle.segmented_control("Error measure", ["MAE", "RMSE"], default="MAE", required=True)
    covid = right.toggle("Include COVID-19",
                         help="Affects validation only. Adds the 35 origins whose forecast months overlap January 2020 to December 2021. "
                              "They were left out when the model was selected.")
    used = rolling if covid else rolling[~rolling["covid_window"]]
    validation = used.groupby("model")[["MAE", "RMSE", "bias"]].mean()
    values = (validation[metric] if period == "Validation" else comparison[f"test_{metric}"]).sort_values()

    st.subheader(f"{period} {metric}, lower is better")
    fig = go.Figure(go.Bar(
        x=values, y=[MODELS[m] for m in values.index], orientation="h",
        marker_color=[BLUE if m == SELECTED else MUTED for m in values.index],
        text=[f"{v:,.0f}" for v in values], textposition="outside", cliponaxis=False,
        hovertemplate="%{y}: %{x:,.0f}<extra></extra>"))
    fig.update_xaxes(title=f"{metric} ({UNITS})", tickformat=",", range=[0, values.max() * 1.1])
    fig.update_yaxes(autorange="reversed")
    show(fig, None, 460, hovermode="closest", bargap=0.35)
    st.caption(f"Blue is the selected model, {MODELS[SELECTED]}. The validation lead is narrow. The team had also "
               "seen the test period in an earlier version of the project, so it is not fully independent.")

    st.subheader("Validation error at each forecast origin")
    chosen = st.multiselect("Models (up to 4)", list(MODELS), [SELECTED, "seasonal_naive"],
                            format_func=MODELS.get, max_selections=4)
    if chosen:
        by_origin = used.pivot(index="origin", columns="model", values=metric).asfreq("MS")
        fig = go.Figure([model_line(m, by_origin.index, by_origin[m]) for m in draw_order(chosen)])
        fig.update_xaxes(title="Forecast origin")
        show(fig, f"{metric} ({UNITS})", showlegend=True)
        if not covid:
            st.caption("The gap is where the COVID-19 windows are left out.")

    st.subheader("All scores")
    table = validation.join(comparison[["test_MAE", "test_RMSE", "test_bias"]]).sort_values("MAE")
    table.index = [MODELS[m] + (" (selected)" if m == SELECTED else "") for m in table.index]
    table.columns = ["Validation MAE", "Validation RMSE", "Validation bias", "Test MAE", "Test RMSE", "Test bias"]
    bias = ["Validation bias", "Test bias"]
    st.dataframe(table.style.format("{:,.0f}").format("{:+,.0f}", subset=bias), height="content")
    st.caption(f"In {UNITS}. Bias is forecast minus actual: a negative value means the forecast was too low.")


def try_page():
    series = load_series()
    st.title("Try a forecast")
    st.write("Pick a starting month. The models are fitted only on data up to that month, then forecast the next "
             "12 months, so you can see how they would have done.")
    origins = series.loc[fc.FIRST_ORIGIN:].index
    left, right = st.columns([1, 2])
    origin = left.selectbox("Last month of data used", origins[::-1], index=12, format_func=month_name)
    chosen = right.multiselect("Models (up to 4)", list(MODELS), [SELECTED, "seasonal_naive"],
                               format_func=MODELS.get, max_selections=4)
    if not chosen:
        st.info("Choose at least one model.")
        return

    forecasts = {m: live_forecast(m, origin) for m in chosen}
    actual = series.reindex(fc.target_months(origin)).dropna()

    history = fc.last_years(series.loc[:origin], 2)
    fig = go.Figure()
    fig.add_scatter(x=history.index, y=history, name="Data used (last 2 years)", mode="lines",
                    line=dict(color=MUTED, width=2))
    if len(actual):
        fig.add_scatter(x=actual.index, y=actual, name="What happened", mode="lines+markers",
                        line=dict(color=INK, width=2), marker_size=8)
    for m in draw_order(chosen):
        fig.add_trace(model_line(m, forecasts[m].index, forecasts[m]))
    show(fig, height=460)

    if len(actual):
        st.subheader("Errors")
        table = pd.DataFrame({MODELS[m]: fc.scores(actual, f) for m, f in forecasts.items()}).T.sort_values("MAE")
        st.dataframe(table.style.format("{:,.0f}").format("{:+,.0f}", subset=["Bias"]))
        st.caption(f"In {UNITS}, over {len(actual)} month{'s' if len(actual) > 1 else ''} with actual data. "
                   "One starting month is not enough to choose a model: see Compare the models for the averages.")
    else:
        st.info("This forecast starts at the end of the data, so there is nothing to score it against yet.")

    with st.expander("Monthly values"):
        table = pd.DataFrame({MODELS[m]: f for m, f in forecasts.items()})
        table.insert(0, "Actual", actual.reindex(table.index))
        table.index = table.index.strftime("%b %Y")
        st.dataframe(table.style.format("{:,.0f}", na_rep="–"))


def about_page():
    st.title("Method and limits")
    st.markdown(f"""
**Selected model.** {MODELS[SELECTED]}. Each forecast is the same month last year plus a fading share of the
latest year-on-year change.

**Data split**

| Part | Period | Months |
|---|---|---:|
| Train | January 1970 to September 2024 | 657 |
| Validation | October 2024 to September 2025 | 12 |
| Test | October 2025 to September 2026 | 12 |

**Selection.** Lowest mean MAE over the 194 rolling origins whose forecast months do not overlap January 2020 to
December 2021. The final forecast refits the selected model on all 681 months.

**Intervals.** The 80% and 95% intervals come from the model's own validation errors at each step ahead.

**Use it for** national capacity, maintenance and budget planning, and for timing work around the February low and
the July peak.

**Do not use it for** a specific road, state or vehicle type, or for congestion.

**It assumes** a similar seasonal pattern, no strong new growth or decline, and no major shock or data revision.

**Data source.** U.S. Federal Highway Administration, Vehicle Miles Traveled
[TRFVOLUSM227NFWA](https://fred.stlouisfed.org/series/TRFVOLUSM227NFWA), retrieved from FRED, Federal Reserve Bank
of St. Louis, accessed 23 December 2026.

TSA301 final project, M2, Group G07.
""")


st.navigation([
    st.Page(forecast_page, title="Forecast", icon=":material/trending_up:", default=True),
    st.Page(data_page, url_path="data", title="Explore the data", icon=":material/search:"),
    st.Page(models_page, url_path="models", title="Compare the models", icon=":material/bar_chart:"),
    st.Page(try_page, url_path="try", title="Try a forecast", icon=":material/play_circle:"),
    st.Page(about_page, url_path="method", title="Method and limits", icon=":material/info:"),
]).run()
