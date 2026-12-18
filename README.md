# 🚲 Bike Sharing — Weather vs Demand

> **Exploratory Data Analysis** of the Capital Bikeshare system in Washington D.C.  
> Examining how weather conditions and seasonal patterns influence daily bike rental demand.

---

## 📋 Project Overview

This project is a fully self-contained, single-file HTML EDA report built on the **Capital Bikeshare dataset (2011–2012)**. It explores the relationship between weather variables (temperature, humidity, wind speed), seasonal patterns, and daily bike rental demand.

The report is designed to be opened directly in a browser — no server, no dependencies.

---

## 👨‍🎓 Student Details

| Field | Details |
|---|---|
| **Name** | Yallalinga |
| **Roll No** | 26250220 |
| **Branch** | MCA |
| **Year** | 1st Year |
| **College** | St. Aloysius |
| **Date** | 19/12/2026 |

---

## 📂 Project Structure

```
my project/
│
└── Bike_Sharing_Report.html   # Complete self-contained EDA report (single file)
└── README.md                  # This file
```

---

## 📊 Dataset

| Property | Value |
|---|---|
| **Source** | [Kaggle — Bike Sharing Dataset](https://www.kaggle.com/datasets/lakshmi25npathi/bike-sharing-dataset) |
| **System** | Capital Bikeshare, Washington D.C. |
| **Period** | 2011 – 2012 |
| **Records** | 731 daily records · 17,379 hourly records |
| **Columns** | 16 (`instant`, `dteday`, `season`, `yr`, `mnth`, `holiday`, `weekday`, `workingday`, `weathersit`, `temp`, `atemp`, `hum`, `windspeed`, `casual`, `registered`, `cnt`) |

---

## 🗂️ Report Sections

| # | Section | Description |
|---|---|---|
| 1 | **About Data** | Dataset overview, column descriptions, data types table |
| 2 | **Data Cleaning** | Missing values, outlier detection, validation checks |
| 3 | **Key Performance Indicators** | 8 KPI cards — demand, user split, weather correlations, peak season |
| 4 | **Data Distribution** | Histograms and distribution analysis for all numeric columns |
| 5 | **Charts** | Monthly trend, season comparison, weather situation, hourly heatmap, user type split |
| 6 | **Data Correlation** | Correlation heatmap and pair plot analysis |
| 7 | **Descriptive Statistics** | Mean, min, median, max for all key metrics |
| 8 | **Correlations with Total Rentals** | Ranked correlation table (temp, humidity, wind, registered, casual) |
| 9 | **Business Recommendations** | 5 actionable recommendations based on findings |
| 10 | **Key Findings** | 6 key takeaways from the analysis |
| AI | **AI Assist** | Chat UI powered by Groq API — ask any question about the data |

---

## 📈 Key Findings

- 📈 **+64.9% YoY Growth** — Rentals grew from 1.24M (2011) to 2.05M (2012)
- 🍂 **Fall is the peak season** — Autumn averages **5,644 rentals/day**, highest of all seasons
- 🌡️ **Temperature is the strongest weather driver** — Correlation r = **+0.627**
- 🕔 **Peak hour: 17:00** — Avg 461 rentals at 5 PM; dual peaks at 8 AM & 5 PM on workdays
- 👥 **81.2% registered users** — Loyal commuter base; casual users spike on weekends and in summer
- 🚌 **Primarily a commuter service** — Working days consistently outperform weekends

---

## 📊 KPIs at a Glance

| KPI | Value |
|---|---|
| Total Rentals (2 Years) | 3.29M |
| Avg Rentals / Day | 4,504 |
| Registered User Share | 81.2% |
| Casual User Share | 18.8% |
| Peak Hour | 17:00 |
| Peak Season | Fall (Sep–Nov) |
| Temp vs Demand (r) | +0.627 (Strong) |
| Wind vs Demand (r) | −0.235 (Weak) |
| Registered vs Demand (r) | +0.946 (Very Strong) |

---

## 💡 Business Recommendations

1. **Increase bike availability in Sept–Oct** — Peak demand season; maximise fleet during Fall
2. **Pre-position bikes near commuter hubs before 8 AM & 5 PM** — Rebalance fleet overnight for workday spikes
3. **Launch membership drives targeting casual summer riders** — Convert the 18.8% casual base into registered users
4. **Use weather forecasts to dynamically adjust fleet size** — Temperature strongly predicts demand
5. **Reduce fleet on-road during heavy rain/snow** — Bad weather significantly lowers demand; save on maintenance

---

## 🤖 AI Assist Feature

The report includes a built-in **AI chat interface** (Section 11) powered by the **Groq API**.

### How to use
1. Get a **free** Groq API key at [console.groq.com](https://console.groq.com)
2. Open `Bike_Sharing_Report.html` in any modern browser
3. Scroll to **Section 11 — AI Assist**
4. Paste your Groq API key → ask any question about the data

### Capabilities
- Answers questions grounded in the actual dataset statistics
- Maintains multi-turn conversation history
- 6 one-click suggested question chips
- Uses `llama3-8b-8192` model via Groq's OpenAI-compatible API
- Supports **Ctrl + Enter** to send

> ⚠️ Your API key is used directly in the browser and is **never stored or sent anywhere** except to `api.groq.com`.

---

## 🛠️ How to Run

No installation required. This is a **single self-contained HTML file**.

```bash
# Clone the repository
git clone https://github.com/<your-username>/<your-repo-name>.git

# Open the report in your browser
# Windows
start Bike_Sharing_Report.html

# macOS
open Bike_Sharing_Report.html

# Linux
xdg-open Bike_Sharing_Report.html
```

Or simply **double-click** `Bike_Sharing_Report.html` in your file explorer.

---

## 🧰 Built With

| Technology | Purpose |
|---|---|
| **HTML5 / CSS3** | Report structure and styling |
| **Vanilla JavaScript** | Interactive charts, data tables, AI chat |
| **Groq API** (`llama3-8b-8192`) | AI Assist question answering |
| **Python** *(data prep)* | EDA, chart generation, base64 image embedding |
| **Pandas / Matplotlib / Seaborn** | Data analysis and visualisation |

---

## 📄 License

This project is submitted as an academic assignment for the **MCA programme at St. Aloysius College**.  
For educational use only.

---

<div align="center">
  Made with ❤️ by <strong>Yallalinga</strong> &nbsp;|&nbsp; MCA · St. Aloysius · 2026
</div>
