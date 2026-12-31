"""Recalculate the saved PortfolioLab run without Excel or a price feed."""
from pathlib import Path

import pandas as pd

from metrics import (
    calculate_cagr,
    calculate_drawdown,
    calculate_sharpe,
    calculate_volatility,
)

DATA = Path(__file__).resolve().parent / "data"
TRADING_DAYS = 252
TOLERANCE = 1e-7  # absolute, in each dashboard column's displayed units


def read_history():
    """Read simulated end-of-day levels for the five strategies and benchmark."""
    levels = pd.read_csv(DATA / "portfolio_values.csv", index_col="Date", parse_dates=True)
    if not isinstance(levels.index, pd.DatetimeIndex) or levels.index.hasnans:
        raise ValueError("Expected valid trading dates.")
    if levels.index.has_duplicates or not levels.index.is_monotonic_increasing:
        raise ValueError("Expected one observation per date, in increasing order.")
    if levels.isna().any().any() or (levels <= 0).any().any():
        raise ValueError("Every portfolio and benchmark level must be positive.")
    return levels


def calculate_dashboard(levels):
    """Calculate the eight numeric columns using the example's 0% risk-free rate."""
    returns = levels.pct_change(fill_method=None).iloc[1:]
    benchmark_cagr = calculate_cagr(levels["Benchmark"])
    rows = {}
    for strategy in levels.columns.drop("Benchmark"):
        values = levels[strategy]
        daily = returns[strategy]
        active = daily - returns["Benchmark"]
        cagr = calculate_cagr(values)
        _, worst = calculate_drawdown(values)
        tracking_error = calculate_volatility(active)
        # The information ratio uses arithmetic active returns. Excess return
        # on the dashboard is the difference between the two compound rates.
        rows[strategy] = {
            "Final Value ($)": values.iloc[-1],
            "CAGR (%)": cagr * 100,
            "Volatility (%)": calculate_volatility(daily) * 100,
            "Sharpe": calculate_sharpe(daily),
            "Max Drawdown (%)": worst * 100,
            "Excess Return (pp, Annualised)": (cagr - benchmark_cagr) * 100,
            "Tracking Error (%)": tracking_error * 100,
            "Information Ratio": active.mean() * TRADING_DAYS / tracking_error,
        }
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("Strategy")


def volatility_from_assets():
    """Compute sqrt(w' Σ w) using annual volatilities and ETF correlations."""
    assets = pd.read_csv(DATA / "asset_risk.csv", index_col="ETF")
    weights = assets.pop("Target weight (%)") / 100
    vol = assets.pop("Annual volatility (%)") / 100
    correlations = assets.loc[weights.index, weights.index]
    covariance = correlations.mul(vol, axis="rows").mul(vol, axis="columns")
    return weights.dot(covariance.dot(weights)) ** 0.5


def check_dashboard(levels):
    expected = pd.read_csv(DATA / "dashboard.csv", index_col="Strategy")
    actual = calculate_dashboard(levels)
    pd.testing.assert_frame_equal(actual, expected, atol=TOLERANCE, rtol=0)
    return actual


def main():
    levels = read_history()
    actual = check_dashboard(levels)
    print(actual.round(4).to_string())
    print(f"\n{len(levels):,} dates. All {actual.size} dashboard values agree.")
    implied = volatility_from_assets()
    observed = actual.loc["Daily", "Volatility (%)"] / 100
    if abs(implied - observed) > TOLERANCE:
        raise AssertionError("Daily portfolio volatility failed the covariance check.")
    print(f"Volatility from asset covariance: {implied:.4%}")
    print(f"Volatility from daily returns:   {observed:.4%}")


if __name__ == "__main__":
    main()
