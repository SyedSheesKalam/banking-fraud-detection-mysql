"""
Exploratory Data Analysis (EDA) for Banking Fraud Dataset
Tools used: Pandas, NumPy, Matplotlib (no ML libraries — pure data analysis).
"""

import os
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DOCS_DIR = os.path.join(BASE_DIR, "docs")
os.makedirs(DOCS_DIR, exist_ok=True)

# 1. Load CSV files
customers = pd.read_csv(os.path.join(DATA_DIR, "customers.csv"))
merchants = pd.read_csv(os.path.join(DATA_DIR, "merchants.csv"))
txns = pd.read_csv(os.path.join(DATA_DIR, "transactions.csv"), parse_dates=["txn_date"])

# 2. Basic data quality checks
print("Null values in transactions:\n", txns.isnull().sum())
print("\nDuplicate txn_ids:", txns["txn_id"].duplicated().sum())

# 3. Merge tables (same as SQL JOIN)
df = txns.merge(customers[["customer_id", "full_name", "monthly_income"]], on="customer_id", how="left")
df = df.merge(merchants[["merchant_id", "category", "is_high_risk"]], on="merchant_id", how="left")

# 4. Basic NumPy summary stats
total_txns = len(df)
fraud_txns = int(df["is_fraud"].sum())
fraud_rate = round(100 * fraud_txns / total_txns, 2)
total_vol = float(np.sum(df["amount"]))
fraud_vol = float(np.sum(df.loc[df["is_fraud"] == 1, "amount"]))
fraud_vol_pct = round(100 * fraud_vol / total_vol, 2)

avg_normal = float(np.mean(df.loc[df["is_fraud"] == 0, "amount"]))
avg_fraud = float(np.mean(df.loc[df["is_fraud"] == 1, "amount"]))
median_normal = float(np.median(df.loc[df["is_fraud"] == 0, "amount"]))
median_fraud = float(np.median(df.loc[df["is_fraud"] == 1, "amount"]))

print("\n--- Summary Metrics ---")
print(f"Total Transactions: {total_txns}")
print(f"Fraud Transactions: {fraud_txns} ({fraud_rate}%)")
print(f"Total Volume: PKR {total_vol:,.2f}")
print(f"Fraud Volume: PKR {fraud_vol:,.2f} ({fraud_vol_pct}% of total value)")
print(f"Avg Amount (Normal vs Fraud): PKR {avg_normal:,.2f} vs PKR {avg_fraud:,.2f}")
print(f"Median Amount (Normal vs Fraud): PKR {median_normal:,.2f} vs PKR {median_fraud:,.2f}")

# 5. Breakdown by channel
by_channel = (
    df.groupby("channel")
      .agg(total_txns=("txn_id", "count"), fraud_txns=("is_fraud", "sum"))
      .assign(fraud_rate_pct=lambda x: np.round(100 * x["fraud_txns"] / x["total_txns"], 2))
      .sort_values("fraud_rate_pct", ascending=False)
)
print("\nFraud Rate by Channel:\n", by_channel)

# 6. Breakdown by city
by_city = (
    df.groupby("city")
      .agg(total_txns=("txn_id", "count"), fraud_txns=("is_fraud", "sum"))
      .assign(fraud_rate_pct=lambda x: np.round(100 * x["fraud_txns"] / x["total_txns"], 2))
      .sort_values("fraud_txns", ascending=False)
)
print("\nFraud Count by City:\n", by_city)

# Export verified stats for README
stats = {
    "customers": len(customers),
    "merchants": len(merchants),
    "total_txns": total_txns,
    "fraud_txns": fraud_txns,
    "fraud_rate_pct": fraud_rate,
    "total_vol_pkr": round(total_vol, 2),
    "fraud_vol_pkr": round(fraud_vol, 2),
    "fraud_vol_pct": fraud_vol_pct,
    "avg_normal_pkr": round(avg_normal, 2),
    "avg_fraud_pkr": round(avg_fraud, 2),
    "median_normal_pkr": round(median_normal, 2),
    "median_fraud_pkr": round(median_fraud, 2),
    "by_channel": by_channel.reset_index().to_dict(orient="records"),
}
with open(os.path.join(DOCS_DIR, "stats.json"), "w", encoding="utf-8") as f:
    json.dump(stats, f, indent=2)

# 7. Clean 2-panel chart (Matplotlib)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=160)
fig.patch.set_facecolor("#FFFFFF")

# Left: Fraud rate by payment channel
ch_sorted = by_channel.sort_values("fraud_rate_pct")
bars = ax1.barh(ch_sorted.index, ch_sorted["fraud_rate_pct"], color="#1D4ED8", height=0.58)
ax1.set_title("Fraud Rate (%) by Payment Channel", fontsize=11, fontweight="bold", loc="left", pad=10)
ax1.set_xlabel("Fraud Rate (%)", fontsize=9)
ax1.set_xlim(0, max(ch_sorted["fraud_rate_pct"]) + 5)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)
ax1.grid(axis="x", linestyle="--", alpha=0.4)
for b, val in zip(bars, ch_sorted["fraud_rate_pct"]):
    ax1.text(val + 0.4, b.get_y() + b.get_height() / 2, f"{val:.1f}%", va="center", fontsize=8.5, fontweight="bold")

# Right: Average transaction amount (Normal vs Fraud)
cats = ["Normal", "Fraud"]
avgs = [avg_normal / 1000, avg_fraud / 1000]
b2 = ax2.bar(cats, avgs, color=["#94A3B8", "#DC2626"], width=0.52)
ax2.set_title("Average Transaction Amount (PKR Thousands)", fontsize=11, fontweight="bold", loc="left", pad=10)
ax2.set_ylabel("PKR (000s)", fontsize=9)
ax2.set_ylim(0, max(avgs) * 1.25)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.grid(axis="y", linestyle="--", alpha=0.4)
for b, val in zip(b2, avgs):
    ax2.text(b.get_x() + b.get_width() / 2, val + 3, f"{val:,.1f}k", ha="center", fontsize=9, fontweight="bold")

fig.suptitle(
    f"Banking Fraud EDA  |  {total_txns} Transactions ({fraud_txns} Fraud, {fraud_rate}% Rate)",
    fontsize=12, fontweight="bold", y=0.98
)
plt.tight_layout(rect=[0, 0.02, 1, 0.92])
fig.savefig(os.path.join(DOCS_DIR, "fraud_summary.png"), dpi=160)
plt.close(fig)
print("\nChart saved to docs/fraud_summary.png")
