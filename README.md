# PortfolioLab

**How often should investors rebalance?** I built PortfolioLab to compare five rebalancing rules for the same ETF portfolio. Excel handles the inputs and interactive charts. Python models the portfolio and measures risk, return and turnover.

[Read the two-page case study](PortfolioLab.pdf) · [Enlarge the dashboard](dashboard.png) · [Inspect the calculations](metrics.py) · [Run the checks](#run-the-checks)

Backtest assumptions
- Investment period: 9 January 2017 – 27 November 2026
- Initial investment: $100,000
- Portfolio: 60% US equities, 25% US bonds, 15% gold
- Benchmark: 60% US equities, 40% US bonds
- Transaction costs: 0 bps

## What the backtest showed

Starting with $100,000, buy and hold finished **$13,463 ahead of quarterly rebalancing**. The equity allocation grew from 60% to 75.06%. The extra return came with a larger peak-to-trough loss.

| Strategy | Final value | CAGR | Annualised volatility | Max drawdown | Annual turnover |
|:--|--:|--:|--:|--:|--:|
| Buy and hold | $299,279 | 11.73% | 13.04% | −23.02% | 0.00% |
| Daily | $286,336 | 11.23% | 11.88% | −21.95% | 52.76% |
| Monthly | $282,968 | 11.10% | 11.73% | −21.74% | 11.47% |
| Quarterly | $285,816 | 11.21% | 11.70% | −21.32% | 7.26% |
| Annual | $283,336 | 11.12% | 11.64% | −21.32% | 3.35% |
| Benchmark | $271,793 | 10.65% | 13.10% | −23.18% | 0.00% |

Daily rebalancing finished $519 ahead of quarterly rebalancing, with more than seven times the turnover. This run assumed zero trading costs. The relatively small performance advantage of daily rebalancing, combined with significantly higher turnover, highlights the importance of transaction costs when determining an appropriate rebalancing frequency.

![Excel dashboard comparing five strategies across cumulative performance, drawdowns, excess return and risk versus return](dashboard.png)

## How the model works

1. The analyst sets the dates, capital, ETF weights, benchmark and costs in Excel. A VBA button starts Python.
2. Python validates the weights, downloads adjusted prices through yfinance and checks the benchmark against the portfolio dates.
3. The model tracks each holding daily in pandas. Weights drift between rebalances. On a scheduled rebalance it calculates the trades, deducts costs and restores the target weights.
4. The openpyxl export creates the dashboard and supporting tables. Selecting a strategy updates four Excel charts.

The example covers **9 January 2017 to 27 November 2026** in US dollars. The portfolio started with 60% SPY, 25% AGG and 15% IAU. The buy-and-hold benchmark started with 60% SPY and 40% AGG. This is a historical simulation based on adjusted Yahoo Finance prices. Taxes and market impact are outside the model.

## Run the checks

This repository contains a standalone Python review of one saved run. The original Excel workbooks, VBA and full backtesting application are separate. The example uses simulated portfolio values and aggregate risk statistics exported from the workbook. It runs without Excel or a live market data connection once pandas is installed.

Tested with Python 3.12 and pandas 2.2.3. From the repository folder, use a Python environment and run the following commands.

```sh
python -m pip install -r requirements.txt
python audit.py
python -m unittest -v
```

- [audit.py](audit.py) recalculates eight metrics for each strategy from 2,486 daily valuations. It compares all 40 results with the saved dashboard. The checks use an absolute tolerance of 0.0000001 in each column’s units.
- [metrics.py](metrics.py) contains selected calculations adapted from PortfolioLab. [example.py](example.py) illustrates fixed-weight volatility using five synthetic trading days.
- [test_metrics.py](test_metrics.py) checks the calculations against small examples with known answers. [test_audit.py](test_audit.py) checks the saved results and confirms that a $1 change to the quarterly strategy’s final value triggers a failure.

The daily strategy gives a useful cross-check. The initial ETF weights, asset volatilities and correlation matrix imply **11.8792% annualised volatility**. The annualised standard deviation of daily returns for the daily rebalanced portfolio produces the same result. The buy-and-hold portfolio allows weights to drift, so its volatility can differ.

### Data and conventions

| File | Contents |
|:--|:--|
| [portfolio_values.csv](portfolio_values.csv) | Daily simulated portfolio and benchmark values in USD |
| [dashboard.csv](dashboard.csv) | Eight reference metrics for each of the five strategies |
| [asset_risk.csv](asset_risk.csv) | Initial weights, annualised ETF volatilities and correlations |

CAGR uses elapsed calendar days divided by 365.25. Volatility and tracking error use sample standard deviations and 252 trading days per year. The Sharpe ratio assumes a zero risk-free rate in this run. Annualised excess return is the difference in CAGRs, in percentage points. The information ratio uses annualised arithmetic mean active return divided by tracking error.

The checks cover the calculation of metrics from saved values. They do not independently verify the original price feed, trade execution or VBA integration.

**Tigran Khanamiryan** · Independent investment analytics project
