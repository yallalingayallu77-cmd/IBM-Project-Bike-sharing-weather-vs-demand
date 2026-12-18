"""
generate_report.py
------------------
Reads the 8 chart PNGs from ./output/
Writes a fully self-contained HTML report to ./Bike_Sharing_Report.html
"""
import base64, os, json, pandas as pd

ROOT   = os.path.dirname(__file__)
OUTPUT = os.path.join(ROOT, "output")

def b64img(fname):
    with open(os.path.join(OUTPUT, fname), "rb") as f:
        return base64.b64encode(f.read()).decode()

# ── Load dataset rows for About Data table ─────────────────────────────────
DATA_DIR = os.path.join(ROOT, "bike+sharing+dataset")
_df = pd.read_csv(os.path.join(DATA_DIR, "day.csv"), parse_dates=["dteday"])
_df["dteday"] = _df["dteday"].dt.strftime("%Y-%m-%d")
def _fix(v):
    if isinstance(v, float):
        return round(v, 4)
    return v
ALL_ROWS = [{k: _fix(v) for k, v in r.items()} for r in _df.to_dict(orient="records")]
ALL_ROWS_JSON = json.dumps(ALL_ROWS)

# ── Load correlation chart images ───────────────────────────────────────────
def b64corr(fname):
    with open(os.path.join(OUTPUT, "corr", fname), "rb") as f:
        return base64.b64encode(f.read()).decode()

cr_heatmap   = b64corr("corr_heatmap.png")
cr_ranked    = b64corr("corr_ranked_bar.png")
cr_scatter   = b64corr("corr_scatter_grid.png")
cr_cas_reg   = b64corr("corr_casual_vs_registered.png")
cr_pairplot  = b64corr("corr_pairplot.png")

# ── Load distribution chart images ──────────────────────────────────────────
def b64dist(fname):
    with open(os.path.join(OUTPUT, "dist", fname), "rb") as f:
        return base64.b64encode(f.read()).decode()

DIST_COLS = [
    ("instant",    "Record Index",             "num",  "Uniform — just a row counter, not meaningful for analysis."),
    ("season",     "Season",                   "cat",  "Balanced — each of 4 seasons appears roughly equally (~182–184 days). Fall &amp; Summer have slightly higher rentals."),
    ("yr",         "Year",                     "cat",  "Binary — 365 days in 2011, 366 in 2012. Rentals in 2012 are significantly higher (+64.9%)."),
    ("mnth",       "Month",                    "cat",  "Near-uniform — each month appears ~60–61 times. Mid-year months (May–Sep) show higher rental counts."),
    ("holiday",    "Holiday",                  "cat",  "Heavily skewed — only 21 days (2.9%) are holidays. Holidays slightly reduce rentals vs. regular weekdays."),
    ("weekday",    "Day of Week",              "cat",  "Perfectly balanced — each weekday appears exactly ~104–105 times across 2 years."),
    ("workingday", "Working Day",              "cat",  "Skewed — ~68% of days are working days. Working days drive higher overall rentals due to commuters."),
    ("weathersit", "Weather Situation",        "cat",  "Right-skewed — 63% Clear, 34% Mist/Cloudy, 3% Light Rain/Snow. No Heavy Rain days in daily data."),
    ("temp",       "Temperature (normalised)", "num",  "Near-normal / slight bimodal — peaks around 0.3 (cool) and 0.6 (warm). Slight positive skew. Warm days drive more rentals."),
    ("atemp",      "Feels-Like Temp (norm.)",  "num",  "Very similar to temp — high correlation. Near-normal distribution with slight right skew."),
    ("hum",        "Humidity (normalised)",    "num",  "Left-skewed — most days cluster between 0.5–0.8 (50–80%). Very low humidity days are rare outliers."),
    ("windspeed",  "Wind Speed (normalised)",  "num",  "Right-skewed — most days have low-to-moderate wind. High wind days are rare and reduce rentals."),
    ("casual",     "Casual Rentals",           "num",  "Strongly right-skewed — most days have low casual counts; a few warm weekend days spike high. High outlier presence."),
    ("registered", "Registered Rentals",       "num",  "Near-normal — centred around 3,500–4,000. Much less skewed than casual. Registered users ride consistently."),
    ("cnt",        "Total Rentals",            "num",  "Near-normal with slight right skew — centred ~4,500. Reflects the dominant registered user pattern."),
]
d = {col: b64dist(f"dist_{col}.png") for col, *_ in DIST_COLS}

# ── Load all chart images as base64 ─────────────────────────────────────────
t  = b64img("01_monthly_trend.png")
s  = b64img("02_seasonal_patterns.png")
w  = b64img("03_weather_impact.png")
p  = b64img("04_peak_hours.png")
wd = b64img("05_hourly_workday_vs_weekend.png")
u  = b64img("06_casual_vs_registered.png")
h  = b64img("07_holiday_weekday.png")
c  = b64img("08_correlation_heatmap.png")

HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Bike Sharing — Analysis Results</title>
<style>
  /* ── Reset ── */
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

  /* ── Base ── */
  body {{
    font-family: -apple-system, "Segoe UI", system-ui, sans-serif;
    font-size: 14px; line-height: 1.6;
    background: #f0f2f5; color: #1f2328;
  }}

  /* ── Header ── */
  header {{
    background: #1a1f2e;
    color: #fff;
    padding: 32px 40px;
    border-bottom: 4px solid #3b82d4;
  }}
  header h1 {{ font-size: 24px; font-weight: 700; margin-bottom: 6px; }}
  header p  {{ font-size: 13px; color: #9ca3af; }}

  /* ── KPI bar ── */
  .kpi-bar {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    background: #fff;
    border-bottom: 1px solid #e5e7eb;
  }}
  .kpi {{
    text-align: center;
    padding: 20px 12px;
    border-right: 1px solid #e5e7eb;
  }}
  .kpi:last-child {{ border-right: none; }}
  .kpi .val {{ font-size: 28px; font-weight: 700; color: #3b82d4; }}
  .kpi .lbl {{ font-size: 11px; color: #57606a; margin-top: 3px; text-transform: uppercase; letter-spacing: .4px; }}

  /* ── Layout ── */
  .container {{ max-width: 1140px; margin: 0 auto; padding: 32px 24px 64px; }}

  /* ── Section title ── */
  .section-title {{
    font-size: 17px; font-weight: 700;
    margin: 36px 0 16px;
    padding-left: 14px;
    border-left: 5px solid #3b82d4;
    color: #1f2328;
  }}

  /* ── Chart grid ── */
  .chart-grid {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 20px;
  }}
  .chart-card {{
    background: #fff;
    border: 1px solid #e5e7eb;
    border-radius: 10px;
    overflow: hidden;
    box-shadow: 0 1px 3px rgba(0,0,0,.06);
  }}
  .chart-card.full {{ grid-column: 1 / -1; }}
  .chart-card .card-title {{
    font-size: 13px; font-weight: 600;
    padding: 12px 18px;
    background: #f7f8fa;
    border-bottom: 1px solid #e5e7eb;
    color: #374151;
  }}
  .chart-card img {{ width: 100%; display: block; }}

  /* ── Findings ── */
  .findings-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    margin-bottom: 8px;
  }}
  .finding {{
    background: #fff;
    border: 1px solid #e5e7eb;
    border-radius: 10px;
    padding: 18px;
    box-shadow: 0 1px 3px rgba(0,0,0,.04);
  }}
  .finding .icon  {{ font-size: 22px; margin-bottom: 8px; }}
  .finding h3     {{ font-size: 13px; font-weight: 700; margin-bottom: 6px; color: #3b82d4; }}
  .finding p      {{ font-size: 13px; color: #374151; }}

  /* ── Tables ── */
  table {{
    width: 100%;
    border-collapse: collapse;
    background: #fff;
    border-radius: 10px;
    overflow: hidden;
    border: 1px solid #e5e7eb;
    margin-bottom: 8px;
    box-shadow: 0 1px 3px rgba(0,0,0,.04);
  }}
  th {{
    background: #f7f8fa;
    padding: 11px 16px;
    text-align: left;
    font-size: 13px; font-weight: 600;
    border-bottom: 1px solid #e5e7eb;
    color: #374151;
  }}
  td {{
    padding: 10px 16px;
    font-size: 13px;
    border-bottom: 1px solid #f0f2f5;
    color: #1f2328;
  }}
  tr:last-child td {{ border-bottom: none; }}
  tr:hover td      {{ background: #fafbfc; }}
  .pos {{ color: #15803d; font-weight: 700; }}
  .neg {{ color: #dc2626; font-weight: 700; }}

  /* ── Recommendations ── */
  .rec-list {{ list-style: none; padding: 0; }}
  .rec-list li {{
    background: #fff;
    border: 1px solid #e5e7eb;
    border-radius: 10px;
    padding: 16px 20px;
    margin-bottom: 12px;
    display: flex;
    gap: 14px;
    align-items: flex-start;
    box-shadow: 0 1px 3px rgba(0,0,0,.04);
  }}
  .rec-list li .num {{
    background: #3b82d4;
    color: #fff;
    border-radius: 50%;
    width: 28px; height: 28px; min-width: 28px;
    display: flex; align-items: center; justify-content: center;
    font-size: 13px; font-weight: 700;
    margin-top: 1px;
  }}
  .rec-list li .txt strong {{ display: block; font-size: 14px; margin-bottom: 3px; color: #1f2328; }}
  .rec-list li .txt span   {{ font-size: 13px; color: #57606a; }}

  /* ── Footer ── */
  footer {{
    text-align: center;
    font-size: 12px;
    color: #9ca3af;
    border-top: 1px solid #e5e7eb;
    padding: 20px;
    background: #fff;
    margin-top: 48px;
  }}

  /* ── About Data ── */
  .about-desc {{
    background: #fff;
    border: 1px solid #e5e7eb;
    border-radius: 10px;
    padding: 20px 24px;
    margin-bottom: 20px;
    box-shadow: 0 1px 3px rgba(0,0,0,.04);
  }}
  .about-desc h3 {{ font-size: 15px; font-weight: 700; margin-bottom: 8px; color: #1f2328; }}
  .about-desc p  {{ font-size: 13px; color: #374151; }}
  .about-desc .meta-pills {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }}
  .pill {{
    display: inline-flex; align-items: center; gap: 5px;
    font-size: 12px; font-weight: 600;
    padding: 4px 10px; border-radius: 20px;
  }}
  .pill-id   {{ background: #f3e8ff; color: #7e22ce; border: 1px solid #d8b4fe; }}
  .pill-num  {{ background: #dbeafe; color: #1d4ed8; border: 1px solid #93c5fd; }}
  .pill-cat  {{ background: #dcfce7; color: #15803d; border: 1px solid #86efac; }}
  .pill-date {{ background: #fff7ed; color: #c2410c; border: 1px solid #fdba74; }}

  /* ── Data table wrapper ── */
  .data-table-wrap {{
    background: #fff;
    border: 1px solid #e5e7eb;
    border-radius: 10px;
    overflow: hidden;
    box-shadow: 0 1px 3px rgba(0,0,0,.04);
    margin-bottom: 20px;
  }}
  .data-table-scroll {{
    overflow-x: auto;
    overflow-y: auto;
  }}
  .data-tbl {{
    width: max-content;
    min-width: 100%;
    border-collapse: collapse;
    font-size: 12.5px;
  }}
  .data-tbl thead tr {{ position: sticky; top: 0; z-index: 2; }}
  .data-tbl th {{
    padding: 10px 14px;
    white-space: nowrap;
    font-weight: 700;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: .3px;
    border-bottom: 2px solid #e5e7eb;
    border-right: 1px solid #e5e7eb;
  }}
  .data-tbl th:last-child {{ border-right: none; }}
  .data-tbl td {{
    padding: 8px 14px;
    white-space: nowrap;
    border-bottom: 1px solid #f0f2f5;
    border-right: 1px solid #f0f2f5;
    font-size: 12.5px;
  }}
  .data-tbl td:last-child {{ border-right: none; }}
  .data-tbl tbody tr:last-child td {{ border-bottom: none; }}
  .data-tbl tbody tr:hover td {{ background: #f7f8fa; }}
  /* column type colour bands */
  .th-id   {{ background: #f3e8ff; color: #7e22ce; }}
  .th-date {{ background: #fff7ed; color: #c2410c; }}
  .th-num  {{ background: #dbeafe; color: #1d4ed8; }}
  .th-cat  {{ background: #dcfce7; color: #15803d; }}
  .td-id   {{ color: #7e22ce; font-weight: 600; }}
  .td-date {{ color: #c2410c; }}
  .td-num  {{ color: #1d4ed8; }}
  .td-cat  {{ color: #15803d; font-weight: 500; }}

  /* ── Column legend ── */
  .col-legend {{
    background: #fff;
    border: 1px solid #e5e7eb;
    border-radius: 10px;
    overflow: hidden;
    box-shadow: 0 1px 3px rgba(0,0,0,.04);
    margin-bottom: 8px;
  }}
  .col-legend table {{ box-shadow: none; border: none; margin-bottom: 0; }}
  .col-legend th {{
    background: #f7f8fa;
    font-size: 12px;
    padding: 9px 14px;
    text-transform: uppercase;
    letter-spacing: .3px;
    color: #57606a;
    border-bottom: 1px solid #e5e7eb;
  }}
  .col-legend td {{ font-size: 12.5px; padding: 8px 14px; }}
  .badge {{
    display: inline-block; font-size: 11px; font-weight: 700;
    padding: 2px 8px; border-radius: 10px; white-space: nowrap;
  }}
  .badge-id   {{ background: #f3e8ff; color: #7e22ce; }}
  .badge-num  {{ background: #dbeafe; color: #1d4ed8; }}
  .badge-cat  {{ background: #dcfce7; color: #15803d; }}
  .badge-date {{ background: #fff7ed; color: #c2410c; }}

  /* ── Responsive ── */
  @media (max-width: 768px) {{
    .chart-grid      {{ grid-template-columns: 1fr; }}
    .kpi-bar         {{ grid-template-columns: repeat(2, 1fr); }}
    .findings-grid   {{ grid-template-columns: 1fr; }}
  }}
</style>
</head>
<body>

<!-- ================================================================ HEADER -->
<header>
  <h1>&#x1F6B2; Bike Sharing &#8212; Exploratory Data Analysis Results</h1>
  <p>Capital Bikeshare System &nbsp;&bull;&nbsp; Washington D.C. &nbsp;&bull;&nbsp; 2011&#8211;2012 &nbsp;&bull;&nbsp; 731 days &nbsp;&bull;&nbsp; 17,379 hourly records</p>
</header>

<!-- ================================================================ KPI BAR -->
<div class="kpi-bar">
  <div class="kpi"><div class="val">3.3M</div><div class="lbl">Total Rentals</div></div>
  <div class="kpi"><div class="val">+64.9%</div><div class="lbl">Year-over-Year Growth</div></div>
  <div class="kpi"><div class="val">4,504</div><div class="lbl">Avg Rentals / Day</div></div>
  <div class="kpi"><div class="val">17:00</div><div class="lbl">Peak Hour</div></div>
</div>

<!-- ================================================================ BODY -->
<div class="container">

  <!-- ============================================================ ABOUT DATA -->
  <div class="section-title">1. About Data</div>

  <!-- Description card -->
  <div class="about-desc">
    <h3>Capital Bikeshare System &#8212; Washington D.C. (2011&#8211;2012)</h3>
    <p>
      This dataset contains <strong>731 daily records</strong> of bike rentals logged by the Capital Bikeshare system in Washington D.C.
      It captures environmental conditions (temperature, humidity, wind speed, weather), calendar context (season, month, holiday, weekday),
      and rental counts split by user type (casual vs registered). The data covers two full years &#8212; 2011 and 2012 &#8212; and is widely
      used to study how weather, time, and urban events influence shared-mobility demand.
    </p>
    <div class="meta-pills">
      <span class="pill pill-id">&#x1F511; 1 Unique / ID column</span>
      <span class="pill pill-date">&#x1F4C5; 1 Date column</span>
      <span class="pill pill-num">&#x1F4CA; 7 Numerical columns</span>
      <span class="pill pill-cat">&#x1F3F7;&#xFE0F; 7 Categorical columns</span>
      <span class="pill" style="background:#f1f5f9;color:#475569;border:1px solid #cbd5e1;">&#x1F4C4; 731 rows &times; 16 columns</span>
      <span class="pill" style="background:#f1f5f9;color:#475569;border:1px solid #cbd5e1;">&#x1F4CD; day.csv</span>
    </div>
  </div>

  <!-- Data table (first 7 visible, rest scrollable) -->
  <div class="data-table-wrap">
    <div class="data-table-scroll" id="dataTableScroll" style="max-height:calc(7 * 37px + 44px);">
      <table class="data-tbl" id="dataTable">
        <thead>
          <tr>
            <th class="th-id">instant</th>
            <th class="th-date">dteday</th>
            <th class="th-cat">season</th>
            <th class="th-cat">yr</th>
            <th class="th-cat">mnth</th>
            <th class="th-cat">holiday</th>
            <th class="th-cat">weekday</th>
            <th class="th-cat">workingday</th>
            <th class="th-cat">weathersit</th>
            <th class="th-num">temp</th>
            <th class="th-num">atemp</th>
            <th class="th-num">hum</th>
            <th class="th-num">windspeed</th>
            <th class="th-num">casual</th>
            <th class="th-num">registered</th>
            <th class="th-num">cnt</th>
          </tr>
        </thead>
        <tbody id="dataTableBody"></tbody>
      </table>
    </div>
  </div>

  <!-- Column legend -->
  <div class="col-legend">
    <table>
      <thead>
        <tr>
          <th>Column</th>
          <th>Type</th>
          <th>Description</th>
        </tr>
      </thead>
      <tbody>
        <tr><td><strong>instant</strong></td>  <td><span class="badge badge-id">ID</span></td>        <td>Unique record index (row number).</td></tr>
        <tr><td><strong>dteday</strong></td>   <td><span class="badge badge-date">Date</span></td>     <td>Calendar date of the record (YYYY-MM-DD).</td></tr>
        <tr><td><strong>season</strong></td>   <td><span class="badge badge-cat">Categorical</span></td><td>Season: 1 = Spring, 2 = Summer, 3 = Fall, 4 = Winter.</td></tr>
        <tr><td><strong>yr</strong></td>       <td><span class="badge badge-cat">Categorical</span></td><td>Year: 0 = 2011, 1 = 2012.</td></tr>
        <tr><td><strong>mnth</strong></td>     <td><span class="badge badge-cat">Categorical</span></td><td>Month of the year: 1 (January) to 12 (December).</td></tr>
        <tr><td><strong>holiday</strong></td>  <td><span class="badge badge-cat">Categorical</span></td><td>Whether the day is a public holiday: 1 = Yes, 0 = No.</td></tr>
        <tr><td><strong>weekday</strong></td>  <td><span class="badge badge-cat">Categorical</span></td><td>Day of the week: 0 = Sunday, 1 = Monday, &#8230; 6 = Saturday.</td></tr>
        <tr><td><strong>workingday</strong></td><td><span class="badge badge-cat">Categorical</span></td><td>1 if the day is neither a weekend nor a holiday, 0 otherwise.</td></tr>
        <tr><td><strong>weathersit</strong></td><td><span class="badge badge-cat">Categorical</span></td><td>Weather situation: 1 = Clear, 2 = Mist, 3 = Light Rain/Snow, 4 = Heavy Rain/Snow.</td></tr>
        <tr><td><strong>temp</strong></td>     <td><span class="badge badge-num">Numerical</span></td> <td>Normalised temperature in Celsius (divide by 41 to get &#176;C, max 41&#176;C).</td></tr>
        <tr><td><strong>atemp</strong></td>    <td><span class="badge badge-num">Numerical</span></td> <td>Normalised &#8220;feels-like&#8221; temperature in Celsius (divide by 50, max 50&#176;C).</td></tr>
        <tr><td><strong>hum</strong></td>      <td><span class="badge badge-num">Numerical</span></td> <td>Normalised humidity (multiply by 100 to get %; max 100%).</td></tr>
        <tr><td><strong>windspeed</strong></td><td><span class="badge badge-num">Numerical</span></td> <td>Normalised wind speed (multiply by 67 to get km/h; max 67 km/h).</td></tr>
        <tr><td><strong>casual</strong></td>   <td><span class="badge badge-num">Numerical</span></td> <td>Count of rentals by non-registered (casual / one-time) users that day.</td></tr>
        <tr><td><strong>registered</strong></td><td><span class="badge badge-num">Numerical</span></td><td>Count of rentals by registered (subscribed) users that day.</td></tr>
        <tr><td><strong>cnt</strong></td>      <td><span class="badge badge-num">Numerical</span></td> <td>Total rental count for the day (casual + registered combined).</td></tr>
      </tbody>
    </table>
  </div>

  <script>
  (function() {{
    var rows = {ALL_ROWS_JSON};
    var catCols  = {{"season":1,"yr":1,"mnth":1,"holiday":1,"weekday":1,"workingday":1,"weathersit":1}};
    var numCols  = {{"temp":1,"atemp":1,"hum":1,"windspeed":1,"casual":1,"registered":1,"cnt":1}};
    var dateCols = {{"dteday":1}};
    var idCols   = {{"instant":1}};
    var cols = ["instant","dteday","season","yr","mnth","holiday","weekday","workingday","weathersit","temp","atemp","hum","windspeed","casual","registered","cnt"];

    function cellClass(col) {{
      if (idCols[col])   return "td-id";
      if (dateCols[col]) return "td-date";
      if (numCols[col])  return "td-num";
      if (catCols[col])  return "td-cat";
      return "";
    }}

    var tbody = document.getElementById("dataTableBody");
    var html  = "";
    for (var i = 0; i < rows.length; i++) {{
      html += "<tr>";
      for (var j = 0; j < cols.length; j++) {{
        var col = cols[j];
        var val = rows[i][col];
        html += '<td class="' + cellClass(col) + '">' + val + '</td>';
      }}
      html += "</tr>";
    }}
    tbody.innerHTML = html;
  }})();
  </script>

  <!-- ========================================================= DATA CLEANING -->
  <div class="section-title">2. Data Cleaning</div>

  <!-- Overall verdict -->
  <div style="background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:20px 24px;margin-bottom:20px;box-shadow:0 1px 3px rgba(0,0,0,.04);">
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:10px;">
      <span style="font-size:22px;">&#x1F9F9;</span>
      <div>
        <div style="font-size:15px;font-weight:700;color:#1f2328;">Dataset was mostly clean &#8212; 1 real issue found and fixed</div>
        <div style="font-size:13px;color:#57606a;margin-top:2px;">9 quality checks were run across both files. All passed except one: <strong>humidity = 0</strong> on a rainy day, which is physically impossible.</div>
      </div>
    </div>
    <!-- summary badges -->
    <div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:14px;">
      <span style="display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:600;padding:4px 11px;border-radius:20px;background:#dcfce7;color:#15803d;border:1px solid #86efac;">&#x2714;&#xFE0F; No missing values</span>
      <span style="display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:600;padding:4px 11px;border-radius:20px;background:#dcfce7;color:#15803d;border:1px solid #86efac;">&#x2714;&#xFE0F; No duplicates</span>
      <span style="display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:600;padding:4px 11px;border-radius:20px;background:#dcfce7;color:#15803d;border:1px solid #86efac;">&#x2714;&#xFE0F; No missing dates</span>
      <span style="display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:600;padding:4px 11px;border-radius:20px;background:#dcfce7;color:#15803d;border:1px solid #86efac;">&#x2714;&#xFE0F; All values in valid range</span>
      <span style="display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:600;padding:4px 11px;border-radius:20px;background:#dcfce7;color:#15803d;border:1px solid #86efac;">&#x2714;&#xFE0F; cnt = casual + registered</span>
      <span style="display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:600;padding:4px 11px;border-radius:20px;background:#dcfce7;color:#15803d;border:1px solid #86efac;">&#x2714;&#xFE0F; No IQR outliers in cnt</span>
      <span style="display:inline-flex;align-items:center;gap=5px;font-size:12px;font-weight:600;padding:4px 11px;border-radius:20px;background:#dcfce7;color:#15803d;border:1px solid #86efac;">&#x2714;&#xFE0F; Working day logic valid</span>
      <span style="display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:600;padding:4px 11px;border-radius:20px;background:#fef3c7;color:#92400e;border:1px solid #fcd34d;">&#x26A0;&#xFE0F; Season labels use dataset convention (not calendar)</span>
      <span style="display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:600;padding:4px 11px;border-radius:20px;background:#fee2e2;color:#991b1b;border:1px solid #fca5a5;">&#x1F527; hum = 0 found &amp; fixed (23 rows)</span>
    </div>
  </div>

  <!-- Check results table -->
  <div style="background:#fff;border:1px solid #e5e7eb;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);margin-bottom:20px;">
    <table style="margin-bottom:0;box-shadow:none;border:none;">
      <thead>
        <tr>
          <th style="width:28px;">#</th>
          <th>Check</th>
          <th>File(s)</th>
          <th>Result</th>
          <th>Action Taken</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td style="color:#57606a;">1</td>
          <td>Missing values</td>
          <td>day.csv, hour.csv</td>
          <td><span style="display:inline-block;padding:2px 9px;border-radius:10px;font-size:11px;font-weight:700;background:#dcfce7;color:#15803d;">PASS</span></td>
          <td style="color:#57606a;">None found. No action needed.</td>
        </tr>
        <tr>
          <td style="color:#57606a;">2</td>
          <td>Duplicate rows</td>
          <td>day.csv, hour.csv</td>
          <td><span style="display:inline-block;padding:2px 9px;border-radius:10px;font-size:11px;font-weight:700;background:#dcfce7;color:#15803d;">PASS</span></td>
          <td style="color:#57606a;">0 duplicates found. No action needed.</td>
        </tr>
        <tr>
          <td style="color:#57606a;">3</td>
          <td>Date continuity</td>
          <td>day.csv</td>
          <td><span style="display:inline-block;padding:2px 9px;border-radius:10px;font-size:11px;font-weight:700;background:#dcfce7;color:#15803d;">PASS</span></td>
          <td style="color:#57606a;">All 731 expected dates present. No gaps.</td>
        </tr>
        <tr>
          <td style="color:#57606a;">4</td>
          <td>Column value ranges</td>
          <td>day.csv</td>
          <td><span style="display:inline-block;padding:2px 9px;border-radius:10px;font-size:11px;font-weight:700;background:#dcfce7;color:#15803d;">PASS</span></td>
          <td style="color:#57606a;">All 14 columns within expected ranges. No action needed.</td>
        </tr>
        <tr>
          <td style="color:#57606a;">5</td>
          <td>cnt = casual + registered</td>
          <td>day.csv, hour.csv</td>
          <td><span style="display:inline-block;padding:2px 9px;border-radius:10px;font-size:11px;font-weight:700;background:#dcfce7;color:#15803d;">PASS</span></td>
          <td style="color:#57606a;">0 mismatches. Totals are consistent.</td>
        </tr>
        <tr>
          <td style="color:#57606a;">6</td>
          <td>Outliers in cnt (IQR)</td>
          <td>day.csv</td>
          <td><span style="display:inline-block;padding:2px 9px;border-radius:10px;font-size:11px;font-weight:700;background:#dcfce7;color:#15803d;">PASS</span></td>
          <td style="color:#57606a;">0 extreme outliers outside [&#8722;1,054 &ndash; 10,162] fence. No action needed.</td>
        </tr>
        <tr>
          <td style="color:#57606a;">7</td>
          <td>Working day logic</td>
          <td>day.csv</td>
          <td><span style="display:inline-block;padding:2px 9px;border-radius:10px;font-size:11px;font-weight:700;background:#dcfce7;color:#15803d;">PASS</span></td>
          <td style="color:#57606a;">No days marked workingday=1 on a weekend or holiday.</td>
        </tr>
        <tr>
          <td style="color:#57606a;">8</td>
          <td>Season vs month consistency</td>
          <td>day.csv</td>
          <td><span style="display:inline-block;padding:2px 9px;border-radius:10px;font-size:11px;font-weight:700;background:#fef3c7;color:#92400e;">NOTE</span></td>
          <td style="color:#57606a;">Dataset uses a shifted season convention (e.g. Season 1 covers Dec&#8211;Mar, not Mar&#8211;May). This is intentional and consistent &#8212; no fix needed.</td>
        </tr>
        <tr style="background:#fff8f8;">
          <td style="color:#57606a;">9</td>
          <td><strong>Humidity = 0 on a rainy day</strong></td>
          <td>day.csv, hour.csv</td>
          <td><span style="display:inline-block;padding:2px 9px;border-radius:10px;font-size:11px;font-weight:700;background:#fee2e2;color:#991b1b;">FIXED</span></td>
          <td style="color:#374151;"><strong>Imputed with median humidity</strong> for same weathersit + month.</td>
        </tr>
      </tbody>
    </table>
  </div>

  <!-- Fix detail card -->
  <div style="background:#fff;border:1px solid #e5e7eb;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);margin-bottom:20px;">
    <div style="background:#fef2f2;border-bottom:1px solid #fecaca;padding:14px 20px;display:flex;align-items:center;gap:10px;">
      <span style="font-size:18px;">&#x1F527;</span>
      <span style="font-size:14px;font-weight:700;color:#991b1b;">Fix Applied: Humidity = 0 &rarr; Median Imputation</span>
    </div>
    <div style="padding:20px 24px;">
      <p style="font-size:13px;color:#374151;margin-bottom:14px;">
        On <strong>2011-03-10</strong>, the humidity value was recorded as <strong>0.0</strong> in both files.
        The same day had <strong>weathersit = 3 (Light Rain / Scattered clouds)</strong> &#8212; making 0% humidity physically impossible.
        The surrounding days (Mar 9: 77.5%, Mar 11: 65.0%) further confirm this is a data entry error, not a real reading.
      </p>

      <!-- Before / After comparison -->
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:16px;">
        <div style="border:1px solid #fca5a5;border-radius:8px;overflow:hidden;">
          <div style="background:#fef2f2;padding:10px 14px;font-size:12px;font-weight:700;color:#991b1b;border-bottom:1px solid #fca5a5;">BEFORE (original)</div>
          <table style="margin:0;box-shadow:none;border:none;font-size:12.5px;">
            <tr><th style="background:#fef9f9;">Date</th><th style="background:#fef9f9;">hum</th><th style="background:#fef9f9;">weathersit</th><th style="background:#fef9f9;">cnt</th></tr>
            <tr><td>2011-03-09</td><td>0.7754</td><td>2 (Mist)</td><td>1,891</td></tr>
            <tr><td style="font-weight:700;color:#dc2626;">2011-03-10</td><td style="font-weight:700;color:#dc2626;">0.0000 &#x26A0;</td><td>3 (Light Rain)</td><td>623</td></tr>
            <tr><td>2011-03-11</td><td>0.6496</td><td>2 (Mist)</td><td>1,977</td></tr>
          </table>
        </div>
        <div style="border:1px solid #86efac;border-radius:8px;overflow:hidden;">
          <div style="background:#f0fdf4;padding:10px 14px;font-size:12px;font-weight:700;color:#15803d;border-bottom:1px solid #86efac;">AFTER (cleaned)</div>
          <table style="margin:0;box-shadow:none;border:none;font-size:12.5px;">
            <tr><th style="background:#f9fef9;">Date</th><th style="background:#f9fef9;">hum</th><th style="background:#f9fef9;">weathersit</th><th style="background:#f9fef9;">cnt</th></tr>
            <tr><td>2011-03-09</td><td>0.7754</td><td>2 (Mist)</td><td>1,891</td></tr>
            <tr><td style="font-weight:700;color:#15803d;">2011-03-10</td><td style="font-weight:700;color:#15803d;">0.9183 &#x2714;</td><td>3 (Light Rain)</td><td>623</td></tr>
            <tr><td>2011-03-11</td><td>0.6496</td><td>2 (Mist)</td><td>1,977</td></tr>
          </table>
        </div>
      </div>

      <!-- Fix summary table -->
      <table style="margin:0;box-shadow:none;border:1px solid #e5e7eb;font-size:12.5px;">
        <tr><th style="background:#f7f8fa;width:160px;">File</th><th style="background:#f7f8fa;">Rows Fixed</th><th style="background:#f7f8fa;">Date</th><th style="background:#f7f8fa;">Before</th><th style="background:#f7f8fa;">After (median)</th><th style="background:#f7f8fa;">Method</th></tr>
        <tr>
          <td>day.csv</td><td>1</td><td>2011-03-10</td>
          <td style="color:#dc2626;font-weight:700;">0.0000</td>
          <td style="color:#15803d;font-weight:700;">0.9183</td>
          <td>Median hum: weathersit=3 &amp; month=Mar</td>
        </tr>
        <tr>
          <td>hour.csv</td><td>22</td><td>2011-03-10 (all hours)</td>
          <td style="color:#dc2626;font-weight:700;">0.00</td>
          <td style="color:#15803d;font-weight:700;">0.93</td>
          <td>Median hum: weathersit=3 &amp; month=Mar</td>
        </tr>
      </table>
    </div>
  </div>

  <!-- ===================================================== DATA DISTRIBUTION -->
  <div class="section-title">3. Data Distribution</div>

  <!-- Legend -->
  <div style="background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:16px 20px;margin-bottom:20px;box-shadow:0 1px 3px rgba(0,0,0,.04);display:flex;flex-wrap:wrap;align-items:center;gap:16px;">
    <span style="font-size:13px;font-weight:600;color:#57606a;">Column type:</span>
    <span style="display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:600;padding:3px 10px;border-radius:12px;background:#f3e8ff;color:#7e22ce;border:1px solid #d8b4fe;">&#x1F511; ID</span>
    <span style="display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:600;padding:3px 10px;border-radius:12px;background:#fff7ed;color:#c2410c;border:1px solid #fdba74;">&#x1F4C5; Date</span>
    <span style="display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:600;padding:3px 10px;border-radius:12px;background:#dbeafe;color:#1d4ed8;border:1px solid #93c5fd;">&#x1F4CA; Numerical</span>
    <span style="display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:600;padding:3px 10px;border-radius:12px;background:#dcfce7;color:#15803d;border:1px solid #86efac;">&#x1F3F7;&#xFE0F; Categorical</span>
    <span style="font-size:12px;color:#57606a;margin-left:4px;">Each card shows: <strong>Histogram or Bar chart</strong> (left) + <strong>Box plot</strong> (right)</span>
  </div>

  <!-- Distribution cards grid -->
  <div style="display:grid;grid-template-columns:repeat(2,1fr);gap:20px;margin-bottom:8px;">

    <!-- instant -->
    <div style="background:#fff;border:1px solid #d8b4fe;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);">
      <div style="display:flex;align-items:center;gap:8px;padding:11px 16px;background:#faf5ff;border-bottom:1px solid #d8b4fe;">
        <span style="font-size:11px;font-weight:700;padding:2px 8px;border-radius:10px;background:#f3e8ff;color:#7e22ce;border:1px solid #d8b4fe;">ID</span>
        <span style="font-size:13px;font-weight:700;">instant</span>
        <span style="font-size:11px;color:#57606a;margin-left:auto;">Record Index</span>
      </div>
      <img src="data:image/png;base64,{{d['instant']}}" style="width:100%;display:block;" alt="instant distribution">
      <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">Uniform &#8212; just a row counter, not meaningful for analysis.</div>
    </div>

    <!-- season -->
    <div style="background:#fff;border:1px solid #86efac;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);">
      <div style="display:flex;align-items:center;gap:8px;padding:11px 16px;background:#f0fdf4;border-bottom:1px solid #86efac;">
        <span style="font-size:11px;font-weight:700;padding:2px 8px;border-radius:10px;background:#dcfce7;color:#15803d;border:1px solid #86efac;">Categorical</span>
        <span style="font-size:13px;font-weight:700;">season</span>
        <span style="font-size:11px;color:#57606a;margin-left:auto;">Season</span>
      </div>
      <img src="data:image/png;base64,{{d['season']}}" style="width:100%;display:block;" alt="season distribution">
      <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">Balanced &#8212; each of 4 seasons appears roughly equally (~182&#8211;184 days). Fall &amp; Summer have slightly higher rentals.</div>
    </div>

    <!-- yr -->
    <div style="background:#fff;border:1px solid #86efac;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);">
      <div style="display:flex;align-items:center;gap:8px;padding:11px 16px;background:#f0fdf4;border-bottom:1px solid #86efac;">
        <span style="font-size:11px;font-weight:700;padding:2px 8px;border-radius:10px;background:#dcfce7;color:#15803d;border:1px solid #86efac;">Categorical</span>
        <span style="font-size:13px;font-weight:700;">yr</span>
        <span style="font-size:11px;color:#57606a;margin-left:auto;">Year</span>
      </div>
      <img src="data:image/png;base64,{{d['yr']}}" style="width:100%;display:block;" alt="yr distribution">
      <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">Binary &#8212; 365 days in 2011, 366 in 2012. Rentals in 2012 are significantly higher (+64.9%).</div>
    </div>

    <!-- mnth -->
    <div style="background:#fff;border:1px solid #86efac;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);">
      <div style="display:flex;align-items:center;gap:8px;padding:11px 16px;background:#f0fdf4;border-bottom:1px solid #86efac;">
        <span style="font-size:11px;font-weight:700;padding:2px 8px;border-radius:10px;background:#dcfce7;color:#15803d;border:1px solid #86efac;">Categorical</span>
        <span style="font-size:13px;font-weight:700;">mnth</span>
        <span style="font-size:11px;color:#57606a;margin-left:auto;">Month</span>
      </div>
      <img src="data:image/png;base64,{{d['mnth']}}" style="width:100%;display:block;" alt="mnth distribution">
      <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">Near-uniform &#8212; each month appears ~60&#8211;61 times. Mid-year months (May&#8211;Sep) show higher rental counts.</div>
    </div>

    <!-- holiday -->
    <div style="background:#fff;border:1px solid #86efac;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);">
      <div style="display:flex;align-items:center;gap:8px;padding:11px 16px;background:#f0fdf4;border-bottom:1px solid #86efac;">
        <span style="font-size:11px;font-weight:700;padding:2px 8px;border-radius:10px;background:#dcfce7;color:#15803d;border:1px solid #86efac;">Categorical</span>
        <span style="font-size:13px;font-weight:700;">holiday</span>
        <span style="font-size:11px;color:#57606a;margin-left:auto;">Holiday</span>
      </div>
      <img src="data:image/png;base64,{{d['holiday']}}" style="width:100%;display:block;" alt="holiday distribution">
      <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">Heavily skewed &#8212; only 21 days (2.9%) are holidays. Holidays slightly reduce rentals vs. regular weekdays.</div>
    </div>

    <!-- weekday -->
    <div style="background:#fff;border:1px solid #86efac;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);">
      <div style="display:flex;align-items:center;gap:8px;padding:11px 16px;background:#f0fdf4;border-bottom:1px solid #86efac;">
        <span style="font-size:11px;font-weight:700;padding:2px 8px;border-radius:10px;background:#dcfce7;color:#15803d;border:1px solid #86efac;">Categorical</span>
        <span style="font-size:13px;font-weight:700;">weekday</span>
        <span style="font-size:11px;color:#57606a;margin-left:auto;">Day of Week</span>
      </div>
      <img src="data:image/png;base64,{{d['weekday']}}" style="width:100%;display:block;" alt="weekday distribution">
      <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">Perfectly balanced &#8212; each weekday appears exactly ~104&#8211;105 times across 2 years.</div>
    </div>

    <!-- workingday -->
    <div style="background:#fff;border:1px solid #86efac;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);">
      <div style="display:flex;align-items:center;gap:8px;padding:11px 16px;background:#f0fdf4;border-bottom:1px solid #86efac;">
        <span style="font-size:11px;font-weight:700;padding:2px 8px;border-radius:10px;background:#dcfce7;color:#15803d;border:1px solid #86efac;">Categorical</span>
        <span style="font-size:13px;font-weight:700;">workingday</span>
        <span style="font-size:11px;color:#57606a;margin-left:auto;">Working Day</span>
      </div>
      <img src="data:image/png;base64,{{d['workingday']}}" style="width:100%;display:block;" alt="workingday distribution">
      <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">Skewed &#8212; ~68% of days are working days. Working days drive higher overall rentals due to commuters.</div>
    </div>

    <!-- weathersit -->
    <div style="background:#fff;border:1px solid #86efac;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);">
      <div style="display:flex;align-items:center;gap:8px;padding:11px 16px;background:#f0fdf4;border-bottom:1px solid #86efac;">
        <span style="font-size:11px;font-weight:700;padding:2px 8px;border-radius:10px;background:#dcfce7;color:#15803d;border:1px solid #86efac;">Categorical</span>
        <span style="font-size:13px;font-weight:700;">weathersit</span>
        <span style="font-size:11px;color:#57606a;margin-left:auto;">Weather Situation</span>
      </div>
      <img src="data:image/png;base64,{{d['weathersit']}}" style="width:100%;display:block;" alt="weathersit distribution">
      <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">Right-skewed &#8212; 63% Clear, 34% Mist/Cloudy, 3% Light Rain/Snow. No Heavy Rain days in daily data.</div>
    </div>

    <!-- temp -->
    <div style="background:#fff;border:1px solid #93c5fd;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);">
      <div style="display:flex;align-items:center;gap:8px;padding:11px 16px;background:#eff6ff;border-bottom:1px solid #93c5fd;">
        <span style="font-size:11px;font-weight:700;padding:2px 8px;border-radius:10px;background:#dbeafe;color:#1d4ed8;border:1px solid #93c5fd;">Numerical</span>
        <span style="font-size:13px;font-weight:700;">temp</span>
        <span style="font-size:11px;color:#57606a;margin-left:auto;">Temperature (normalised)</span>
      </div>
      <img src="data:image/png;base64,{{d['temp']}}" style="width:100%;display:block;" alt="temp distribution">
      <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">Near-normal / slight bimodal &#8212; peaks around 0.3 (cool) and 0.6 (warm). Warm days drive more rentals.</div>
    </div>

    <!-- atemp -->
    <div style="background:#fff;border:1px solid #93c5fd;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);">
      <div style="display:flex;align-items:center;gap:8px;padding:11px 16px;background:#eff6ff;border-bottom:1px solid #93c5fd;">
        <span style="font-size:11px;font-weight:700;padding:2px 8px;border-radius:10px;background:#dbeafe;color:#1d4ed8;border:1px solid #93c5fd;">Numerical</span>
        <span style="font-size:13px;font-weight:700;">atemp</span>
        <span style="font-size:11px;color:#57606a;margin-left:auto;">Feels-Like Temp</span>
      </div>
      <img src="data:image/png;base64,{{d['atemp']}}" style="width:100%;display:block;" alt="atemp distribution">
      <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">Very similar to temp &#8212; high correlation. Near-normal distribution with slight right skew.</div>
    </div>

    <!-- hum -->
    <div style="background:#fff;border:1px solid #93c5fd;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);">
      <div style="display:flex;align-items:center;gap:8px;padding:11px 16px;background:#eff6ff;border-bottom:1px solid #93c5fd;">
        <span style="font-size:11px;font-weight:700;padding:2px 8px;border-radius:10px;background:#dbeafe;color:#1d4ed8;border:1px solid #93c5fd;">Numerical</span>
        <span style="font-size:13px;font-weight:700;">hum</span>
        <span style="font-size:11px;color:#57606a;margin-left:auto;">Humidity (normalised)</span>
      </div>
      <img src="data:image/png;base64,{{d['hum']}}" style="width:100%;display:block;" alt="hum distribution">
      <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">Left-skewed &#8212; most days cluster between 0.5&#8211;0.8 (50&#8211;80%). Very low humidity days are rare outliers.</div>
    </div>

    <!-- windspeed -->
    <div style="background:#fff;border:1px solid #93c5fd;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);">
      <div style="display:flex;align-items:center;gap:8px;padding:11px 16px;background:#eff6ff;border-bottom:1px solid #93c5fd;">
        <span style="font-size:11px;font-weight:700;padding:2px 8px;border-radius:10px;background:#dbeafe;color:#1d4ed8;border:1px solid #93c5fd;">Numerical</span>
        <span style="font-size:13px;font-weight:700;">windspeed</span>
        <span style="font-size:11px;color:#57606a;margin-left:auto;">Wind Speed (normalised)</span>
      </div>
      <img src="data:image/png;base64,{{d['windspeed']}}" style="width:100%;display:block;" alt="windspeed distribution">
      <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">Right-skewed &#8212; most days have low-to-moderate wind. High wind days are rare and reduce rentals.</div>
    </div>

    <!-- casual -->
    <div style="background:#fff;border:1px solid #93c5fd;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);">
      <div style="display:flex;align-items:center;gap:8px;padding:11px 16px;background:#eff6ff;border-bottom:1px solid #93c5fd;">
        <span style="font-size:11px;font-weight:700;padding:2px 8px;border-radius:10px;background:#dbeafe;color:#1d4ed8;border:1px solid #93c5fd;">Numerical</span>
        <span style="font-size:13px;font-weight:700;">casual</span>
        <span style="font-size:11px;color:#57606a;margin-left:auto;">Casual Rentals</span>
      </div>
      <img src="data:image/png;base64,{{d['casual']}}" style="width:100%;display:block;" alt="casual distribution">
      <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">Strongly right-skewed &#8212; most days have low casual counts; a few warm weekend days spike high. High outlier presence.</div>
    </div>

    <!-- registered -->
    <div style="background:#fff;border:1px solid #93c5fd;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);">
      <div style="display:flex;align-items:center;gap:8px;padding:11px 16px;background:#eff6ff;border-bottom:1px solid #93c5fd;">
        <span style="font-size:11px;font-weight:700;padding:2px 8px;border-radius:10px;background:#dbeafe;color:#1d4ed8;border:1px solid #93c5fd;">Numerical</span>
        <span style="font-size:13px;font-weight:700;">registered</span>
        <span style="font-size:11px;color:#57606a;margin-left:auto;">Registered Rentals</span>
      </div>
      <img src="data:image/png;base64,{{d['registered']}}" style="width:100%;display:block;" alt="registered distribution">
      <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">Near-normal &#8212; centred around 3,500&#8211;4,000. Much less skewed than casual. Registered users ride consistently.</div>
    </div>

    <!-- cnt -->
    <div style="background:#fff;border:1px solid #93c5fd;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);grid-column:1/-1;">
      <div style="display:flex;align-items:center;gap:8px;padding:11px 16px;background:#eff6ff;border-bottom:1px solid #93c5fd;">
        <span style="font-size:11px;font-weight:700;padding:2px 8px;border-radius:10px;background:#dbeafe;color:#1d4ed8;border:1px solid #93c5fd;">Numerical</span>
        <span style="font-size:13px;font-weight:700;">cnt</span>
        <span style="font-size:11px;color:#57606a;margin-left:auto;">Total Rentals &#8212; Target Variable</span>
      </div>
      <img src="data:image/png;base64,{{d['cnt']}}" style="width:100%;display:block;" alt="cnt distribution">
      <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">Near-normal with slight right skew &#8212; centred ~4,500. Reflects the dominant registered user pattern. This is the main target variable.</div>
    </div>

  </div>

  <!-- CHARTS -->
  <div class="section-title">4. Charts</div>
  <div class="chart-grid">

    <div class="chart-card full">
      <div class="card-title">&#x1F4C8;&nbsp; Monthly Rental Trend (2011&#8211;2012)</div>
      <img src="data:image/png;base64,{t}" alt="Monthly Trend">
    </div>

    <div class="chart-card">
      <div class="card-title">&#x1F342;&nbsp; Seasonal &amp; Monthly Patterns</div>
      <img src="data:image/png;base64,{s}" alt="Seasonal Patterns">
    </div>

    <div class="chart-card">
      <div class="card-title">&#x1F321;&#xFE0F;&nbsp; Weather Impact on Rentals</div>
      <img src="data:image/png;base64,{w}" alt="Weather Impact">
    </div>

    <div class="chart-card">
      <div class="card-title">&#x23F0;&nbsp; Peak Hours of the Day</div>
      <img src="data:image/png;base64,{p}" alt="Peak Hours">
    </div>

    <div class="chart-card">
      <div class="card-title">&#x1F4C5;&nbsp; Workday vs Weekend Hourly Profile</div>
      <img src="data:image/png;base64,{wd}" alt="Workday vs Weekend">
    </div>

    <div class="chart-card">
      <div class="card-title">&#x1F465;&nbsp; Casual vs Registered Users</div>
      <img src="data:image/png;base64,{u}" alt="User Types">
    </div>

    <div class="chart-card">
      <div class="card-title">&#x1F389;&nbsp; Holiday &amp; Weekday Effect</div>
      <img src="data:image/png;base64,{h}" alt="Holiday Effect">
    </div>

    <div class="chart-card">
      <div class="card-title">&#x1F517;&nbsp; Correlation Heatmap</div>
      <img src="data:image/png;base64,{c}" alt="Correlation Heatmap">
    </div>

  </div>

  <!-- ====================================================== DATA CORRELATION -->
  <div class="section-title">5. Data Correlation</div>

  <!-- Intro card -->
  <div style="background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:18px 22px;margin-bottom:20px;box-shadow:0 1px 3px rgba(0,0,0,.04);">
    <p style="font-size:13px;color:#374151;margin-bottom:10px;">
      Correlation measures how strongly one column moves together with another.
      A value of <strong>+1.0</strong> means they move perfectly together; <strong>&#8722;1.0</strong> means they move in opposite directions; <strong>0</strong> means no linear relationship.
      All charts below use <strong>Pearson correlation</strong> on the numerical columns of <code>day_clean.csv</code>.
    </p>
    <div style="display:flex;flex-wrap:wrap;gap:10px;">
      <span style="display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:600;padding:3px 10px;border-radius:12px;background:#dcfce7;color:#15803d;border:1px solid #86efac;">&#x2191; Strong positive: registered (+0.95)</span>
      <span style="display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:600;padding:3px 10px;border-radius:12px;background:#dcfce7;color:#15803d;border:1px solid #86efac;">&#x2191; Strong positive: casual (+0.67)</span>
      <span style="display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:600;padding:3px 10px;border-radius:12px;background:#dcfce7;color:#15803d;border:1px solid #86efac;">&#x2191; Moderate positive: temp (+0.63)</span>
      <span style="display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:600;padding:3px 10px;border-radius:12px;background:#fee2e2;color:#991b1b;border:1px solid #fca5a5;">&#x2193; Weak negative: windspeed (&#8722;0.24)</span>
      <span style="display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:600;padding:3px 10px;border-radius:12px;background:#fee2e2;color:#991b1b;border:1px solid #fca5a5;">&#x2193; Weak negative: humidity (&#8722;0.12)</span>
    </div>
  </div>

  <!-- Chart 1: Heatmap + Ranked bar side by side -->
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:20px;">

    <div style="background:#fff;border:1px solid #e5e7eb;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);">
      <div style="padding:11px 16px;background:#f7f8fa;border-bottom:1px solid #e5e7eb;font-size:13px;font-weight:700;">&#x1F321;&#xFE0F;&nbsp; Full Correlation Heatmap</div>
      <img src="data:image/png;base64,{{cr_heatmap}}" style="width:100%;display:block;" alt="Correlation Heatmap">
      <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">
        Each cell shows the Pearson r between two columns. Red = positive, Green = negative. <strong>temp &amp; atemp are almost identical (r=0.99)</strong> &#8212; they carry the same information.
      </div>
    </div>

    <div style="background:#fff;border:1px solid #e5e7eb;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);">
      <div style="padding:11px 16px;background:#f7f8fa;border-bottom:1px solid #e5e7eb;font-size:13px;font-weight:700;">&#x1F4CA;&nbsp; Feature Correlations with Total Rentals (ranked)</div>
      <img src="data:image/png;base64,{{cr_ranked}}" style="width:100%;display:block;" alt="Ranked Correlations">
      <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">
        Registered users have by far the strongest influence (+0.95). Temperature is next (+0.63). Wind and humidity have weak negative effects.
      </div>
    </div>

  </div>

  <!-- Chart 2: Scatter grid (all features vs cnt) -->
  <div style="background:#fff;border:1px solid #e5e7eb;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);margin-bottom:20px;">
    <div style="padding:11px 16px;background:#f7f8fa;border-bottom:1px solid #e5e7eb;font-size:13px;font-weight:700;">&#x1F4C8;&nbsp; Scatter Plots: Every Feature vs Total Rentals (with trend line)</div>
    <img src="data:image/png;base64,{{cr_scatter}}" style="width:100%;display:block;" alt="Scatter grid">
    <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">
      Each panel shows one feature on the x-axis and total rentals (cnt) on the y-axis. The dashed black line is the linear trend. Steeper upward slope = stronger positive effect. Notice that <strong>registered rentals</strong> form the tightest, most linear relationship with cnt.
    </div>
  </div>

  <!-- Chart 3 + 4 side by side -->
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:20px;">

    <div style="background:#fff;border:1px solid #e5e7eb;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);">
      <div style="padding:11px 16px;background:#f7f8fa;border-bottom:1px solid #e5e7eb;font-size:13px;font-weight:700;">&#x1F465;&nbsp; Casual vs Registered (coloured by Temperature)</div>
      <img src="data:image/png;base64,{{cr_cas_reg}}" style="width:100%;display:block;" alt="Casual vs Registered">
      <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">
        Moderate positive correlation (r=+0.40). Warmer days (green dots) tend to push both user types higher. Cold days (red) cluster in the bottom-left.
      </div>
    </div>

    <!-- Correlation table -->
    <div style="background:#fff;border:1px solid #e5e7eb;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);">
      <div style="padding:11px 16px;background:#f7f8fa;border-bottom:1px solid #e5e7eb;font-size:13px;font-weight:700;">&#x1F4CB;&nbsp; Correlation Matrix (numerical values)</div>
      <div style="overflow-x:auto;">
        <table style="margin:0;box-shadow:none;border:none;font-size:12px;min-width:100%;">
          <thead>
            <tr>
              <th style="background:#f7f8fa;padding:8px 10px;"></th>
              <th style="background:#f7f8fa;padding:8px 10px;">temp</th>
              <th style="background:#f7f8fa;padding:8px 10px;">atemp</th>
              <th style="background:#f7f8fa;padding:8px 10px;">hum</th>
              <th style="background:#f7f8fa;padding:8px 10px;">wind</th>
              <th style="background:#f7f8fa;padding:8px 10px;">casual</th>
              <th style="background:#f7f8fa;padding:8px 10px;">regist.</th>
              <th style="background:#f7f8fa;padding:8px 10px;font-weight:800;color:#1d4ed8;">cnt</th>
            </tr>
          </thead>
          <tbody id="corrTableBody">
            <tr><td style="font-weight:700;white-space:nowrap;">temp</td><td>1.00</td><td style="color:#15803d;font-weight:700;">0.99</td><td>0.12</td><td style="color:#991b1b;">&#8722;0.16</td><td style="color:#15803d;">0.54</td><td style="color:#15803d;">0.54</td><td style="color:#1d4ed8;font-weight:700;">0.63</td></tr>
            <tr><td style="font-weight:700;white-space:nowrap;">atemp</td><td style="color:#15803d;font-weight:700;">0.99</td><td>1.00</td><td>0.14</td><td style="color:#991b1b;">&#8722;0.18</td><td style="color:#15803d;">0.54</td><td style="color:#15803d;">0.54</td><td style="color:#1d4ed8;font-weight:700;">0.63</td></tr>
            <tr><td style="font-weight:700;white-space:nowrap;">hum</td><td>0.12</td><td>0.14</td><td>1.00</td><td style="color:#991b1b;">&#8722;0.24</td><td style="color:#991b1b;">&#8722;0.09</td><td style="color:#991b1b;">&#8722;0.11</td><td style="color:#991b1b;font-weight:700;">&#8722;0.12</td></tr>
            <tr><td style="font-weight:700;white-space:nowrap;">wind</td><td style="color:#991b1b;">&#8722;0.16</td><td style="color:#991b1b;">&#8722;0.18</td><td style="color:#991b1b;">&#8722;0.24</td><td>1.00</td><td style="color:#991b1b;">&#8722;0.17</td><td style="color:#991b1b;">&#8722;0.22</td><td style="color:#991b1b;font-weight:700;">&#8722;0.24</td></tr>
            <tr><td style="font-weight:700;white-space:nowrap;">casual</td><td style="color:#15803d;">0.54</td><td style="color:#15803d;">0.54</td><td style="color:#991b1b;">&#8722;0.09</td><td style="color:#991b1b;">&#8722;0.17</td><td>1.00</td><td style="color:#15803d;">0.40</td><td style="color:#1d4ed8;font-weight:700;">0.67</td></tr>
            <tr><td style="font-weight:700;white-space:nowrap;">regist.</td><td style="color:#15803d;">0.54</td><td style="color:#15803d;">0.54</td><td style="color:#991b1b;">&#8722;0.11</td><td style="color:#991b1b;">&#8722;0.22</td><td style="color:#15803d;">0.40</td><td>1.00</td><td style="color:#1d4ed8;font-weight:700;">0.95</td></tr>
            <tr style="background:#eff6ff;"><td style="font-weight:800;white-space:nowrap;color:#1d4ed8;">cnt</td><td style="color:#1d4ed8;font-weight:700;">0.63</td><td style="color:#1d4ed8;font-weight:700;">0.63</td><td style="color:#991b1b;font-weight:700;">&#8722;0.12</td><td style="color:#991b1b;font-weight:700;">&#8722;0.24</td><td style="color:#1d4ed8;font-weight:700;">0.67</td><td style="color:#1d4ed8;font-weight:700;">0.95</td><td style="font-weight:800;">1.00</td></tr>
          </tbody>
        </table>
      </div>
      <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">
        Blue = positive correlation with cnt. Red = negative. <strong>temp &amp; atemp are nearly identical</strong> &#8212; consider dropping one to avoid multicollinearity in any model.
      </div>
    </div>

  </div>

  <!-- Chart 5: Pairplot -->
  <div style="background:#fff;border:1px solid #e5e7eb;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.04);margin-bottom:20px;">
    <div style="padding:11px 16px;background:#f7f8fa;border-bottom:1px solid #e5e7eb;font-size:13px;font-weight:700;">&#x1F9E9;&nbsp; Pairplot &#8212; All Pairs of Key Numerical Columns</div>
    <img src="data:image/png;base64,{{cr_pairplot}}" style="width:100%;display:block;" alt="Pairplot">
    <div style="padding:10px 16px;font-size:12px;color:#374151;border-top:1px solid #f0f2f5;background:#fafbfc;">
      Diagonal = KDE distribution of each column. Off-diagonal = scatter plot of every pair. The <strong>registered vs cnt</strong> panel (bottom-right area) shows the tightest linear cluster, confirming it is the dominant driver.
    </div>
  </div>

  <!-- KEY FINDINGS -->
  <div class="section-title">6. Key Findings</div>
  <div class="findings-grid">

    <div class="finding">
      <div class="icon">&#x1F4C8;</div>
      <h3>Strong Growth</h3>
      <p>Rentals grew <strong>+64.9%</strong> from 1.24M (2011) to 2.05M (2012). A clear seasonal wave repeats both years.</p>
    </div>

    <div class="finding">
      <div class="icon">&#x1F342;</div>
      <h3>Fall is Busiest</h3>
      <p>Fall averages <strong>5,644 rentals/day</strong> &#8212; the highest of all seasons. Spring is slowest at 3,152/day.</p>
    </div>

    <div class="finding">
      <div class="icon">&#x1F321;&#xFE0F;</div>
      <h3>Temperature Drives Demand</h3>
      <p>Temperature has the strongest correlation with rentals (<strong>+0.627</strong>). Warmer days = more riders.</p>
    </div>

    <div class="finding">
      <div class="icon">&#x23F0;</div>
      <h3>Commuter Peak at 17:00</h3>
      <p>Busiest hour is <strong>5 PM (461 avg rentals)</strong>. Workdays: dual peaks 8 AM &amp; 5 PM. Weekends: midday peak.</p>
    </div>

    <div class="finding">
      <div class="icon">&#x1F465;</div>
      <h3>Registered Users Dominate</h3>
      <p><strong>81.2%</strong> of all rentals are by registered users. Casual users spike on weekends and in summer.</p>
    </div>

    <div class="finding">
      <div class="icon">&#x1F4C5;</div>
      <h3>Primarily a Commuter Service</h3>
      <p>Working days average more rentals than weekends, confirming the system is used mainly for commuting.</p>
    </div>

  </div>

  <!-- DESCRIPTIVE STATISTICS -->
  <div class="section-title">7. Descriptive Statistics</div>
  <table>
    <thead>
      <tr><th>Metric</th><th>Mean</th><th>Min</th><th>Median</th><th>Max</th></tr>
    </thead>
    <tbody>
      <tr><td>Temperature (&#176;C)</td><td>20.3</td><td>2.4</td><td>20.4</td><td>35.3</td></tr>
      <tr><td>Humidity (%)</td><td>62.8</td><td>0.0</td><td>62.7</td><td>97.3</td></tr>
      <tr><td>Wind Speed (km/h)</td><td>12.8</td><td>1.5</td><td>12.1</td><td>34.0</td></tr>
      <tr><td>Casual Rentals / Day</td><td>848</td><td>2</td><td>713</td><td>3,410</td></tr>
      <tr><td>Registered Rentals / Day</td><td>3,656</td><td>20</td><td>3,662</td><td>6,946</td></tr>
      <tr><td><strong>Total Rentals / Day</strong></td><td><strong>4,504</strong></td><td><strong>22</strong></td><td><strong>4,548</strong></td><td><strong>8,714</strong></td></tr>
    </tbody>
  </table>

  <!-- CORRELATIONS -->
  <div class="section-title">8. Correlations with Total Rentals</div>
  <table>
    <thead>
      <tr><th>Variable</th><th>Correlation</th><th>Direction</th><th>Strength</th></tr>
    </thead>
    <tbody>
      <tr><td>Temperature</td><td class="pos">+0.627</td><td>&#8593; Positive</td><td>Strong</td></tr>
      <tr><td>Registered Users</td><td class="pos">+0.946</td><td>&#8593; Positive</td><td>Very Strong</td></tr>
      <tr><td>Casual Users</td><td class="pos">+0.694</td><td>&#8593; Positive</td><td>Strong</td></tr>
      <tr><td>Wind Speed</td><td class="neg">&#8722;0.235</td><td>&#8595; Negative</td><td>Weak</td></tr>
      <tr><td>Humidity</td><td class="neg">&#8722;0.101</td><td>&#8595; Negative</td><td>Very Weak</td></tr>
    </tbody>
  </table>

  <!-- RECOMMENDATIONS -->
  <div class="section-title">9. Business Recommendations</div>
  <ul class="rec-list">
    <li>
      <div class="num">1</div>
      <div class="txt">
        <strong>Increase bike availability in Sept&#8211;Oct</strong>
        <span>Peak demand season &#8212; ensure maximum fleet on road during Fall.</span>
      </div>
    </li>
    <li>
      <div class="num">2</div>
      <div class="txt">
        <strong>Pre-position bikes near commuter hubs before 8 AM &amp; 5 PM</strong>
        <span>Working days have sharp demand spikes &#8212; rebalance fleet overnight.</span>
      </div>
    </li>
    <li>
      <div class="num">3</div>
      <div class="txt">
        <strong>Launch membership drives targeting casual summer riders</strong>
        <span>81% of rides are by registered users &#8212; casual riders are a conversion opportunity.</span>
      </div>
    </li>
    <li>
      <div class="num">4</div>
      <div class="txt">
        <strong>Use weather forecasts to dynamically adjust fleet size</strong>
        <span>Temperature strongly predicts demand &#8212; integrate forecast data into daily operations.</span>
      </div>
    </li>
    <li>
      <div class="num">5</div>
      <div class="txt">
        <strong>Reduce fleet on-road during heavy rain/snow</strong>
        <span>Bad weather shows significantly lower demand &#8212; save on maintenance costs.</span>
      </div>
    </li>
  </ul>

</div>
<!-- ================================================================ FOOTER -->
<footer>Made with IBM Bob</footer>

</body>
</html>"""

out = os.path.join(ROOT, "Bike_Sharing_Report.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(HTML)

print(f"Saved  : {out}")
print(f"Size   : {os.path.getsize(out)/1024:.1f} KB")
