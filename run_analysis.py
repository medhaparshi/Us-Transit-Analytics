import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

MODE_LABELS = {
    "MB": "Bus (MB)",
    "HR": "Heavy Rail (HR)",
    "CR": "Commuter Rail (CR)",
    "LR": "Light Rail (LR)",
    "DR": "Demand Response (DR)",
    "FB": "Ferryboat (FB)",
    "RB": "Bus Rapid Transit (RB)",
    "TB": "Trolleybus (TB)",
}

os.makedirs("outputs", exist_ok=True)
sns.set_theme(style="whitegrid")

csv_path = "data/Complete_Monthly_Ridership_(with_Adjustments_and_Estimates)_20261220.csv"
df = pd.read_csv(csv_path, low_memory=False)

df["clean_date"] = pd.to_datetime(df["Date"], format="%B %Y", errors="coerce")
for col in ["UPT", "VRH", "VRM"]:
    df[col] = pd.to_numeric(
        df[col].astype(str).str.replace(",", "", regex=False).str.strip(),
        errors="coerce",
    )

df["year"] = df["clean_date"].dt.year
df["month"] = df["clean_date"].dt.month
df["year_month"] = df["clean_date"].dt.to_period("M").astype(str)
df["State"] = df["State"].astype(str).str.strip()
df["Mode"] = df["Mode"].astype(str).str.strip()
df["3 Mode"] = df["3 Mode"].astype(str).str.strip()

clean_df = df.dropna(subset=["clean_date", "UPT"]).copy()
clean_df = clean_df[clean_df["UPT"] >= 0]

conn = sqlite3.connect("transit.db")
clean_df[["year_month", "year", "month", "State", "Mode", "3 Mode", "UPT", "VRH", "VRM"]].to_sql(
    "ridership", conn, if_exists="replace", index=False
)

q_full_years = """
WITH yearly AS (
    SELECT year, SUM(UPT) / 1e9 AS billions_upt
    FROM ridership
    WHERE year BETWEEN 2018 AND 2025
    GROUP BY year
)
SELECT
    year,
    ROUND(billions_upt, 2) AS billions_upt,
    ROUND(
        (billions_upt - LAG(billions_upt) OVER (ORDER BY year))
        / LAG(billions_upt) OVER (ORDER BY year) * 100, 1
    ) AS yoy_pct
FROM yearly
ORDER BY year;
"""
full_years_df = pd.read_sql_query(q_full_years, conn)
print("\n--- Full-Year Ridership (2018-2025) ---")
print(full_years_df.to_string(index=False))

q_jan_oct = """
SELECT
    year,
    ROUND(SUM(UPT) / 1e9, 2) AS jan_oct_billions_upt
FROM ridership
WHERE month <= 10 AND year IN (2019, 2020, 2023, 2024, 2025, 2026)
GROUP BY year
ORDER BY year;
"""
jan_oct_df = pd.read_sql_query(q_jan_oct, conn)
print("\n--- Jan-Oct Ridership (Billions) ---")
print(jan_oct_df.to_string(index=False))

q_modes_2025 = """
SELECT
    Mode,
    "3 Mode" AS broad_mode,
    ROUND(SUM(UPT) / 1e9, 2) AS billions_upt_2025,
    ROUND(SUM(UPT) * 1.0 / NULLIF(SUM(VRH), 0), 1) AS trips_per_vrh
FROM ridership
WHERE year = 2025 AND VRH > 0
GROUP BY Mode, "3 Mode"
HAVING SUM(UPT) >= 50000000
ORDER BY billions_upt_2025 DESC;
"""
modes_2025_df = pd.read_sql_query(q_modes_2025, conn)
modes_2025_df["mode_label"] = modes_2025_df["Mode"].map(MODE_LABELS).fillna(modes_2025_df["Mode"])
print("\n--- 2025 Major Modes (>=50M trips) ---")
print(modes_2025_df.to_string(index=False))

q_states = """
WITH s19 AS (
    SELECT State, SUM(UPT) AS upt_2019
    FROM ridership
    WHERE year = 2019
    GROUP BY State
    HAVING SUM(UPT) >= 10000000
),
s25 AS (
    SELECT State, SUM(UPT) AS upt_2025
    FROM ridership
    WHERE year = 2025
    GROUP BY State
)
SELECT
    s19.State,
    ROUND(s19.upt_2019 / 1e6, 1) AS m_trips_2019,
    ROUND(s25.upt_2025 / 1e6, 1) AS m_trips_2025,
    ROUND((s25.upt_2025 - s19.upt_2019) * 100.0 / s19.upt_2019, 1) AS pct_change_2019_2025
FROM s19
JOIN s25 ON s19.State = s25.State
ORDER BY pct_change_2019_2025 DESC;
"""
states_df = pd.read_sql_query(q_states, conn)
print("\n--- Top 5 & Bottom 5 States by % Change (2019 -> 2025) ---")
print(states_df.head(5).to_string(index=False))
print(states_df.tail(5).to_string(index=False))

conn.close()

plt.figure(figsize=(9, 4.8))
sns.lineplot(data=full_years_df, x="year", y="billions_upt", marker="o", linewidth=2.2, color="#2b6cb0")
plt.title("U.S. Full-Year Public Transit Ridership (2018–2025)", fontsize=13, fontweight="bold")
plt.xlabel("Year")
plt.ylabel("Unlinked Passenger Trips (Billions)")
plt.tight_layout()
plt.savefig("outputs/annual_ridership.png", dpi=150)
plt.close()

plt.figure(figsize=(9.5, 4.8))
sns.barplot(data=modes_2025_df, x="trips_per_vrh", y="mode_label", color="#2f855a")
plt.title("2025 Service Intensity by Major Mode (Trips per Revenue Hour)", fontsize=13, fontweight="bold")
plt.xlabel("Trips per Vehicle Revenue Hour")
plt.ylabel("Transit Mode")
plt.tight_layout()
plt.savefig("outputs/mode_efficiency_2025.png", dpi=150)
plt.close()

print("\nCharts saved to outputs/.")