"""
correlation_charts.py
---------------------
Generates all correlation charts for the Data Correlation section.
Output → output/corr/
Charts:
  1. Full heatmap (all numeric columns)
  2. Scatter plots: each numeric feature vs cnt (target)
  3. Pairplot grid (temp, hum, windspeed, casual, registered, cnt)
  4. Bar chart: correlation coefficients ranked vs cnt
"""
import os, warnings
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({"figure.dpi": 130})

ROOT   = os.path.dirname(__file__)
OUTDIR = os.path.join(ROOT, "output", "corr")
os.makedirs(OUTDIR, exist_ok=True)

day = pd.read_csv(os.path.join(ROOT, "bike+sharing+dataset", "day_clean.csv"),
                  parse_dates=["dteday"])

# de-normalise for readability in scatter plots
day["temp_c"]   = day["temp"]      * 41
day["hum_pct"]  = day["hum"]       * 100
day["wind_kmh"] = day["windspeed"] * 67

NUM_COLS = ["temp", "atemp", "hum", "windspeed", "casual", "registered", "cnt"]
READABLE  = {
    "temp":       "Temp (norm)",
    "atemp":      "aTemp (norm)",
    "hum":        "Humidity (norm)",
    "windspeed":  "Wind (norm)",
    "casual":     "Casual",
    "registered": "Registered",
    "cnt":        "Total (cnt)",
}

def save(fig, name):
    fig.savefig(os.path.join(OUTDIR, name), bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {name}")

# ── 1. Full correlation heatmap ───────────────────────────────────────────────
corr = day[NUM_COLS].corr()
fig, ax = plt.subplots(figsize=(9, 7))
mask = np.zeros_like(corr, dtype=bool)
# show full matrix (no mask) so every pair is visible
sns.heatmap(
    corr, annot=True, fmt=".2f", cmap="RdYlGn", center=0,
    vmin=-1, vmax=1,
    xticklabels=[READABLE[c] for c in NUM_COLS],
    yticklabels=[READABLE[c] for c in NUM_COLS],
    linewidths=0.5, linecolor="#e5e7eb",
    annot_kws={"size": 10, "weight": "bold"},
    ax=ax
)
ax.set_title("Correlation Heatmap — All Numerical Columns", fontsize=13, fontweight="bold", pad=14)
plt.xticks(rotation=30, ha="right", fontsize=9)
plt.yticks(rotation=0, fontsize=9)
plt.tight_layout()
save(fig, "corr_heatmap.png")

# ── 2. Ranked correlation bar chart (vs cnt) ─────────────────────────────────
corr_cnt = corr["cnt"].drop("cnt").sort_values()
colors = ["#ef4444" if v < 0 else "#3b82d4" for v in corr_cnt.values]
fig, ax = plt.subplots(figsize=(8, 4))
bars = ax.barh([READABLE[c] for c in corr_cnt.index], corr_cnt.values,
               color=colors, edgecolor="white", height=0.6)
ax.axvline(0, color="#374151", linewidth=1)
for bar, val in zip(bars, corr_cnt.values):
    xpos = val + 0.01 if val >= 0 else val - 0.01
    ha   = "left"      if val >= 0 else "right"
    ax.text(xpos, bar.get_y() + bar.get_height() / 2,
            f"{val:+.3f}", va="center", ha=ha, fontsize=10, fontweight="bold")
ax.set_xlim(-1.1, 1.1)
ax.set_xlabel("Pearson Correlation with Total Rentals (cnt)", fontsize=10)
ax.set_title("Feature Correlations with Total Rentals", fontsize=13, fontweight="bold")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.1f}"))
plt.tight_layout()
save(fig, "corr_ranked_bar.png")

# ── 3. Scatter plots: each feature vs cnt ────────────────────────────────────
SCATTER_PAIRS = [
    ("temp_c",   "Temperature (°C)",   "#3b82d4"),
    ("hum_pct",  "Humidity (%)",        "#f97316"),
    ("wind_kmh", "Wind Speed (km/h)",   "#7c5cd8"),
    ("casual",   "Casual Rentals",      "#22c55e"),
    ("registered","Registered Rentals", "#ef4444"),
]

fig, axes = plt.subplots(2, 3, figsize=(15, 9))
axes = axes.flatten()

for i, (xcol, xlabel, color) in enumerate(SCATTER_PAIRS):
    ax = axes[i]
    ax.scatter(day[xcol], day["cnt"], alpha=0.35, color=color, s=18, edgecolors="none")
    # trend line
    m, b = np.polyfit(day[xcol], day["cnt"], 1)
    xline = np.linspace(day[xcol].min(), day[xcol].max(), 200)
    ax.plot(xline, m * xline + b, color="black", linewidth=1.8, linestyle="--")
    r = day[xcol].corr(day["cnt"])
    ax.set_title(f"{xlabel}  |  r = {r:+.3f}", fontsize=10, fontweight="bold")
    ax.set_xlabel(xlabel, fontsize=9)
    ax.set_ylabel("Total Rentals (cnt)", fontsize=9)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))

# last subplot: atemp vs cnt
ax = axes[5]
ax.scatter(day["atemp"] * 50, day["cnt"], alpha=0.35, color="#06b6d4", s=18, edgecolors="none")
m2, b2 = np.polyfit(day["atemp"] * 50, day["cnt"], 1)
xline2 = np.linspace((day["atemp"]*50).min(), (day["atemp"]*50).max(), 200)
ax.plot(xline2, m2 * xline2 + b2, color="black", linewidth=1.8, linestyle="--")
r2 = (day["atemp"] * 50).corr(day["cnt"])
ax.set_title(f"Feels-Like Temp (°C)  |  r = {r2:+.3f}", fontsize=10, fontweight="bold")
ax.set_xlabel("Feels-Like Temp (°C)", fontsize=9)
ax.set_ylabel("Total Rentals (cnt)", fontsize=9)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))

fig.suptitle("Scatter Plots: Each Feature vs Total Rentals (cnt)", fontsize=13,
             fontweight="bold", y=1.01)
plt.tight_layout()
save(fig, "corr_scatter_grid.png")

# ── 4. Casual vs Registered scatter ──────────────────────────────────────────
fig, ax = plt.subplots(figsize=(7, 5))
sc = ax.scatter(day["casual"], day["registered"],
                c=day["temp_c"], cmap="RdYlGn", alpha=0.6, s=22, edgecolors="none")
cbar = plt.colorbar(sc, ax=ax)
cbar.set_label("Temperature (°C)", fontsize=9)
r3 = day["casual"].corr(day["registered"])
ax.set_title(f"Casual vs Registered Users  |  r = {r3:+.3f}", fontsize=12, fontweight="bold")
ax.set_xlabel("Casual Rentals", fontsize=10)
ax.set_ylabel("Registered Rentals", fontsize=10)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
plt.tight_layout()
save(fig, "corr_casual_vs_registered.png")

# ── 5. Pairplot (key numeric columns) ────────────────────────────────────────
pair_cols = ["temp_c", "hum_pct", "wind_kmh", "casual", "registered", "cnt"]
pair_labels = {
    "temp_c":      "Temp (°C)",
    "hum_pct":     "Humidity (%)",
    "wind_kmh":    "Wind (km/h)",
    "casual":      "Casual",
    "registered":  "Registered",
    "cnt":         "Total (cnt)",
}
pp_data = day[pair_cols].rename(columns=pair_labels)
g = sns.pairplot(pp_data, diag_kind="kde", plot_kws={"alpha": 0.3, "s": 10},
                 diag_kws={"fill": True})
g.figure.suptitle("Pairplot — Key Numerical Columns", fontsize=13,
                   fontweight="bold", y=1.01)
g.figure.set_size_inches(13, 11)
save(g.figure, "corr_pairplot.png")

# ── Print correlation matrix ──────────────────────────────────────────────────
print("\nCorrelation matrix (numerical columns):")
print(corr.round(3).to_string())

print("\nCorrelations with cnt (ranked):")
print(corr_cnt.round(3).to_string())
print("\nAll charts saved to output/corr/")
