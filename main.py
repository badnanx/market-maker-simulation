import numpy as np
import time
import matplotlib

matplotlib.use('TkAgg')
import matplotlib.pyplot as plt


def run_market_simulation(risk_aversion_param, volatility_param):
    """
    Simulates a market where a price moves randomly.
    """
    true_price = 100.00  # Start the price at $100.00

    inventory, cash, pnl = 0, 0.0, 0.0
    price_history, pnl_history, inventory_history = [], [], []

    # We'll run the simulation for 1000 steps (or "ticks")
    for _ in range(1000):
        # The price will move up or down by 1 cent with equal probability
        random_move = np.random.choice([-volatility_param, volatility_param])
        true_price += random_move

        # "Smart" market maker sets bid and ask prices based on inventory
        inventory_adjustment = inventory * risk_aversion_param
        bid_price = true_price - 0.01 - inventory_adjustment
        ask_price = true_price + 0.01 - inventory_adjustment
        
        base_trade_prob = 0.5
        trade_sensitivity = 1.0

        buyer_edge = true_price - ask_price
        seller_edge = bid_price - true_price

        buy_prob = base_trade_prob + (buyer_edge * trade_sensitivity)
        sell_prob = base_trade_prob + (seller_edge * trade_sensitivity)

        final_buy_prob = np.clip(buy_prob, 0.0, 1.0)
        final_sell_prob = np.clip(sell_prob, 0.0, 1.0)

        # Check if a buyer arrives
        if np.random.rand() < final_buy_prob:
            inventory -= 1
            cash += ask_price

        # Check if a seller arrives
        if np.random.rand() < final_sell_prob:
            inventory += 1
            cash -= bid_price

        pnl = cash + (inventory * true_price)

        price_history.append(true_price)
        pnl_history.append(pnl)
        inventory_history.append(inventory)

    # Calculate performance metrics
    final_pnl = pnl_history[-1]
    inventory_std_dev = np.std(inventory_history)
    
    return final_pnl, inventory_std_dev

if __name__ == "__main__":    
    np.random.seed(42)     
 
    volatilities_to_test = [0.01, 0.05] # 0.01 = Calm Market, 0.05 = Stormy Market
    strategies_to_test = [0.0, 0.01, 0.1, .5] # 0.0 = Dumb, 0.1+ = Smart
    
    num_simulations = 500 # Runs per combination

    print(f"--- Running 2-Variable Monte Carlo Experiment ---")
    
    # Outer loop: Iterate through each market type
    for vol_param in volatilities_to_test:
        
        print(f"\n=================================================")
        print(f"TESTING MARKET: Volatility = {vol_param}")
        print(f"=================================================")
        
        # Inner loop: Iterate through each strategy in this market
        for strategy_param in strategies_to_test:          
            all_pnls = []
            all_inventory_stds = []

            for _ in range(num_simulations):
                pnl, std_dev = run_market_simulation(
                    risk_aversion_param=strategy_param, 
                    volatility_param=vol_param
                )                
                all_pnls.append(pnl)
                all_inventory_stds.append(std_dev)

            average_pnl = np.mean(all_pnls)
            average_std_dev = np.mean(all_inventory_stds)

            # Calculate Sharpe Ratio, handling the case where risk is zero
            if average_std_dev > 0:
                simple_sharpe_ratio = average_pnl / average_std_dev
            else:
                simple_sharpe_ratio = np.inf  # Infinite Sharpe if no risk

            print(f"\n--- Strategy (Risk Param = {strategy_param}) ---")
            print(f"    Average Final PnL: ${average_pnl:.2f}")
            print(f"    Average Inventory Std Dev: {average_std_dev:.2f} units")
            print(f"    Simple Sharpe Ratio: {simple_sharpe_ratio:.2f}")

    print(f"\n--- Experiment Complete ---\n")