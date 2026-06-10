"""Reusable functions for the CO2 emissions analysis project.

The functions in this module load, clean, summarize, and visualize the
Our World in Data CO2 and Greenhouse Gas Emissions dataset.
"""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd

os.environ.setdefault(
    "MPLCONFIGDIR", str(Path(__file__).resolve().parent / ".matplotlib")
)

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns


KEY_COLUMNS = [
    "iso_code",
    "country",
    "year",
    "co2",
    "co2_per_capita",
    "population",
    "gdp",
    "coal_co2",
    "oil_co2",
    "gas_co2",
]


REGIONAL_AGGREGATES = {
    "Africa",
    "Asia",
    "Asia (GCP)",
    "Europe",
    "Europe (GCP)",
    "European Union (27)",
    "High-income countries",
    "International aviation",
    "International shipping",
    "Low-income countries",
    "Lower-middle-income countries",
    "North America",
    "North America (GCP)",
    "Oceania",
    "Oceania (GCP)",
    "South America",
    "South America (GCP)",
    "Upper-middle-income countries",
    "World",
}


def load_data(csv_path: str | Path) -> pd.DataFrame:
    """Load the OWID CO2 CSV file."""
    csv_path = Path(csv_path)
    if not csv_path.exists():
        raise FileNotFoundError(
            f"Could not find {csv_path}. Download owid-co2-data.csv into the data folder."
        )
    return pd.read_csv(csv_path)


def clean_data(data: pd.DataFrame, start_year: int = 1990) -> pd.DataFrame:
    """Clean and filter the CO2 dataset for country-level analysis."""
    cleaned = data.copy()
    cleaned.columns = cleaned.columns.str.strip().str.lower()

    missing_columns = [column for column in KEY_COLUMNS if column not in cleaned.columns]
    if missing_columns:
        raise ValueError(f"Dataset is missing required columns: {missing_columns}")

    cleaned = cleaned[KEY_COLUMNS].copy()
    cleaned["iso_code"] = cleaned["iso_code"].astype(str).str.strip()
    cleaned["country"] = cleaned["country"].astype(str).str.strip()
    cleaned["year"] = pd.to_numeric(cleaned["year"], errors="coerce")

    numeric_columns = [
        column for column in KEY_COLUMNS if column not in {"iso_code", "country", "year"}
    ]
    for column in numeric_columns:
        cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")

    cleaned = cleaned.dropna(subset=["country", "year"])
    cleaned["year"] = cleaned["year"].astype(int)
    cleaned = cleaned[cleaned["year"] >= start_year]
    cleaned = cleaned[cleaned["iso_code"].str.fullmatch(r"[A-Z]{3}")]
    cleaned = cleaned[~cleaned["country"].isin(REGIONAL_AGGREGATES)]
    cleaned = cleaned.dropna(subset=["co2"])

    cleaned["gdp_per_capita"] = cleaned["gdp"] / cleaned["population"]
    cleaned["co2_per_million_people"] = cleaned["co2"] / (cleaned["population"] / 1_000_000)

    return cleaned.sort_values(["country", "year"]).reset_index(drop=True)


def get_latest_year(data: pd.DataFrame) -> int:
    """Return the most recent year available in the cleaned dataset."""
    return int(data["year"].max())


def latest_year_data(data: pd.DataFrame) -> pd.DataFrame:
    """Return rows from the latest available year."""
    return data[data["year"] == get_latest_year(data)].copy()


def latest_year_with_values(data: pd.DataFrame, columns: list[str]) -> int:
    """Return the latest year where all requested columns have valid values."""
    valid = data.dropna(subset=columns)
    valid = valid[(valid[columns] > 0).all(axis=1)]
    if valid.empty:
        raise ValueError(f"No rows contain positive values for columns: {columns}")
    return int(valid["year"].max())


def top_emitters(data: pd.DataFrame, n: int = 10, year: int | None = None) -> pd.DataFrame:
    """Return the top countries by total CO2 emissions."""
    selected_year = get_latest_year(data) if year is None else year
    year_data = data[data["year"] == selected_year].dropna(subset=["co2"])
    return year_data.nlargest(n, "co2")[["country", "year", "co2", "population"]]


def top_per_capita(data: pd.DataFrame, n: int = 10, year: int | None = None) -> pd.DataFrame:
    """Return the top countries by CO2 emissions per person."""
    selected_year = get_latest_year(data) if year is None else year
    year_data = data[data["year"] == selected_year].dropna(subset=["co2_per_capita"])
    return year_data.nlargest(n, "co2_per_capita")[
        ["country", "year", "co2_per_capita", "population"]
    ]


def country_trend(data: pd.DataFrame, countries: list[str]) -> pd.DataFrame:
    """Return yearly emissions data for selected countries."""
    return data[data["country"].isin(countries)].copy()


def emissions_summary(data: pd.DataFrame) -> pd.DataFrame:
    """Calculate summary statistics for important numeric variables."""
    columns = ["co2", "co2_per_capita", "population", "gdp", "gdp_per_capita"]
    return data[columns].describe().round(2)


def save_summary_tables(data: pd.DataFrame, output_dir: str | Path) -> None:
    """Save summary CSV files used by the report."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    top_emitters(data).to_csv(output_dir / "top_total_emitters.csv", index=False)
    top_per_capita(data).to_csv(output_dir / "top_per_capita_emitters.csv", index=False)
    emissions_summary(data).to_csv(output_dir / "summary_statistics.csv")


def plot_top_emitters(data: pd.DataFrame, output_path: str | Path, n: int = 10) -> None:
    """Save a bar chart of the top total CO2 emitters."""
    chart_data = top_emitters(data, n=n).sort_values("co2")

    plt.figure(figsize=(10, 6))
    plt.barh(chart_data["country"], chart_data["co2"], color="#4169a8")
    plt.xlabel("Annual CO2 emissions, million tonnes")
    plt.ylabel("Country")
    plt.title(f"Top {n} Total CO2 Emitters in {chart_data['year'].iloc[0]}")
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()


def plot_top_per_capita(data: pd.DataFrame, output_path: str | Path, n: int = 10) -> None:
    """Save a bar chart of the top CO2 emitters per person."""
    chart_data = top_per_capita(data, n=n).sort_values("co2_per_capita")

    plt.figure(figsize=(10, 6))
    plt.barh(chart_data["country"], chart_data["co2_per_capita"], color="#c45f3d")
    plt.xlabel("Annual CO2 emissions per person, tonnes")
    plt.ylabel("Country")
    plt.title(f"Top {n} CO2 Emitters Per Capita in {chart_data['year'].iloc[0]}")
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()


def plot_country_trends(
    data: pd.DataFrame, countries: list[str], output_path: str | Path
) -> None:
    """Save a line chart of CO2 emissions over time for selected countries."""
    chart_data = country_trend(data, countries)

    plt.figure(figsize=(10, 6))
    sns.lineplot(data=chart_data, x="year", y="co2", hue="country", linewidth=2.2)
    plt.xlabel("Year")
    plt.ylabel("Annual CO2 emissions, million tonnes")
    plt.title("CO2 Emissions Trends by Country")
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()


def plot_gdp_vs_co2(data: pd.DataFrame, output_path: str | Path) -> None:
    """Save a scatter plot comparing GDP and total CO2 emissions."""
    chart_year = latest_year_with_values(data, ["gdp", "co2", "population"])
    chart_data = data[data["year"] == chart_year].dropna(subset=["gdp", "co2", "population"])
    chart_data = chart_data[
        (chart_data["gdp"] > 0) & (chart_data["co2"] > 0) & (chart_data["population"] > 0)
    ]

    plt.figure(figsize=(10, 6))
    sns.scatterplot(
        data=chart_data,
        x="gdp",
        y="co2",
        size="population",
        sizes=(25, 350),
        alpha=0.65,
        color="#2f7f63",
        legend=False,
    )
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("GDP, constant international dollars, log scale")
    plt.ylabel("Annual CO2 emissions, million tonnes, log scale")
    plt.title(f"GDP and CO2 Emissions in {chart_year}")
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()


def plot_fuel_source_comparison(
    data: pd.DataFrame, countries: list[str], output_path: str | Path
) -> None:
    """Save a grouped bar chart comparing coal, oil, and gas emissions."""
    latest = latest_year_data(data)
    chart_data = latest[latest["country"].isin(countries)][
        ["country", "coal_co2", "oil_co2", "gas_co2"]
    ]
    chart_data = chart_data.melt(
        id_vars="country",
        value_vars=["coal_co2", "oil_co2", "gas_co2"],
        var_name="fuel_source",
        value_name="co2",
    ).dropna(subset=["co2"])
    chart_data["fuel_source"] = chart_data["fuel_source"].str.replace("_co2", "", regex=False)

    plt.figure(figsize=(10, 6))
    sns.barplot(data=chart_data, x="country", y="co2", hue="fuel_source")
    plt.xlabel("Country")
    plt.ylabel("Annual CO2 emissions, million tonnes")
    plt.title(f"CO2 Emissions by Fuel Source in {get_latest_year(data)}")
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()


def plot_interactive_fuel_source_comparison(
    data: pd.DataFrame, countries: list[str], output_path: str | Path
) -> None:
    """Save an interactive Plotly fuel source comparison chart as HTML."""
    import plotly.express as px

    latest = latest_year_data(data)
    chart_data = latest[latest["country"].isin(countries)][
        ["country", "coal_co2", "oil_co2", "gas_co2"]
    ]
    chart_data = chart_data.melt(
        id_vars="country",
        value_vars=["coal_co2", "oil_co2", "gas_co2"],
        var_name="fuel_source",
        value_name="co2",
    ).dropna(subset=["co2"])
    chart_data["fuel_source"] = chart_data["fuel_source"].str.replace("_co2", "", regex=False)

    fig = px.bar(
        chart_data,
        x="country",
        y="co2",
        color="fuel_source",
        barmode="group",
        title=f"CO2 Emissions by Fuel Source in {get_latest_year(data)}",
        labels={
            "country": "Country",
            "co2": "Annual CO2 emissions, million tonnes",
            "fuel_source": "Fuel source",
        },
    )
    fig.write_html(output_path, include_plotlyjs="cdn")
