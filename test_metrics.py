"""Run with python -m unittest -v from this directory."""
import math
import unittest

import pandas as pd

from metrics import (
    calculate_cagr,
    calculate_drawdown,
    calculate_sharpe,
    calculate_volatility,
    fixed_weight_volatility,
)


class TestPortfolioMetrics(unittest.TestCase):
    def test_cagr_uses_calendar_time(self):
        # Exactly 1,461 days. Four years of 10% growth turn 100 into 146.41.
        dates = pd.to_datetime(["2020-01-01", "2024-01-01"])
        values = pd.Series([100.0, 146.41], index=dates)
        self.assertAlmostEqual(calculate_cagr(values), 0.10)

    def test_volatility_uses_sample_standard_deviation(self):
        # A mean of zero and a sample standard deviation of 1% per day.
        returns = pd.Series([-0.01, 0.0, 0.01])
        self.assertAlmostEqual(calculate_volatility(returns), 0.01 * math.sqrt(252))

    def test_sharpe_deducts_daily_risk_free_rate(self):
        # Daily mean 0.2%, daily risk-free rate 0.1%, sample volatility 1%.
        returns = pd.Series([-0.008, 0.002, 0.012])
        annual_rate = 1.001**252 - 1
        self.assertAlmostEqual(calculate_sharpe(returns, annual_rate), 0.1 * math.sqrt(252))

    def test_drawdown_resets_at_a_new_peak(self):
        values = pd.Series([100, 120, 90, 125, 100])
        drawdown, worst = calculate_drawdown(values)
        self.assertEqual(drawdown.round(8).tolist(), [0.0, 0.0, -0.25, 0.0, -0.20])
        self.assertAlmostEqual(worst, -0.25)

    def test_rising_series_has_no_drawdown(self):
        drawdown, worst = calculate_drawdown(pd.Series([100, 105, 110]))
        self.assertTrue(drawdown.eq(0).all())
        self.assertEqual(worst, 0)

    def test_fixed_weights_match_both_ways(self):
        # Reversed ticker order checks that pandas uses labels. The second
        # row has incomplete prices so both methods must omit that date.
        returns = pd.DataFrame({
            "Equities": [0.02, 0.6, -0.02, 0.0],
            "Bonds": [-0.005, None, 0.005, 0.0],
        })
        weights = pd.Series({"Bonds": 0.4, "Equities": 0.6})
        model, realised = fixed_weight_volatility(returns, weights)
        # Portfolio daily returns are +1%, -1% and 0%.
        self.assertAlmostEqual(model, 0.01 * math.sqrt(252))
        self.assertAlmostEqual(model, realised)


if __name__ == "__main__":
    unittest.main()
