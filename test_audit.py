"""Checks against the saved run and a deliberately altered copy."""
import unittest

from audit import (
    check_dashboard,
    read_history,
    volatility_from_assets,
)
from metrics import calculate_volatility


class TestWorkbookSnapshot(unittest.TestCase):
    def test_all_dashboard_columns(self):
        levels = read_history()
        self.assertEqual(levels.shape, (2486, 6))
        self.assertEqual(check_dashboard(levels).shape, (5, 8))

    def test_daily_portfolio_matches_covariance(self):
        returns = read_history()["Daily"].pct_change(fill_method=None).dropna()
        self.assertAlmostEqual(volatility_from_assets(), calculate_volatility(returns))

    def test_changed_final_value_is_detected(self):
        levels = read_history()
        levels.loc[levels.index[-1], "Quarterly"] += 1
        with self.assertRaises(AssertionError):
            check_dashboard(levels)


if __name__ == "__main__":
    unittest.main()
