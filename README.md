# U.S. Public Transit Ridership & Efficiency Analysis

Analysis and interactive Plotly Dash dashboard of National Transit Database (NTD) monthly transit data (Jan 2002 - Oct 2026) using Python, SQLite, Pandas, Plotly Dash, Matplotlib, and Seaborn.

## Key Findings
- Sharp drop and steady rebound: Full-year U.S. ridership fell 53.5% from 9.70B trips in 2019 to 4.51B in 2020, then grew every year through 7.89B in 2025 (+3.4% YoY).
- 2026 comparison (Jan-Oct): Since 2026 data runs through October, comparing Jan-Oct totals shows 6.78B trips in 2026 vs. 6.61B in Jan-Oct 2025 and 8.12B in Jan-Oct 2019.
- Volume vs. trips per revenue hour: Bus (MB) led 2025 total trip volume (3.66B trips at 24.1 trips/VRH), while Ferry (FB, 126.1 trips/VRH) and Heavy Rail (HR, 76.4 trips/VRH) had much higher trips per vehicle revenue hour.
- Uneven state recovery: Among states with at least 10M trips in 2019, 2025 vs. 2019 changes ranged from -2.5% in VA (59.4M vs. 60.9M) down to -41.5% in GA (79.0M vs. 135.0M).

## Limitations
Monthly agency-level totals do not capture fare changes, route-level demand, or local service shifts, and recent months may be subject to NTD reporting adjustments.

## Dashboard Preview

### Full U.S. Overview
![Dashboard Overview - Top](assets/dashboard-overview-top.png)
![Dashboard Overview - Bottom](assets/dashboard-overview-bottom.png)

### Filtered View: North Carolina
![Dashboard NC Filter - Top](assets/dashboard-nc-top.png)
![Dashboard NC Filter - Bottom](assets/dashboard-nc-bottom.png)

## Charts
![Annual Ridership Trend](outputs/annual_ridership.png)
![2025 Mode Efficiency](outputs/mode_efficiency_2025.png)

## Run Locally
1. Install dependencies: `pip install pandas dash plotly matplotlib seaborn`
2. *(Optional)* Run data cleaning & static charts: `python3 run_analysis.py`
3. Run the interactive dashboard: `python3 dash_app.py`
4. Open `http://127.0.0.1:8050/` in your browser.
