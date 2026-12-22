import sqlite3
from dash import Dash, Input, Output, callback, dcc, html
import pandas as pd
import plotly.express as px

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


def load_data(db_path: str = "transit.db") -> pd.DataFrame:
    # Read cleaned transit table from SQLite
    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql_query(
            """
            SELECT year_month, year, month, State, Mode, "3 Mode" AS broad_mode, UPT, VRH, VRM
            FROM ridership
            """,
            conn,
        )
    df["mode_label"] = df["Mode"].map(MODE_LABELS).fillna(df["Mode"])
    return df


df = load_data()
years = sorted(df["year"].dropna().unique().astype(int).tolist())
states = ["All States"] + sorted(df["State"].dropna().unique().tolist())
modes = sorted(df["Mode"].dropna().unique().tolist())

app = Dash(__name__)

app.layout = html.Div(
    style={"maxWidth": "1100px", "margin": "0 auto", "padding": "24px", "fontFamily": "sans-serif"},
    children=[
        html.H1("U.S. Transit Analytics Dashboard (Dash)"),
        html.P("Filter NTD ridership data stored in transit.db by year range, state, and mode."),
        html.Div(
            style={"display": "grid", "gridTemplateColumns": "repeat(3, 1fr)", "gap": "16px", "marginBottom": "20px"},
            children=[
                html.Div(
                    children=[
                        html.Label("Year Range"),
                        dcc.RangeSlider(
                            id="year-slider",
                            min=min(years),
                            max=max(years),
                            step=1,
                            value=[2018, 2025],
                            marks={y: str(y) for y in years if y % 2 == 0 or y in (min(years), max(years))},
                        ),
                    ]
                ),
                html.Div(
                    children=[
                        html.Label("State"),
                        dcc.Dropdown(id="state-dropdown", options=states, value="All States", clearable=False),
                    ]
                ),
                html.Div(
                    children=[
                        html.Label("Transit Modes"),
                        dcc.Dropdown(
                            id="mode-dropdown",
                            options=[{"label": MODE_LABELS.get(m, m), "value": m} for m in modes],
                            value=["MB", "HR", "FB"],
                            multi=True,
                        ),
                    ]
                ),
            ],
        ),
        html.Div(id="kpi-summary", style={"marginBottom": "20px", "fontWeight": "bold"}),
        dcc.Graph(id="annual-trend-chart"),
        dcc.Graph(id="mode-efficiency-chart"),
    ],
)


@callback(
    Output("kpi-summary", "children"),
    Output("annual-trend-chart", "figure"),
    Output("mode-efficiency-chart", "figure"),
    Input("year-slider", "value"),
    Input("state-dropdown", "value"),
    Input("mode-dropdown", "value"),
)
def update_dashboard(year_range, selected_state, selected_modes):
    start_year, end_year = year_range
    active_modes = selected_modes if selected_modes else modes

    filtered = df[
        (df["year"] >= start_year)
        & (df["year"] <= end_year)
        & (df["Mode"].isin(active_modes))
    ]
    if selected_state != "All States":
        filtered = filtered[filtered["State"] == selected_state]

    total_trips = filtered["UPT"].sum()
    total_vrh = filtered["VRH"].sum()
    trips_per_vrh = (total_trips / total_vrh) if total_vrh and total_vrh > 0 else 0.0
    trips_text = f"{total_trips / 1e9:.2f}B" if total_trips >= 1e9 else f"{total_trips / 1e6:.1f}M"
    kpi_text = f"Total Trips (UPT): {trips_text}  |  Vehicle Revenue Hours (VRH): {total_vrh / 1e6:.1f}M  |  Trips per VRH: {trips_per_vrh:.1f}"

    annual_df = (
        filtered.groupby("year", as_index=False)["UPT"]
        .sum()
        .assign(billions_upt=lambda d: d["UPT"] / 1e9)
        .sort_values("year")
    )
    trend_fig = px.line(
        annual_df,
        x="year",
        y="billions_upt",
        markers=True,
        title="Annual Ridership Trend (Billions of UPT)",
        labels={"year": "Year", "billions_upt": "Trips (Billions)"},
    )

    eff_df = (
        filtered[filtered["VRH"] > 0]
        .groupby("mode_label", as_index=False)
        .agg(total_upt=("UPT", "sum"), total_vrh=("VRH", "sum"))
        .assign(trips_per_vrh=lambda d: d["total_upt"] / d["total_vrh"])
        .sort_values("trips_per_vrh", ascending=True)
    )
    eff_fig = px.bar(
        eff_df,
        x="trips_per_vrh",
        y="mode_label",
        orientation="h",
        title="Service Efficiency by Mode (Trips per Revenue Hour)",
        labels={"trips_per_vrh": "Trips per VRH", "mode_label": "Transit Mode"},
    )

    return kpi_text, trend_fig, eff_fig


if __name__ == "__main__":
    app.run(debug=True)