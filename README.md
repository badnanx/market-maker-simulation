# Market Maker Simulation

This is a Python-based simulation, built in preparation for the Jane Street "IN FOCUS" program, that models the behavior of a quantitative market maker.

## Core Concepts

This project scientifically tests and validates a "smart" market-making strategy against a "dumb" baseline, exploring key concepts in quantitative finance:

* **Market Simulation:** The `true_price` of an asset is modeled as a random walk with variable volatility.
* **"Smart" Event Logic:** Unlike a simple random choice, the probability of a buyer or seller arriving is dynamically calculated based on how "good" the market maker's price is compared to the `true_price`.
* **Risk Management (Inventory Skew):** The "smart" strategy's pricing dynamically changes based on its current inventory, skewing prices to manage risk and avoid holding a large position.

## How It Works: A Monte Carlo Laboratory

The simulation is built as a 2-variable Monte Carlo laboratory that tests a matrix of strategies and market conditions.

It runs each `(strategy, volatility)` pair 500 times and compares their performance based on three key metrics:
1.  **Average PnL:** The average profit or loss.
2.  **Average Inventory Std Dev:** The average risk (inventory volatility).
3.  **Simple Sharpe Ratio:** The final risk-adjusted return (PnL / Risk).

This allows for a scientific, unbiased comparison to find the optimal strategy.

## How to Run

1.  Clone the repository.
2.  `source venv/bin/activate`
3.  `python3 main.py`

## Results

The Monte Carlo simulation consistently shows that a moderate risk-aversion parameter (e.g., 0.01) achieves the highest Sharpe Ratio, effectively balancing profitability and risk management, especially in higher volatility markets. Very aggressive risk aversion (e.g., 0.5) minimizes risk but destroys profitability.