"""Selected PortfolioLab calculations for a single portfolio.

Use a positive, dated Series of portfolio values in chronological order.
Returns and the annual risk-free rate are decimals, so 0.04 represents 4%.
The calling code must supply enough observations and non-zero volatility
for the Sharpe ratio. The repository tests use small, deterministic inputs.
"""


def calculate_cagr(values):
    """Compound annual growth over the elapsed calendar period."""
    initial_value = values.iloc[0]
    final_value = values.iloc[-1]
    days = (values.index[-1] - values.index[0]).days
    years = days / 365.25
    cagr = (final_value / initial_value) ** (1 / years) - 1
    return cagr


def calculate_volatility(daily_returns):
    """Annualise the sample standard deviation of trading-day returns."""
    daily_volatility = daily_returns.std()
    annualised_volatility = daily_volatility * (252 ** 0.5)
    return annualised_volatility


def calculate_sharpe(daily_returns, risk_free_rate=0):
    """Annualised Sharpe ratio with a constant effective annual risk-free rate."""
    average_daily_return = daily_returns.mean()
    daily_volatility = daily_returns.std()
    daily_risk_free_rate = (1 + risk_free_rate) ** (1 / 252) - 1
    sharpe_ratio = (
        (average_daily_return - daily_risk_free_rate)
        / daily_volatility
    ) * (252 ** 0.5)
    return sharpe_ratio


def calculate_drawdown(values):
    """Return the daily drawdown series and its most negative observation."""
    running_peak = values.cummax()
    drawdown = (values / running_peak) - 1
    max_drawdown = drawdown.min()
    return drawdown, max_drawdown


def fixed_weight_volatility(returns, weights):
    """Compare two routes to annualised risk for the same daily target weights.

    The DataFrame columns and Series index must contain the same tickers.
    Use the same observations for both routes, including when dates are missing.
    """
    aligned = returns.dropna()
    covariance_matrix = aligned.cov() * 252
    portfolio_variance = weights.dot(covariance_matrix.dot(weights))
    model_volatility = portfolio_variance ** 0.5

    constant_weight_returns = aligned.dot(weights)
    realised_volatility = calculate_volatility(constant_weight_returns)
    return model_volatility, realised_volatility
