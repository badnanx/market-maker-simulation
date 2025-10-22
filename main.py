import numpy as np
import time
import matplotlib

matplotlib.use('TkAgg')
import matplotlib.pyplot as plt


def run_market_simulation():
    """
    Simulates a market where a price moves randomly.
    """
    true_price = 100.00  # Start the price at $100.00
    print("--- Market Simulation Started ---")

    inventory, cash, pnl = 0, 0.0, 0.0
    price_history, pnl_history, inventory_history = [], [], []

    # We'll run the simulation for 1000 steps (or "ticks")
    for _ in range(1000):
        # The price will move up or down by 1 cent with equal probability
        random_move = np.random.choice([-0.01, 0.01])
        true_price += random_move
        bid_price = true_price - 0.01  # Bid price is 1 cent lower than true price
        ask_price = true_price + 0.01  # Ask price is 1 cent higher than true price

        possible_events = ["BUYER_ARRIVES", "SELLER_ARRIVES", "NO_EVENT"]
        event = np.random.choice(possible_events)#, p=[0.4, 0.4, 0.2]

        if event == "BUYER_ARRIVES" and inventory > 0:
            inventory -= 1
            cash += ask_price
        elif event == "SELLER_ARRIVES":
            inventory += 1
            cash -= bid_price
        # If NO_EVENT, do nothing

        pnl = cash + (inventory * true_price)

        price_history.append(true_price)
        pnl_history.append(pnl)
        inventory_history.append(inventory)

        print(f"Price: ${true_price:.2f} | Bid: ${bid_price:.2f} | Ask: ${ask_price:.2f} | Event: {event} | Inventory: {inventory} | Cash: {cash} | PnL: ${pnl:.2f}")
        
        # Pause for a brief moment to make the simulation watchable
        #time.sleep(0.05)

    print("--- Market Simulation Ended ---")

    # Creating plots
    x_axis = list(range(1000))
    plt.figure(figsize=(15, 10))
    plt.subplot(3, 1, 1)
    plt.plot(x_axis, price_history, label='Price', color='blue')
    plt.title('Price Over Time')
    plt.xlabel('Time')
    plt.ylabel('Price ($)')
    plt.grid()
    plt.legend()
    plt.subplot(3, 1, 2)
    plt.plot(x_axis, pnl_history, label='PnL', color='green')
    plt.title('PnL Over Time')
    plt.xlabel('Time')
    plt.ylabel('PnL ($)')
    plt.grid()
    plt.legend()
    plt.subplot(3, 1, 3)
    plt.plot(x_axis, inventory_history, label='Inventory', color='red')
    plt.title('Inventory Over Time')
    plt.xlabel('Time')
    plt.ylabel('Inventory (units)')
    plt.grid()
    plt.legend()
    plt.tight_layout()
    plt.show()    


# This is a standard Python convention to run the main function
if __name__ == "__main__":
    run_market_simulation()