import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# 1. Connect to SQLite and load cleaned data
conn = sqlite3.connect("data/fda_recalls.db")
df = pd.read_sql_query("SELECT * FROM cleaned_recalls", conn)
conn.close()

print("--- SUMMARY METRICS ---")
print(f"Total Valid Recalls: {len(df):,}")
print(f"Date Range: {df['initiation_date_iso'].min()} to {df['initiation_date_iso'].max()}")
print(f"Records with Indexed NDC: {df['has_ndc'].mean()*100:.1f}%")
print(f"Median Reporting Lag: {df['reporting_lag_days'].median():.0f} days (Mean: {df['reporting_lag_days'].mean():.1f} days)\n")

print("--- RECALLS BY HAZARD CLASSIFICATION ---")
print(df["classification"].value_counts(), "\n")

print("--- RECALLS BY CLINICAL CATEGORY & CLASS ---")
cat_class = pd.crosstab(df["recall_category"], df["classification"])
print(cat_class, "\n")

# 2. Chart 1: Clinical Recall Categories by FDA Hazard Classification
plt.style.use("seaborn-v0_8-whitegrid")
fig, ax = plt.subplots(figsize=(10, 6))

# Order classes from most severe (Class I) to least severe (Class III)
class_order = [c for c in ["Class I", "Class II", "Class III"] if c in cat_class.columns]
cat_class = cat_class[class_order].loc[cat_class.sum(axis=1).sort_values(ascending=True).index]

colors = ["#d9534f", "#f0ad4e", "#5bc0de"]
cat_class.plot(kind="barh", stacked=True, color=colors[:len(class_order)], ax=ax, edgecolor="white")

ax.set_title("FDA Drug Recalls by Clinical Root Cause & Hazard Classification", fontsize=14, fontweight="bold", pad=15)
ax.set_xlabel("Number of Recalls", fontsize=11)
ax.set_ylabel("")
ax.legend(title="FDA Hazard Class", frameon=True, facecolor="white")
plt.tight_layout()
plt.savefig("recall_categories_by_class.png", dpi=300)
plt.close()

# 3. Chart 2: Median FDA Reporting Lag Over Time (Recent 10 Full Years)
recent_years = df[(df["initiation_year"] >= 2015) & (df["initiation_year"] <= 2025)]
lag_trend = recent_years.groupby("initiation_year")["reporting_lag_days"].agg(["median", "count"]).reset_index()

fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(lag_trend["initiation_year"], lag_trend["median"], marker="o", linewidth=2.5, color="#2b5c8f")

for _, row in lag_trend.iterrows():
    ax.annotate(f"{int(row['median'])}d", (row["initiation_year"], row["median"]),
                textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9, fontweight="bold")

ax.set_title("Median FDA Recall Reporting Lag (Initiation to Enforcement Report, 2015–2025)", fontsize=13, fontweight="bold", pad=15)
ax.set_xlabel("Recall Initiation Year", fontsize=11)
ax.set_ylabel("Median Reporting Lag (Days)", fontsize=11)
ax.set_xticks(lag_trend["initiation_year"])
ax.set_ylim(0, lag_trend["median"].max() * 1.2)
plt.tight_layout()
plt.savefig("reporting_lag_trend.png", dpi=300)
plt.close()

print("Charts saved: recall_categories_by_class.png and reporting_lag_trend.png")
