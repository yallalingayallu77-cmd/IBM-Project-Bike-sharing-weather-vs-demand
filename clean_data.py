"""
clean_data.py
Applies cleaning fixes to day.csv and hour.csv.
Saves cleaned versions as day_clean.csv and hour_clean.csv.
"""
import pandas as pd
import numpy as np

day  = pd.read_csv("bike+sharing+dataset/day.csv",  parse_dates=["dteday"])
hour = pd.read_csv("bike+sharing+dataset/hour.csv", parse_dates=["dteday"])

# ── FIX 1: hum = 0 in day.csv (1 row — 2011-03-10) ──────────────────────────
# Physically impossible humidity. Day has weathersit=3 (Light Rain/Snow).
# Impute with median humidity for same weathersit + same month.
mask_d = day["hum"] == 0
med_day = day[(day["weathersit"] == 3) & (day["mnth"] == 3) & (day["hum"] > 0)]["hum"].median()
before_day = day.loc[mask_d, "hum"].values[0]
day.loc[mask_d, "hum"] = round(med_day, 4)
after_day = day.loc[mask_d, "hum"].values[0]
print(f"day.csv  | hum=0 on 2011-03-10 | before={before_day} -> after={after_day}")
remaining_d = (day["hum"] == 0).sum()
print(f"day.csv  | hum=0 remaining after fix: {remaining_d}")

# ── FIX 2: hum = 0 in hour.csv (22 rows — all on 2011-03-10) ────────────────
mask_h = hour["hum"] == 0
n_fixed = mask_h.sum()
med_hour = hour[(hour["weathersit"] == 3) & (hour["dteday"].dt.month == 3) & (hour["hum"] > 0)]["hum"].median()
hour.loc[mask_h, "hum"] = round(med_hour, 2)
remaining_h = (hour["hum"] == 0).sum()
print(f"hour.csv | hum=0 on 2011-03-10 ({n_fixed} rows) | before=0.0 -> after={round(med_hour,2)}")
print(f"hour.csv | hum=0 remaining after fix: {remaining_h}")

# ── Save cleaned files ────────────────────────────────────────────────────────
day.to_csv("bike+sharing+dataset/day_clean.csv",   index=False)
hour.to_csv("bike+sharing+dataset/hour_clean.csv", index=False)
print("Saved: day_clean.csv")
print("Saved: hour_clean.csv")
