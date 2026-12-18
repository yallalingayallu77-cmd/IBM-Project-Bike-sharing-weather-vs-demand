"""
build_html.py
Reads all 8 chart PNGs from ./output/, encodes them as base64,
and writes a self-contained results.html to ./output/results.html
"""
import base64, os

OUTPUT = os.path.join(os.path.dirname(__file__), "output")

def b64img(fname):
    with open(os.path.join(OUTPUT, fname), "rb") as f:
        return base64.b64encode(f.read()).decode()

imgs = {
    "trend":    b64img("01_monthly_trend.png"),
    "seasonal": b64img("02_seasonal_patterns.png"),
    "weather":  b64img("03_weather_impact.png"),
    "peaks":    b64img("04_peak_hours.png"),
    "workday":  b64img("05_hourly_workday_vs_weekend.png"),
    "users":    b64img("06_casual_vs_registered.png"),
    "holiday":  b64img("07_holiday_weekday.png"),
    "corr":     b64img("08_correlation_heatmap.png"),
}

def img_tag(key, alt):
    return f'<img src="data:image/png;base64,{imgs[key]}" alt="{alt}" style="width:100%;display:block">'

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Bike Sharing — Analysis Results</title>
<style>
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:-apple-system,"Segoe UI",system-ui,sans-serif;font-size:14px;line-height:1.6;background:#f0f2f5;color:#1f2328}}
header{{background:#1f2328;color:#fff;padding:28px 32px}}
header h1{{font-size:22px;font-weight:700;margin-bottom:4px}}
header p{{font-size:13px;color:#9ca3af}}
.kpi-bar{{display:grid;grid-template-columns:repeat(4,1fr);background:#fff;border-bottom:2px solid #e5e7eb}}
.kpi{{text-align:center;padding:18px 10px;border-right:1px solid #e5e7eb}}
.kpi:last-child{{border-right:none}}
.kpi .val{{font-size:26px;font-weight:700;color:#3b82d4}}
.kpi .lbl{{font-size:11px;color:#57606a;margin-top:2px}}
.container{{max-width:1100px;margin:0 auto;padding:28px 20px 60px}}
.section-title{{font-size:16px;font-weight:700;margin:32px 0 14px;padding-left:12px;border-left:4px solid #3b82d4}}
.chart-grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:20px}}
.chart-card{{background:#fff;border:1px solid #e5e7eb;border-radius:8px;overflow:hidden}}
.chart-card .card-title{{font-size:13px;font-weight:600;padding:12px 16px;background:#f7f8fa;border-bottom:1px solid #e5e7eb}}
.chart-full{{grid-column:1/-1}}
.findings-grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:16px;margin-bottom:8px}}
.finding{{background:#fff;border:1px solid #e5e7eb;border-radius:8px;padding:16px}}
.finding .icon{{font-size:20px;margin-bottom:6px}}
.finding h3{{font-size:13px;font-weight:700;margin-bottom:6px;color:#3b82d4}}
.finding p{{font-size:13px;color:#374151}}
table{{width:100%;border-collapse:collapse;background:#fff;border-radius:8px;overflow:hidden;border:1px solid #e5e7eb;margin-bottom:8px}}
th{{background:#f7f8fa;padding:10px 14px;text-align:left;font-size:13px;font-weight:600;border-bottom:1px solid #e5e7eb}}
td{{padding:9px 14px;font-size:13px;border-bottom:1px solid #f0f2f5}}
tr:last-child td{{border-bottom:none}}
.pos{{color:#15803d;font-weight:600}}
.neg{{color:#dc2626;font-weight:600}}
.rec-list{{list-style:none;padding:0}}
.rec-list li{{background:#fff;border:1px solid #e5e7eb;border-radius:8px;padding:14px 16px;margin-bottom:10px;display:flex;gap:12px;align-items:flex-start}}
.num{{background:#3b82d4;color:#fff;border-radius:50%;width:24px;height:24px;min-width:24px;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:700;margin-top:1px}}
.txt strong{{display:block;font-size:13px;margin-bottom:2px}}
.txt span{{font-size:12px;color:#57606a}}
footer{{text-align:center;font-size:12px;color:#9ca3af;border-top:1px solid #e5e7eb;padding:18px;background:#fff;margin-top:40px}}
@media(max-width:640px){{.chart-grid{{grid-template-columns:1fr}}.kpi-bar{{grid-template-columns:repeat(2,1fr)}}.findings-grid{{grid-template-columns:1fr}}}}
</style>
</head>
<body>

<header>
  <h1>&#x1F6B2; Bike Sharing &#8212; Exploratory Data Analysis Results</h1>
  <p>Capital Bikeshare System &nbsp;|&nbsp; Washington D.C. &nbsp;|&nbsp; 2011&#8211;2012 &nbsp;|&nbsp; 731 days &nbsp;|&nbsp; 17,379 hourly records</p>
</header>

<div class="kpi-bar">
  <div class="kpi"><div class="val">3.3M</div><div class="lbl">Total Rentals</div></div>
  <div class="kpi"><div class="val">+64.9%</div><div class="lbl">Year-over-Year Growth</div></div>
  <div class="kpi"><div class="val">4,504</div><div class="lbl">Avg Rentals / Day</div></div>
  <div class="kpi"><div class="val">17:00</div><div class="lbl">Peak Hour</div></div>
</div>

<div class="container">

  <div class="section-title">Charts</div>
  <div class="chart-grid">

    <div class="chart-card chart-full">
      <div class="card-title">&#x1F4C8; Monthly Rental Trend (2011&#8211;2012)</div>
      {img_tag("trend", "Monthly Trend")}
    </div>

    <div class="chart-card">
      <div class="card-title">&#x1F342; Seasonal &amp; Monthly Patterns</div>
      {img_tag("seasonal", "Seasonal Patterns")}
    </div>

    <div class="chart-card">
      <div class="card-title">&#x1F321;&#xFE0F; Weather Impact on Rentals</div>
      {img_tag("weather", "Weather Impact")}
    </div>

    <div class="chart-card">
      <div class="card-title">&#x23F0; Peak Hours of the Day</div>
      {img_tag("peaks", "Peak Hours")}
    </div>

    <div class="chart-card">
      <div class="card-title">&#x1F4C5; Workday vs Weekend Hourly Profile</div>
      {img_tag("workday", "Workday vs Weekend")}
    </div>

    <div class="chart-card">
      <div class="card-title">&#x1F465; Casual vs Registered Users</div>
      {img_tag("users", "User Types")}
    </div>

    <div class="chart-card">
      <div class="card-title">&#x1F389; Holiday &amp; Weekday Effect</div>
      {img_tag("holiday", "Holiday Effect")}
    </div>

    <div class="chart-card">
      <div class="card-title">&#x1F517; Correlation Heatmap</div>
      {img_tag("corr", "Correlation Heatmap")}
    </div>

  </div>

  <div class="section-title">Key Findings</div>
  <div class="findings-grid">
    <div class="finding"><div class="icon">&#x1F4C8;</div><h3>Strong Growth</h3><p>Rentals grew <strong>+64.9%</strong> from 1.24M (2011) to 2.05M (2012). A clear seasonal wave repeats both years.</p></div>
    <div class="finding"><div class="icon">&#x1F342;</div><h3>Fall is Busiest</h3><p>Fall averages <strong>5,644 rentals/day</strong> &#8212; the highest of all seasons. Spring is the slowest at 3,152/day.</p></div>
    <div class="finding"><div class="icon">&#x1F321;&#xFE0F;</div><h3>Temperature Drives Demand</h3><p>Temperature has the strongest correlation with rentals (<strong>+0.627</strong>). Warmer days = more riders.</p></div>
    <div class="finding"><div class="icon">&#x23F0;</div><h3>Commuter Peak at 17:00</h3><p>The busiest hour is <strong>5 PM (461 avg rentals)</strong>. Workdays show dual peaks (8 AM + 5 PM); weekends peak midday.</p></div>
    <div class="finding"><div class="icon">&#x1F465;</div><h3>Registered Users Dominate</h3><p><strong>81.2%</strong> of all rentals are by registered users. Casual users spike on weekends and in summer.</p></div>
    <div class="finding"><div class="icon">&#x1F4C5;</div><h3>Primarily a Commuter Service</h3><p>Working days average more rentals than weekends, confirming the system is used mainly for commuting.</p></div>
  </div>

  <div class="section-title">Descriptive Statistics</div>
  <table>
    <tr><th>Metric</th><th>Mean</th><th>Min</th><th>Median</th><th>Max</th></tr>
    <tr><td>Temperature (&#176;C)</td><td>20.3</td><td>2.4</td><td>20.4</td><td>35.3</td></tr>
    <tr><td>Humidity (%)</td><td>62.8</td><td>0.0</td><td>62.7</td><td>97.3</td></tr>
    <tr><td>Wind Speed (km/h)</td><td>12.8</td><td>1.5</td><td>12.1</td><td>34.0</td></tr>
    <tr><td>Casual Rentals / Day</td><td>848</td><td>2</td><td>713</td><td>3,410</td></tr>
    <tr><td>Registered Rentals / Day</td><td>3,656</td><td>20</td><td>3,662</td><td>6,946</td></tr>
    <tr><td><strong>Total Rentals / Day</strong></td><td><strong>4,504</strong></td><td><strong>22</strong></td><td><strong>4,548</strong></td><td><strong>8,714</strong></td></tr>
  </table>

  <div class="section-title">Correlations with Total Rentals</div>
  <table>
    <tr><th>Variable</th><th>Correlation</th><th>Direction</th><th>Strength</th></tr>
    <tr><td>Temperature</td><td class="pos">+0.627</td><td>&#8593; Positive</td><td>Strong</td></tr>
    <tr><td>Registered Users</td><td class="pos">+0.946</td><td>&#8593; Positive</td><td>Very Strong</td></tr>
    <tr><td>Casual Users</td><td class="pos">+0.694</td><td>&#8593; Positive</td><td>Strong</td></tr>
    <tr><td>Wind Speed</td><td class="neg">&#8722;0.235</td><td>&#8595; Negative</td><td>Weak</td></tr>
    <tr><td>Humidity</td><td class="neg">&#8722;0.101</td><td>&#8595; Negative</td><td>Very Weak</td></tr>
  </table>

  <div class="section-title">Business Recommendations</div>
  <ul class="rec-list">
    <li><div class="num">1</div><div class="txt"><strong>Increase bike availability in Sept&#8211;Oct</strong><span>Peak demand season &#8212; ensure maximum fleet on road during Fall.</span></div></li>
    <li><div class="num">2</div><div class="txt"><strong>Pre-position bikes near commuter hubs before 8 AM &amp; 5 PM</strong><span>Working days have sharp demand spikes &#8212; rebalance fleet overnight.</span></div></li>
    <li><div class="num">3</div><div class="txt"><strong>Launch membership drives targeting casual summer riders</strong><span>81% of rides are registered users &#8212; casual riders are a conversion opportunity.</span></div></li>
    <li><div class="num">4</div><div class="txt"><strong>Use weather forecasts to dynamically adjust fleet size</strong><span>Temperature strongly predicts demand &#8212; integrate forecast data into daily operations.</span></div></li>
    <li><div class="num">5</div><div class="txt"><strong>Reduce fleet on-road during heavy rain/snow</strong><span>Bad weather conditions show significantly lower demand &#8212; save on maintenance costs.</span></div></li>
  </ul>

</div>

<footer>Made with IBM Bob</footer>
</body>
</html>"""

out_path = os.path.join(OUTPUT, "results.html")
with open(out_path, "w", encoding="utf-8") as f:
    f.write(html)

print(f"Saved: {out_path}")
print(f"File size: {os.path.getsize(out_path) / 1024:.1f} KB")
