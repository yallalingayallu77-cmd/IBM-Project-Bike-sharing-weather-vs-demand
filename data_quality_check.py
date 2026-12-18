"""
data_quality_check.py
Comprehensive data quality audit of day.csv and hour.csv
"""
import pandas as pd
import numpy as np

day  = pd.read_csv("bike+sharing+dataset/day.csv",  parse_dates=["dteday"])
hour = pd.read_csv("bike+sharing+dataset/hour.csv", parse_dates=["dteday"])

SEP = "=" * 60

# ── DAY.CSV ────────────────────────────────────────────────────────────────
print(SEP)
print("DAY.CSV — DATA QUALITY CHECKS")
print(SEP)
print(f"\nShape: {day.shape}")

# 1. Missing values
print("\n--- 1. Missing Values ---")
mv = day.isnull().sum()
print(mv[mv > 0].to_string() if mv.sum() > 0 else "  None found.")

# 2. Duplicates
print("\n--- 2. Duplicates ---")
print(f"  Full row duplicates   : {day.duplicated().sum()}")
print(f"  Duplicate instant col : {day['instant'].duplicated().sum()}")
print(f"  Duplicate dteday col  : {day['dteday'].duplicated().sum()}")

# 3. Date continuity
date_range = pd.date_range(day["dteday"].min(), day["dteday"].max(), freq="D")
missing_dates = date_range.difference(day["dteday"])
print(f"\n--- 3. Date Continuity ---")
print(f"  Expected days : {len(date_range)}")
print(f"  Actual rows   : {len(day)}")
print(f"  Missing dates : {len(missing_dates)}")
if len(missing_dates):
    print(missing_dates)

# 4. Value range checks
print("\n--- 4. Value Range Checks ---")
checks = {
    "season":     (1, 4),
    "yr":         (0, 1),
    "mnth":       (1, 12),
    "holiday":    (0, 1),
    "weekday":    (0, 6),
    "workingday": (0, 1),
    "weathersit": (1, 4),
    "temp":       (0.0, 1.0),
    "atemp":      (0.0, 1.0),
    "hum":        (0.0, 1.0),
    "windspeed":  (0.0, 1.0),
    "casual":     (0, None),
    "registered": (0, None),
    "cnt":        (0, None),
}
for col, (lo, hi) in checks.items():
    mn, mx = day[col].min(), day[col].max()
    out_lo = (day[col] < lo).sum() if lo is not None else 0
    out_hi = (day[col] > hi).sum() if hi is not None else 0
    flag = "  <-- OUT OF RANGE" if (out_lo + out_hi) > 0 else ""
    print(f"  {col:12s}  min={mn:.4f}  max={mx:.4f}  violations={out_lo+out_hi}{flag}")

# 5. cnt = casual + registered
mismatch = (day["cnt"] != day["casual"] + day["registered"]).sum()
print(f"\n--- 5. cnt == casual + registered ---")
print(f"  Mismatches: {mismatch}")

# 6. Hum = 0
hum_zero = day[day["hum"] == 0]
print(f"\n--- 6. Humidity = 0 (suspicious) ---")
print(f"  Count: {len(hum_zero)}")
if len(hum_zero):
    print(hum_zero[["dteday", "hum", "weathersit", "temp", "cnt"]].to_string())

# 7. Outliers in cnt via IQR
Q1, Q3 = day["cnt"].quantile(0.25), day["cnt"].quantile(0.75)
IQR = Q3 - Q1
lo_fence = Q1 - 1.5 * IQR
hi_fence = Q3 + 1.5 * IQR
outliers = day[(day["cnt"] < lo_fence) | (day["cnt"] > hi_fence)]
print(f"\n--- 7. Outliers in cnt (IQR method) ---")
print(f"  IQR fences: [{lo_fence:.0f}, {hi_fence:.0f}]")
print(f"  Count: {len(outliers)}")
if len(outliers):
    print(outliers[["dteday", "season", "weathersit", "cnt"]].to_string())

# 8. Logic: workingday=1 on weekend or holiday
bad_wd = day[((day["weekday"].isin([0, 6])) | (day["holiday"] == 1)) & (day["workingday"] == 1)]
print(f"\n--- 8. Logic: workingday=1 on weekend/holiday ---")
print(f"  Violations: {len(bad_wd)}")
if len(bad_wd):
    print(bad_wd[["dteday", "weekday", "holiday", "workingday"]].to_string())

# 9. Season vs month consistency
def expected_season(m):
    if m in [3, 4, 5]:    return 1   # Spring
    if m in [6, 7, 8]:    return 2   # Summer
    if m in [9, 10, 11]:  return 3   # Fall
    return 4                          # Winter (12,1,2)
day["expected_season"] = day["mnth"].apply(expected_season)
season_mismatch = day[day["season"] != day["expected_season"]]
print(f"\n--- 9. Season vs Month consistency ---")
print(f"  Mismatches: {len(season_mismatch)}")
if len(season_mismatch):
    print(season_mismatch[["dteday", "mnth", "season", "expected_season"]].head(10).to_string())

# ── HOUR.CSV ────────────────────────────────────────────────────────────────
print()
print(SEP)
print("HOUR.CSV — QUICK CHECKS")
print(SEP)
print(f"Shape: {hour.shape}")
print(f"Missing values     : {hour.isnull().sum().sum()}")
print(f"Duplicates         : {hour.duplicated().sum()}")
print(f"hum = 0 rows       : {(hour['hum'] == 0).sum()}")
cnt_mismatch_h = (hour["cnt"] != hour["casual"] + hour["registered"]).sum()
print(f"cnt mismatch       : {cnt_mismatch_h}")
hr_bad = hour[(hour["hr"] < 0) | (hour["hr"] > 23)]
print(f"hr out of range    : {len(hr_bad)}")
