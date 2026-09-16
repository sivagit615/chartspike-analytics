# 📈 ChartSpike Analytics: South Korea Top 50

> End-to-end data analytics pipeline and interactive Streamlit dashboard decoding fan-driven comeback momentum and chart re-entries in the South Korean Spotify Top 50 ecosystem using a custom fandom intensity proxy index.

---

## 🌟 Project Overview
Music streaming consumption in South Korea defies standard linear models. Unlike Western markets where track popularity typically experiences exponential organic decay post-release, the South Korean digital ecosystem is heavily governed by organized fandom mobilization, strategic chart re-entries, and structured digital campaign spikes. 

**ChartSpike Analytics** bridges this analytical gap by establishing an empirical data processing pipeline and a proprietary scoring framework to quantify fandom intensity strictly through observable positional chart mechanics.

---

## 🧮 Mathematical Formulation: Fandom Intensity Proxy Index
To quantify fan engagement without relying on subjective social media metrics, we engineered a weighted multi-variable linear proxy combining three normalized indicators:

$$F_i = w_1(RF_i) + w_2(SS_i) + w_3(RS_i)$$

*   **$RF_i$ (Re-entry Frequency Score - 40%):** Measures how many distinct times track $i$ successfully re-entered the Top 50 after dropping out.
*   **$SS_i$ (Spike Sharpness Score - 30%):** Captures the maximum positional velocity achieved during a chart return ($\Delta \text{Rank} / \Delta \text{Time}$).
*   **$RS_i$ (Rank Recovery Speed - 30%):** Evaluates how rapidly a returning track climbs back into peak standing versus lingering in lower tiers.

---

## 🛠️ Pipeline Architecture & Data Flow
The backend logic is organized into a modular Python pipeline (`src/`):

1. **Validation & Cleaning (`data_validation.py`):** Ingests raw Spotify logs across 555 chart dates, cleans null fields, and standardizes metadata.
2. **Re-entry Engine (`reentry_analysis.py`):** Tracks gaps (`date_diff > 1`) to isolate structural chart exits and register exact return milestones.
3. **Momentum & Persistence (`comeback_momentum.py`, `chart_persistence.py`):** Computes post-comeback retention windows and consecutive streak durability.
4. **Master Aggregation (`final_analysis.py`):** Merges intermediate indicators into a unified master dataset (`south_korea_final_analytics.csv`).

---

## 🖥️ Interactive Dashboard Features (`dashboard/app.py`)
Built using **Streamlit** and **Plotly**, the web interface provides:
*   **Theme-Adaptive UI:** Seamlessly supports both light and dark native modes.
*   **Advanced Control Panel:** Includes real-time keyword search, minimum re-entry threshold sliders, release format filters, and artist spotlight selectors.
*   **Segmented Analytics Tabs:**
    *   *The Fandom Matrix:* Leaderboard ranked by proxy intensity scores and market behavior segmentation.
    *   *Momentum Dynamics:* Scatter visualizations analyzing frequency vs. impact and post-comeback retention.
    *   *Content Strategy:* Performance analysis across album types, explicit tags, track counts, and song durations.
*   **Data Export:** Instant download of filtered analytics datasets straight from the sidebar.

---

## 📁 Repository Directory Structure
```text
chartspike-analytics/
│
├── data/
│   ├── south_korea_top50_clean.csv
│   └── south_korea_final_analytics.csv
│
├── dashboard/
│   └── app.py
│
├── src/
│   ├── data_validation.py
│   ├── reentry_analysis.py
│   ├── comeback_momentum.py
│   ├── chart_persistence.py
│   ├── fandom_analysis.py
│   └── final_analysis.py
│
├── RESEARCH_PAPER.md
└── README.md
