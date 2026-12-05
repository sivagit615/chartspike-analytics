# Comeback Momentum, Chart Re-Entry, and Fandom Intensity Analysis of South Korea Top 50 Playlist

**Author:** Siva shree.K  
**Project:** ChartSpike Analytics  
**Platform:** Python, Pandas, Plotly, Streamlit  
**Live Dashboard:** [ChartSpike Analytics App](https://chartspike-analytics-hdqtj2appsb6xytn3n8kceg.streamlit.app)  
**Repository:** [GitHub — chartspike-analytics](https://github.com/sivagit615/chartspike-analytics)  

---

## Abstract
The South Korean music streaming ecosystem presents unique consumption patterns characterized by high fan-driven reactivation, frequent chart re-entries, and structured digital marketing campaigns. Traditional music analytics often fail to capture these behaviors because they rely heavily on Western organic decay models. This study introduces an empirical pipeline and a proprietary **Fandom Intensity Proxy Index** built on observable Spotify Top 50 chart behaviors—specifically re-entry frequency, rank recovery speed, and popularity spike sharpness—eliminating the need for external social media proxies. Utilizing a cleaned dataset of 555 chart dates and 527 unique tracks, our analysis reveals that top-performing tracks are heavily sustained by "Frequent Re-entry Anchors" (such as works by Lim Young Woong and NewJeans), whereas viral spikes tend to be transient. A fully interactive Streamlit dashboard (**ChartSpike Analytics**) has been developed to visualize these behavioral segments for industry stakeholders.

---

## 1. Introduction & Market Context
Music charts in South Korea do not follow standard linear life cycles. Unlike Western markets where track momentum typically peaks at release and decays exponentially, the South Korean digital streaming market exhibits high levels of **fandom mobilization**. Fans frequently coordinate re-entry campaigns to celebrate artist milestones, award seasons, or anniversaries. 

Because direct metrics of fan engagement (such as fan club counts, voting data, or social media sentiment) are rarely exposed in standard streaming datasets, this project establishes a rigorous internal proxy framework. By analyzing positional volatility within the Spotify Top 50, we quantify fandom intensity strictly through observable chart mechanics.

---

## 2. Methodology & Pipeline Architecture
The analysis was engineered using a reproducible Python-based data processing pipeline divided into sequential modular stages:
1. **Data Validation & Cleaning (`data_validation.py`):** Processed raw Spotify logs to isolate valid entries across 555 distinct chart dates, standardizing track metadata, explicit tags, and album formats.
2. **Re-entry Detection (`reentry_analysis.py`):** Identified instances where songs exited the Top 50 and subsequently returned, computing exact `days_absent` and positional `rank_change`.
3. **Momentum & Persistence Tracking (`comeback_momentum.py` & `chart_persistence.py`):** Measured post-comeback retention and consecutive streak durability.
4. **Fandom Intensity Proxy Index (`fandom_analysis.py`):** Combined three core behavioral dimensions into a weighted composite score (0–100):

$$F_i = 0.40 \cdot RF_i + 0.30 \cdot SS_i + 0.30 \cdot RS_i$$

- **Re-entry Frequency ($RF_i$, 40%):** Measures how often a fan base successfully pushes a track back onto the charts.
- **Popularity Spike Sharpness ($SS_i$, 30%):** Captures the velocity of positional improvement during a return.
- **Rank Recovery Speed ($RS_i$, 30%):** Evaluates how efficiently a track recovers high chart standing after a period of absence.

---

## 3. Key Findings & Results
- **The Anchor Phenomenon:** Artists like Lim Young Woong and NewJeans dominate the top tiers not through isolated viral moments, but via structural **Frequent Re-entry Anchor** behaviors. Their tracks return repeatedly, demonstrating long-term institutional fan support.
- **Transitory vs. Sustained Spikes:** Out of 231 re-entering songs analyzed, over 67% (157 songs) fell into the **Transitory Re-entry** category. This proves that while sudden marketing pushes or remix drops (e.g., JENNIE's Coachella versions) can trigger massive initial spike rates, maintaining long-term retention requires deep core fandom structures.
- **Content Format Impact:** Analysis of album metadata revealed that singles and structured mini-albums achieve faster initial velocity and re-entry flexibility compared to traditional full-length album tracks.

---

## 4. Conclusion, Dashboard Integration & Future Scope
The insights derived from this study are deployed via **ChartSpike Analytics**, an interactive web dashboard built using Streamlit and Plotly. By translating complex chart volatility into clear behavioral segments, this tool provides record labels and streaming platforms with actionable visibility into East Asian (South Korean) market dynamics without relying on subjective external metrics.

The live application organizes these analytics into six interactive modules:
1. **Fandom Matrix:** Proprietary Fandom Intensity leaderboard and behavioral segmentation.
2. **Momentum Dynamics:** Multi-variable scatter analysis of re-entry frequency, momentum impact, and post-comeback stickiness.
3. **Content Strategy:** Release format comparisons, explicit content viability, and OLS trendlines for album size and track duration.
4. **Rivalry Radar:** Head-to-head normalized (0–100) radar comparison between any two tracks.
5. **Milestone Timeline:** Daily chart trajectories overlaid with custom promotional campaign markers.
6. **Artist Power & Simulator:** Cumulative top-10 artist dominance rankings and an interactive **Fandom Intensity Proxy Simulator**.

**Limitations & Future Scope:** The current version processes pre-cleaned historical CSV snapshots rather than querying the live Spotify API at runtime. Future iterations can extend this pipeline to multi-country charts (e.g., Japan, Global Top 50) and incorporate time-series forecasting models for upcoming comeback cycles.