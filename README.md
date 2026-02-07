# Market Maker Simulation

A Python-based Monte Carlo simulation of a simple quantitative market-making strategy, built to study the tradeoff between profitability and inventory risk.

## Overview

The model simulates a single asset whose true price follows a random walk. A market maker continuously posts bid and ask quotes around a reservation price that is dynamically adjusted based on current inventory. Order arrivals are stochastic and depend on how attractive the quoted prices are relative to the true market price.

The goal is to evaluate how inventory aversion affects:
- Profit and loss (PnL)
- Inventory volatility (risk)
- Risk-adjusted performance

## Model Details

- **Price dynamics:** discrete random walk
- **Quoting strategy:** symmetric spread around a reservation price
- **Inventory control:** reservation price shifts linearly with inventory  
- **Order arrivals:** probabilistic, increasing as quotes move closer to the true price
- **Evaluation:** Monte Carlo simulation over multiple market regimes

The key strategy parameter is `inv_k`, which controls how aggressively the market maker pushes inventory back toward zero.

## Experiments

We run a grid of simulations across:
- Two market regimes (low and high volatility)
- Multiple inventory aversion levels (`inv_k`)
- 500 Monte Carlo runs per configuration

For each configuration, we measure:
- Mean final PnL
- Standard deviation of final PnL
- Mean inventory volatility
- A Sharpe-like metric (mean PnL / std PnL)

## Results

### Risk-adjusted performance
![Sharpe-like vs inv_k](figs/combined_sharpe.png)

### Mean profitability
![Mean PnL vs inv_k](figs/combined_meanpnl.png)

Across both market regimes, moderate inventory aversion (`inv_k ≈ 0.005–0.01`) significantly reduces inventory risk while maintaining positive average PnL, resulting in the strongest risk-adjusted performance. Very low `inv_k` leads to excessive inventory volatility, while very high `inv_k` suppresses trading and profitability.

## How to Run

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

python main.py
python plot_combined.py
