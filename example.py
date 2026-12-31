"""Small, offline illustration of PortfolioLab's fixed-weight risk check."""
import pandas as pd

from metrics import fixed_weight_volatility


def main():
    # Synthetic returns in decimal units. Each row is one trading day.
    returns = pd.DataFrame({
        "Equities": [0.010, -0.020, 0.015, 0.005, -0.010],
        "Bonds": [-0.003, 0.004, -0.001, 0.002, 0.003],
    })
    weights = pd.Series({"Equities": 0.60, "Bonds": 0.40})
    model, realised = fixed_weight_volatility(returns, weights)
    print(f"Covariance calculation:   {model:.4%}")
    print(f"Fixed-weight return risk: {realised:.4%}")
    print(f"Absolute difference:      {abs(model - realised):.3g}")


if __name__ == "__main__":
    main()
