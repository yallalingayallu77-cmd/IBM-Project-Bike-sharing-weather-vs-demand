"""
distribution_charts.py
-----------------------
Generates histogram + box plot for every column in day_clean.csv.
Saves individual PNGs to output/dist/ folder.
"""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings
warnings.filterwarnings("ignore")

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({"figure.dpi": 130})

ROOT   = os.path.dirname(__file__)
OUTPUT = os.path.join(ROOT, "output", "dist")
os.makedirs(OUTPUT, exist_ok=True)

day = pd.read_csv(os.path.join(ROOT, "bike+sharing+dataset", "day_clean.csv"),
                  parse_dates=["dteday"])

# ── Column definitions ────────────────────────────────────────────────────────
# (column, label, type: num | cat, x_label)
COLS = [
    ("instant",    "Record Index",             "num", "Index"),
    ("season",     "Season",                   "cat", "Season (1=Spr 2=Sum 3=Fall 4=Win)"),
    ("yr",         "Year",                     "cat", "Year (0=2011 1=2012)"),
    ("mnth",       "Month",                    "cat", "Month"),
    ("holiday",    "Holiday",                  "cat", "Holiday (0=No 1=Yes)"),
    ("weekday",    "Day of Week",              "cat", "Weekday (0=Sun … 6=Sat)"),
    ("workingday", "Working Day",              "cat", "Working Day"),
    ("weathersit", "Weather Situation",        "cat", "Weather (1=Clear … 4=Heavy)"),
    ("temp",       "Temperature (normalised)", "num", "Temp (0–1)"),
    ("atemp",      "Feels-Like Temp (norm.)",  "num", "aTemp (0–1)"),
    ("hum",        "Humidity (normalised)",    "num", "Hum (0–1)"),
    ("windspeed",  "Wind Speed (normalised)",  "num", "Wind (0–1)"),
    ("casual",     "Casual Rentals",           "num", "Count"),
    ("registered", "Registered Rentals",       "num", "Count"),
    ("cnt",        "Total Rentals",            "num", "Count"),
]

BLUE   = "#3b82d4"
GREEN  = "#22c55e"
PURPLE = "#7c5cd8"
ORANGE = "#f97316"

def save(fig, name):
    path = os.path.join(OUTPUT, name)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {name}")

for col, label, ctype, xlabel in COLS:
    series = day[col].dropna()

    if ctype == "num":
        fig, (ax_hist, ax_box) = plt.subplots(
            1, 2, figsize=(11, 4),
            gridspec_kw={"width_ratios": [2, 1]}
        )
        fig.suptitle(label, fontsize=13, fontweight="bold", y=1.01)

        # ── Histogram ──────────────────────────────────────────────────────
        n_bins = min(30, max(10, len(series) // 20))
        ax_hist.hist(series, bins=n_bins, color=BLUE, edgecolor="white",
                     linewidth=0.5, alpha=0.9)
        ax_hist.axvline(series.mean(),   color="red",    linestyle="--",
                        linewidth=1.5, label=f"Mean {series.mean():.3f}")
        ax_hist.axvline(series.median(), color="orange", linestyle="-.",
                        linewidth=1.5, label=f"Median {series.median():.3f}")
        ax_hist.set_xlabel(xlabel, fontsize=10)
        ax_hist.set_ylabel("Frequency",  fontsize=10)
        ax_hist.set_title("Histogram",   fontsize=11)
        ax_hist.legend(fontsize=9)
        ax_hist.yaxis.set_major_formatter(
            mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))

        # ── Box plot ───────────────────────────────────────────────────────
        bp = ax_box.boxplot(series, patch_artist=True, vert=True,
                            medianprops={"color": "red", "linewidth": 2},
                            flierprops={"marker": "o", "markersize": 4,
                                        "markerfacecolor": "orange", "alpha": 0.5})
        bp["boxes"][0].set_facecolor(BLUE)
        bp["boxes"][0].set_alpha(0.6)
        ax_box.set_ylabel(xlabel, fontsize=10)
        ax_box.set_title("Box Plot", fontsize=11)
        ax_box.set_xticks([])

        # stats annotation
        stats_txt = (f"n={len(series):,}\n"
                     f"min={series.min():.3f}\n"
                     f"Q1={series.quantile(0.25):.3f}\n"
                     f"med={series.median():.3f}\n"
                     f"Q3={series.quantile(0.75):.3f}\n"
                     f"max={series.max():.3f}\n"
                     f"std={series.std():.3f}\n"
                     f"skew={series.skew():.2f}")
        ax_box.text(1.35, 0.98, stats_txt, transform=ax_box.transAxes,
                    fontsize=8, va="top", ha="left",
                    bbox={"boxstyle": "round,pad=0.4", "facecolor": "#f7f8fa",
                          "edgecolor": "#e5e7eb"})

        plt.tight_layout()
        save(fig, f"dist_{col}.png")

    else:  # categorical
        counts = series.value_counts().sort_index()
        fig, (ax_bar, ax_box) = plt.subplots(
            1, 2, figsize=(11, 4),
            gridspec_kw={"width_ratios": [2, 1]}
        )
        fig.suptitle(label, fontsize=13, fontweight="bold", y=1.01)

        # ── Bar chart (distribution of category counts) ────────────────────
        palette = sns.color_palette("muted", len(counts))
        bars = ax_bar.bar(counts.index.astype(str), counts.values,
                          color=palette, edgecolor="white", linewidth=0.5)
        for bar, v in zip(bars, counts.values):
            ax_bar.text(bar.get_x() + bar.get_width() / 2,
                        bar.get_height() + counts.max() * 0.01,
                        str(v), ha="center", va="bottom", fontsize=9)
        ax_bar.set_xlabel(xlabel, fontsize=10)
        ax_bar.set_ylabel("Count", fontsize=10)
        ax_bar.set_title("Value Counts (Bar)", fontsize=11)
        ax_bar.yaxis.set_major_formatter(
            mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))

        # ── Box plot of cnt grouped by category ───────────────────────────
        groups = [day[day[col] == v]["cnt"].values for v in sorted(series.unique())]
        bp2 = ax_box.boxplot(groups,
                             tick_labels=[str(v) for v in sorted(series.unique())],
                             patch_artist=True,
                             medianprops={"color": "red", "linewidth": 2},
                             flierprops={"marker": "o", "markersize": 3,
                                         "markerfacecolor": "orange", "alpha": 0.5})
        for patch, color in zip(bp2["boxes"], sns.color_palette("muted", len(groups))):
            patch.set_facecolor(color)
            patch.set_alpha(0.65)
        ax_box.set_xlabel(xlabel, fontsize=9)
        ax_box.set_ylabel("Total Rentals (cnt)", fontsize=10)
        ax_box.set_title("Rentals by Category", fontsize=11)

        plt.tight_layout()
        save(fig, f"dist_{col}.png")

print("\nAll distribution charts saved to output/dist/")
