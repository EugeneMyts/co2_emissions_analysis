"""Run the global CO2 emissions analysis project."""

from __future__ import annotations

import argparse
from pathlib import Path
from urllib.request import urlretrieve

from co2_analysis import (
    clean_data,
    emissions_summary,
    get_latest_year,
    load_data,
    plot_fuel_source_comparison,
    plot_interactive_fuel_source_comparison,
    plot_gdp_vs_co2,
    plot_top_emitters,
    plot_top_per_capita,
    plot_country_trends,
    save_summary_tables,
    top_emitters,
    top_per_capita,
)


DATA_URL = "https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv"
PROJECT_DIR = Path(__file__).resolve().parent
DATA_PATH = PROJECT_DIR / "data" / "owid-co2-data.csv"
FIGURES_DIR = PROJECT_DIR / "figures"
TABLES_DIR = PROJECT_DIR / "tables"
DEFAULT_COUNTRIES = ["United States", "China", "India", "Germany"]


def download_dataset(output_path: Path = DATA_PATH) -> None:
    """Download the OWID CO2 dataset."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading dataset to {output_path} ...")
    urlretrieve(DATA_URL, output_path)
    print("Download complete.")


def run_analysis(download: bool = False) -> None:
    """Run the complete analysis and create output files."""
    if download:
        download_dataset()
    elif not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Missing {DATA_PATH}. Run 'python3 main.py --download' or place "
            "owid-co2-data.csv in the data folder."
        )

    raw_data = load_data(DATA_PATH)
    clean = clean_data(raw_data)

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    TABLES_DIR.mkdir(parents=True, exist_ok=True)

    save_summary_tables(clean, TABLES_DIR)
    plot_top_emitters(clean, FIGURES_DIR / "top_total_emitters.png")
    plot_top_per_capita(clean, FIGURES_DIR / "top_per_capita_emitters.png")
    plot_country_trends(clean, DEFAULT_COUNTRIES, FIGURES_DIR / "country_emissions_trends.png")
    plot_gdp_vs_co2(clean, FIGURES_DIR / "gdp_vs_co2.png")
    plot_fuel_source_comparison(clean, DEFAULT_COUNTRIES, FIGURES_DIR / "fuel_source_comparison.png")
    plot_interactive_fuel_source_comparison(
        clean, DEFAULT_COUNTRIES, FIGURES_DIR / "fuel_source_comparison.html"
    )

    latest_year = get_latest_year(clean)
    print(f"\nLatest year in cleaned dataset: {latest_year}\n")
    print("Top total CO2 emitters:")
    print(top_emitters(clean).to_string(index=False))
    print("\nTop CO2 emitters per capita:")
    print(top_per_capita(clean).to_string(index=False))
    print("\nSummary statistics:")
    print(emissions_summary(clean).to_string())
    print(f"\nSaved figures to {FIGURES_DIR}")
    print(f"Saved tables to {TABLES_DIR}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analyze global CO2 emissions by country.")
    parser.add_argument(
        "--download",
        action="store_true",
        help="Download a fresh copy of owid-co2-data.csv before running the analysis.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run_analysis(download=args.download)
