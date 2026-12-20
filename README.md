# U.S. Public Transit Ridership & Efficiency Analysis

Analysis of National Transit Database (NTD) monthly transit data (Jan 2002 - Oct 2026) using **Python, SQLite, Matplotlib, and Seaborn**.

## Key Findings
- **Sharp drop and steady rebound:** Full-year U.S. ridership fell **53.5%** from **9.70B** trips in 2019 to **4.51B** in 2020, then grew every year through **7.89B** in 2025 (+3.4% YoY).
- **2026 comparison (Jan-Oct):** Since 2026 data runs through October, comparing Jan-Oct totals shows **6.78B** trips in 2026 vs. **6.61B** in Jan-Oct 2025 and **8.12B** in Jan-Oct 2019.
- **Volume vs. trips per revenue hour:** Bus (`MB`) led 2025 total trip volume (**3.66B** trips at **24.1** trips/VRH), while Ferry (`FB`, **126.1** trips/VRH) and Heavy Rail (`HR`, **76.4** trips/VRH) had much higher trips per vehicle revenue hour.
- **Uneven state recovery:** Among states with at least 10M trips in 2019, 2025 vs. 2019 changes ranged from **-2.5%** in **VA** (59.4M vs. 60.9M) down to **-41.5%** in **GA** (79.0M vs. 135.0M).

## Limitations
Monthly agency-level totals do not capture fare changes, route-level demand, or local service shifts, and recent months may be subject to NTD reporting adjustments.

## Charts
![Annual Ridership](outputs/annual_ridership.png)
![2025 Mode Efficiency](outputs/mode_efficiency_2025.png)
