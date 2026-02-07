# plot_combined.py
import csv
import matplotlib.pyplot as plt

# Read results.csv into a dict: {step_size: list of rows}
data = {}
with open("results.csv", newline="") as f:
    reader = csv.DictReader(f)
    for r in reader:
        s = float(r["step_size"])
        data.setdefault(s, []).append({
            "inv_k": float(r["inv_k"]),
            "mean_pnl": float(r["mean_pnl"]),
            "sharpe_like": float(r["sharpe_like"])
        })

# Sort each group's rows by inv_k
for s in data:
    data[s].sort(key=lambda x: x["inv_k"])

# Consistent markers / linestyles for readability
styles = [( "-", "o"), ("--", "s"), (":", "^"), ("-.", "d")]

# --- Combined Sharpe-like plot ---
plt.figure(figsize=(8, 5))
for i, (step_size, rows) in enumerate(sorted(data.items())):
    inv_k = [r["inv_k"] for r in rows]
    sharpe = [r["sharpe_like"] for r in rows]
    ls, marker = styles[i % len(styles)]
    plt.plot(inv_k, sharpe, label=f"step={step_size}", linestyle=ls, marker=marker)

plt.xlabel("inv_k")
plt.ylabel("Sharpe-like (mean PnL / std PnL)")
plt.title("Sharpe-like vs inv_k (both markets)")
plt.grid(True)
plt.legend()
plt.tight_layout()
sharpe_file = "combined_sharpe.png"
plt.savefig(sharpe_file)
plt.close()
print(f"Saved {sharpe_file}")

# --- Combined Mean Final PnL plot ---
plt.figure(figsize=(8, 5))
for i, (step_size, rows) in enumerate(sorted(data.items())):
    inv_k = [r["inv_k"] for r in rows]
    mean_pnl = [r["mean_pnl"] for r in rows]
    ls, marker = styles[i % len(styles)]
    plt.plot(inv_k, mean_pnl, label=f"step={step_size}", linestyle=ls, marker=marker)

plt.xlabel("inv_k")
plt.ylabel("Mean Final PnL ($)")
plt.title("Mean Final PnL vs inv_k (both markets)")
plt.grid(True)
plt.legend()
plt.tight_layout()
mean_file = "combined_meanpnl.png"
plt.savefig(mean_file)
plt.close()
print(f"Saved {mean_file}")
