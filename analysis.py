"""
Bike Sharing Dataset — Full Exploratory Data Analysis
======================================================
Covers: data loading, cleaning, statistics, and charts
Output: all charts saved to  ./output/  folder
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings

warnings.filterwarnings("ignore")

# ── Output folder ──────────────────────────────────────────────────────────────
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── Style ──────────────────────────────────────────────────────────────────────
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({"figure.dpi": 130, "figure.figsize": (10, 5)})

DATA_DIR = os.path.join(os.path.dirname(__file__), "bike+sharing+dataset")

# ==============================================================================
# 1. LOAD DATA
# ==============================================================================
print("=" * 60)
print("1. LOADING DATA")
print("=" * 60)

day  = pd.read_csv(os.path.join(DATA_DIR, "day.csv"),  parse_dates=["dteday"])
hour = pd.read_csv(os.path.join(DATA_DIR, "hour.csv"), parse_dates=["dteday"])

print(f"  day.csv  → {day.shape[0]:,} rows × {day.shape[1]} columns")
print(f"  hour.csv → {hour.shape[0]:,} rows × {hour.shape[1]} columns")

# ==============================================================================
# 2. CLEAN & PREPARE
# ==============================================================================
print("\n" + "=" * 60)
print("2. CLEANING & PREPARATION")
print("=" * 60)

# --- missing values ---
print("\n  Missing values (day):")
print(day.isnull().sum()[day.isnull().sum() > 0].to_string() or "  None")
print("\n  Missing values (hour):")
print(hour.isnull().sum()[hour.isnull().sum() > 0].to_string() or "  None")

# --- duplicates ---
print(f"\n  Duplicate rows in day.csv  : {day.duplicated().sum()}")
print(f"  Duplicate rows in hour.csv : {hour.duplicated().sum()}")

# --- decode labels for readability ---
season_map  = {1: "Spring", 2: "Summer", 3: "Fall", 4: "Winter"}
weather_map = {1: "Clear", 2: "Mist/Cloudy", 3: "Light Rain/Snow", 4: "Heavy Rain/Snow"}
year_map    = {0: "2011", 1: "2012"}
weekday_map = {0: "Sun", 1: "Mon", 2: "Tue", 3: "Wed", 4: "Thu", 5: "Fri", 6: "Sat"}

for df in [day, hour]:
    df["season_lbl"]  = df["season"].map(season_map)
    df["weather_lbl"] = df["weathersit"].map(weather_map)
    df["year_lbl"]    = df["yr"].map(year_map)
    df["weekday_lbl"] = df["weekday"].map(weekday_map)
    # de-normalise temperature to Celsius for intuitive reading
    df["temp_c"]      = df["temp"] * 41
    df["hum_pct"]     = df["hum"] * 100
    df["wind_kmh"]    = df["windspeed"] * 67

print("\n  Labels decoded. Temperature converted to °C.")

# ==============================================================================
# 3. DESCRIPTIVE STATISTICS
# ==============================================================================
print("\n" + "=" * 60)
print("3. DESCRIPTIVE STATISTICS  (day.csv)")
print("=" * 60)

stats_cols = ["temp_c", "hum_pct", "wind_kmh", "casual", "registered", "cnt"]
stats = day[stats_cols].describe().round(2)
stats.index.name = "stat"
print(stats.to_string())

# ==============================================================================
# 4. TREND ANALYSIS — monthly total rentals
# ==============================================================================
print("\n" + "=" * 60)
print("4. TREND ANALYSIS")
print("=" * 60)

day["month_period"] = day["dteday"].dt.to_period("M")
monthly = day.groupby("month_period")["cnt"].sum().reset_index()
monthly["month_period"] = monthly["month_period"].astype(str)

fig, ax = plt.subplots()
ax.plot(monthly["month_period"], monthly["cnt"], marker="o", linewidth=2, color="#3b82d4")
ax.fill_between(monthly["month_period"], monthly["cnt"], alpha=0.15, color="#3b82d4")
ax.set_title("Monthly Total Bike Rentals (2011–2012)", fontsize=14, fontweight="bold")
ax.set_xlabel("Month")
ax.set_ylabel("Total Rentals")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "01_monthly_trend.png"))
plt.close()
print("  Saved: 01_monthly_trend.png")

total_2011 = day[day["yr"] == 0]["cnt"].sum()
total_2012 = day[day["yr"] == 1]["cnt"].sum()
growth = (total_2012 - total_2011) / total_2011 * 100
print(f"  2011 total rentals : {total_2011:,}")
print(f"  2012 total rentals : {total_2012:,}")
print(f"  Year-over-year growth : +{growth:.1f}%")

# ==============================================================================
# 5. SEASONAL PATTERNS
# ==============================================================================
print("\n" + "=" * 60)
print("5. SEASONAL PATTERNS")
print("=" * 60)

season_avg = day.groupby("season_lbl")["cnt"].mean().reindex(["Spring", "Summer", "Fall", "Winter"])

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Bar chart – average rentals by season
colors = ["#4caf50", "#ff9800", "#f44336", "#2196f3"]
axes[0].bar(season_avg.index, season_avg.values, color=colors)
axes[0].set_title("Average Daily Rentals by Season", fontweight="bold")
axes[0].set_ylabel("Average Rentals")
axes[0].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
for bar, val in zip(axes[0].patches, season_avg.values):
    axes[0].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 30,
                 f"{int(val):,}", ha="center", va="bottom", fontsize=9)

# Monthly average
month_names = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
monthly_avg = day.groupby("mnth")["cnt"].mean()
axes[1].plot(range(1, 13), monthly_avg.values, marker="s", color="#7c5cd8", linewidth=2)
axes[1].set_xticks(range(1, 13))
axes[1].set_xticklabels(month_names)
axes[1].set_title("Average Daily Rentals by Month", fontweight="bold")
axes[1].set_ylabel("Average Rentals")
axes[1].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))

plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "02_seasonal_patterns.png"))
plt.close()
print("  Saved: 02_seasonal_patterns.png")
print("  Top season:", season_avg.idxmax(), f"({int(season_avg.max()):,} avg/day)")

# ==============================================================================
# 6. WEATHER IMPACT
# ==============================================================================
print("\n" + "=" * 60)
print("6. WEATHER IMPACT")
print("=" * 60)

fig, axes = plt.subplots(1, 3, figsize=(15, 5))

# Temperature vs rentals
axes[0].scatter(day["temp_c"], day["cnt"], alpha=0.4, color="#3b82d4", s=20)
m, b = np.polyfit(day["temp_c"], day["cnt"], 1)
x_line = np.linspace(day["temp_c"].min(), day["temp_c"].max(), 100)
axes[0].plot(x_line, m * x_line + b, color="red", linewidth=2)
axes[0].set_title("Temperature vs Rentals", fontweight="bold")
axes[0].set_xlabel("Temperature (°C)")
axes[0].set_ylabel("Daily Rentals")

# Humidity vs rentals
axes[1].scatter(day["hum_pct"], day["cnt"], alpha=0.4, color="#ff9800", s=20)
m2, b2 = np.polyfit(day["hum_pct"], day["cnt"], 1)
x2 = np.linspace(day["hum_pct"].min(), day["hum_pct"].max(), 100)
axes[1].plot(x2, m2 * x2 + b2, color="red", linewidth=2)
axes[1].set_title("Humidity vs Rentals", fontweight="bold")
axes[1].set_xlabel("Humidity (%)")
axes[1].set_ylabel("Daily Rentals")

# Weather condition box plot
weather_order = ["Clear", "Mist/Cloudy", "Light Rain/Snow"]
weather_data  = [day[day["weather_lbl"] == w]["cnt"].values for w in weather_order]
bp = axes[2].boxplot(weather_data, tick_labels=weather_order, patch_artist=True,
                     medianprops={"color": "red", "linewidth": 2})
box_colors = ["#4caf50", "#ff9800", "#f44336"]
for patch, color in zip(bp["boxes"], box_colors):
    patch.set_facecolor(color)
    patch.set_alpha(0.6)
axes[2].set_title("Rentals by Weather Condition", fontweight="bold")
axes[2].set_ylabel("Daily Rentals")
axes[2].tick_params(axis="x", labelsize=8)

plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "03_weather_impact.png"))
plt.close()
print("  Saved: 03_weather_impact.png")

corr_temp = day["temp_c"].corr(day["cnt"])
corr_hum  = day["hum_pct"].corr(day["cnt"])
corr_wind = day["wind_kmh"].corr(day["cnt"])
print(f"  Correlation — Temperature vs Rentals : {corr_temp:+.3f}")
print(f"  Correlation — Humidity    vs Rentals : {corr_hum:+.3f}")
print(f"  Correlation — Wind speed  vs Rentals : {corr_wind:+.3f}")

# ==============================================================================
# 7. PEAK HOURS
# ==============================================================================
print("\n" + "=" * 60)
print("7. PEAK HOURS (hourly data)")
print("=" * 60)

hourly_avg = hour.groupby("hr")["cnt"].mean()

fig, ax = plt.subplots()
bars = ax.bar(hourly_avg.index, hourly_avg.values,
              color=["#f44336" if v == hourly_avg.max() else "#3b82d4" for v in hourly_avg.values])
ax.set_title("Average Rentals by Hour of Day", fontsize=14, fontweight="bold")
ax.set_xlabel("Hour of Day (0 = midnight)")
ax.set_ylabel("Average Rentals")
ax.set_xticks(range(0, 24))
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "04_peak_hours.png"))
plt.close()
print("  Saved: 04_peak_hours.png")
print(f"  Peak hour : {hourly_avg.idxmax()}:00 ({hourly_avg.max():.0f} avg rentals)")
print(f"  Quietest  : {hourly_avg.idxmin()}:00 ({hourly_avg.min():.0f} avg rentals)")

# working vs non-working day hourly profile
fig, ax = plt.subplots()
for wd, label, color in [(1, "Working Day", "#3b82d4"), (0, "Weekend/Holiday", "#ff9800")]:
    subset = hour[hour["workingday"] == wd].groupby("hr")["cnt"].mean()
    ax.plot(subset.index, subset.values, marker="o", label=label, color=color, linewidth=2)
ax.set_title("Hourly Profile: Working Day vs Weekend/Holiday", fontsize=13, fontweight="bold")
ax.set_xlabel("Hour of Day")
ax.set_ylabel("Average Rentals")
ax.set_xticks(range(0, 24))
ax.legend()
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "05_hourly_workday_vs_weekend.png"))
plt.close()
print("  Saved: 05_hourly_workday_vs_weekend.png")

# ==============================================================================
# 8. CASUAL vs REGISTERED USERS
# ==============================================================================
print("\n" + "=" * 60)
print("8. CASUAL vs REGISTERED USERS")
print("=" * 60)

total_casual     = day["casual"].sum()
total_registered = day["registered"].sum()
total_all        = day["cnt"].sum()
print(f"  Casual users     : {total_casual:,}  ({total_casual/total_all*100:.1f}%)")
print(f"  Registered users : {total_registered:,}  ({total_registered/total_all*100:.1f}%)")

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Pie chart
axes[0].pie([total_casual, total_registered],
            labels=["Casual", "Registered"],
            autopct="%1.1f%%",
            colors=["#ff9800", "#3b82d4"],
            startangle=90,
            wedgeprops={"edgecolor": "white", "linewidth": 2})
axes[0].set_title("Share of Total Rentals", fontweight="bold")

# Monthly casual vs registered
monthly_users = day.groupby("month_period")[["casual", "registered"]].sum().reset_index()
monthly_users["month_period"] = monthly_users["month_period"].astype(str)
x = range(len(monthly_users))
axes[1].bar(x, monthly_users["registered"], label="Registered", color="#3b82d4", alpha=0.85)
axes[1].bar(x, monthly_users["casual"], bottom=monthly_users["registered"],
            label="Casual", color="#ff9800", alpha=0.85)
axes[1].set_title("Monthly Rentals — Casual vs Registered", fontweight="bold")
axes[1].set_xticks(list(x)[::2])
axes[1].set_xticklabels(monthly_users["month_period"].tolist()[::2], rotation=45, ha="right", fontsize=8)
axes[1].set_ylabel("Rentals")
axes[1].legend()
axes[1].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))

plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "06_casual_vs_registered.png"))
plt.close()
print("  Saved: 06_casual_vs_registered.png")

# ==============================================================================
# 9. HOLIDAY & WEEKDAY EFFECT
# ==============================================================================
print("\n" + "=" * 60)
print("9. HOLIDAY & WEEKDAY EFFECT")
print("=" * 60)

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Working day vs holiday
wd_avg = day.groupby("workingday")["cnt"].mean()
labels = ["Weekend/Holiday", "Working Day"]
axes[0].bar(labels, [wd_avg[0], wd_avg[1]], color=["#ff9800", "#3b82d4"])
axes[0].set_title("Average Rentals: Working Day vs Weekend/Holiday", fontweight="bold")
axes[0].set_ylabel("Average Daily Rentals")
axes[0].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
for bar, val in zip(axes[0].patches, [wd_avg[0], wd_avg[1]]):
    axes[0].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 30,
                 f"{int(val):,}", ha="center", va="bottom", fontsize=10)

# By weekday
weekday_order = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
weekday_avg = day.groupby("weekday_lbl")["cnt"].mean().reindex(weekday_order)
axes[1].bar(weekday_avg.index, weekday_avg.values, color="#7c5cd8", alpha=0.85)
axes[1].set_title("Average Rentals by Day of Week", fontweight="bold")
axes[1].set_ylabel("Average Daily Rentals")
axes[1].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))

plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "07_holiday_weekday.png"))
plt.close()
print("  Saved: 07_holiday_weekday.png")

# ==============================================================================
# 10. CORRELATION HEATMAP
# ==============================================================================
print("\n" + "=" * 60)
print("10. CORRELATION HEATMAP")
print("=" * 60)

corr_cols = ["temp_c", "hum_pct", "wind_kmh", "casual", "registered", "cnt"]
corr_labels = ["Temp (°C)", "Humidity (%)", "Wind (km/h)", "Casual", "Registered", "Total"]
corr_matrix = day[corr_cols].corr()

fig, ax = plt.subplots(figsize=(8, 6))
sns.heatmap(corr_matrix, annot=True, fmt=".2f", cmap="coolwarm", center=0,
            xticklabels=corr_labels, yticklabels=corr_labels,
            linewidths=0.5, ax=ax)
ax.set_title("Correlation Heatmap", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "08_correlation_heatmap.png"))
plt.close()
print("  Saved: 08_correlation_heatmap.png")

# ==============================================================================
# SUMMARY
# ==============================================================================
print("\n" + "=" * 60)
print("ANALYSIS COMPLETE")
print("=" * 60)
print(f"\n  All charts saved to: {OUTPUT_DIR}")
print(f"\n  Charts generated:")
charts = [
    "01_monthly_trend.png          — Overall rental trend 2011–2012",
    "02_seasonal_patterns.png      — Season & month breakdown",
    "03_weather_impact.png         — Temp, humidity & weather effect",
    "04_peak_hours.png             — Busiest hours of the day",
    "05_hourly_workday_vs_weekend.png — Workday vs weekend hourly profile",
    "06_casual_vs_registered.png   — User type breakdown",
    "07_holiday_weekday.png        — Holiday & weekday patterns",
    "08_correlation_heatmap.png    — Correlation between all variables",
]
for c in charts:
    print(f"    📊 {c}")
print()
