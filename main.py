import csv
import numpy as np
from dataclasses import dataclass
from concurrent.futures import ProcessPoolExecutor, as_completed


@dataclass(frozen=True)
class SimParams:
    n_steps: int = 1000
    start_price: float = 100.0
    step_size: float = 0.01

    half_spread: float = 0.01
    inv_k: float = 0.01          # inventory penalty (reservation price shift)

    base_arrival: float = 0.35   # baseline per-tick chance of an arrival
    alpha: float = 60.0          # sensitivity of arrivals to quote distance from mid

    one_event_per_tick: bool = True


def sigmoid(x: float) -> float:
    return 1.0 / (1.0 + np.exp(-x))


def run_one(params: SimParams, seed: int) -> tuple[float, float]:
    rng = np.random.default_rng(seed)

    mid = params.start_price
    inv = 0
    cash = 0.0

    inv_hist = np.empty(params.n_steps, dtype=np.int32)

    for t in range(params.n_steps):
        mid += rng.choice([-params.step_size, params.step_size])

        # reservation price: shift center against inventory
        # long inventory => lower reservation price (encourage sells, discourage buys)
        r = mid - params.inv_k * inv

        bid = r - params.half_spread
        ask = r + params.half_spread

        # arrivals increase when quotes are closer to the true mid
        # distance from mid is what matters (not the sign)
        d_buy = ask - mid   # how "expensive" your ask is vs mid
        d_sell = mid - bid  # how "cheap" your bid is vs mid

        p_buy = params.base_arrival * sigmoid(-params.alpha * d_buy)
        p_sell = params.base_arrival * sigmoid(-params.alpha * d_sell)

        p_buy = float(np.clip(p_buy, 0.0, 1.0))
        p_sell = float(np.clip(p_sell, 0.0, 1.0))

        if params.one_event_per_tick:
            u = rng.random()
            if u < p_buy:
                inv -= 1
                cash += ask
            elif u < p_buy + p_sell:
                inv += 1
                cash -= bid
        else:
            if rng.random() < p_buy:
                inv -= 1
                cash += ask
            if rng.random() < p_sell:
                inv += 1
                cash -= bid

        inv_hist[t] = inv

    final_pnl = cash + inv * mid
    inv_std = float(np.std(inv_hist))
    return float(final_pnl), inv_std


def run_grid(step_sizes, inv_ks, num_sims, base_seed=12345, max_workers=4):
    print("--- Running Monte Carlo Experiment (Parallel) ---")

    # Open CSV for the whole experiment so writer stays valid
    with open("results.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "step_size",
            "inv_k",
            "mean_pnl",
            "std_pnl",
            "se_pnl",
            "mean_inv_std",
            "sharpe_like"
        ])

        for step_size in step_sizes:
            print("\n=================================================")
            print(f"MARKET: step_size = {step_size}")
            print("=================================================")

            for inv_k in inv_ks:
                params = SimParams(step_size=step_size, inv_k=inv_k)

                pnls = np.empty(num_sims, dtype=np.float64)
                inv_stds = np.empty(num_sims, dtype=np.float64)

                ss = int(round(step_size * 10000))
                ik = int(round(inv_k * 100000))
                seeds = [base_seed + 1_000_000 * ss + 10_000 * ik + i for i in range(num_sims)]

                with ProcessPoolExecutor(max_workers=max_workers) as ex:
                    fut_to_i = {ex.submit(run_one, params, seeds[i]): i for i in range(num_sims)}
                    for fut in as_completed(fut_to_i):
                        i = fut_to_i[fut]
                        pnl, inv_std = fut.result()
                        pnls[i] = pnl
                        inv_stds[i] = inv_std

                mean_pnl = float(np.mean(pnls))
                std_pnl = float(np.std(pnls))
                mean_inv_std = float(np.mean(inv_stds))
                sharpe_like = mean_pnl / std_pnl if std_pnl > 1e-12 else float("inf")
                se_pnl = std_pnl / (num_sims ** 0.5)

                print(f"\n--- Strategy (inv_k = {inv_k}) ---")
                print(f"    Mean Final PnL: ${mean_pnl:.2f} ± {se_pnl:.2f} (SE)")
                print(f"    Std Final PnL:  ${std_pnl:.2f}")
                print(f"    Mean Inv Std:   {mean_inv_std:.2f} units")
                print(f"    Sharpe-like:    {sharpe_like:.2f}")

                writer.writerow([
                    step_size,
                    inv_k,
                    mean_pnl,
                    std_pnl,
                    se_pnl,
                    mean_inv_std,
                    sharpe_like
                ])
                f.flush()

    print("\n--- Done ---\n")


if __name__ == "__main__":
    step_sizes_to_test = [0.01, 0.05]
    inv_ks_to_test = [0.0, 0.001, 0.005, 0.01, 0.02]
    num_simulations = 500

    run_grid(
        step_sizes=step_sizes_to_test,
        inv_ks=inv_ks_to_test,
        num_sims=num_simulations,
        max_workers=4,
    )
