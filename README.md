# Global CO2 Emissions Analysis

This project analyzes global carbon dioxide emissions by country using Python and the public Our World in Data CO2 and Greenhouse Gas Emissions dataset.

## Project Question

How do countries compare by total CO2 emissions, emissions per person, population, economic output, and fuel source emissions?

## Files

```text
co2_emissions_analysis/
|-- data/
|   |-- owid-co2-data.csv
|-- figures/
|   |-- top_total_emitters.png
|   |-- top_per_capita_emitters.png
|   |-- country_emissions_trends.png
|   |-- gdp_vs_co2.png
|   |-- fuel_source_comparison.png
|   |-- fuel_source_comparison.html
|-- tables/
|   |-- top_total_emitters.csv
|   |-- top_per_capita_emitters.csv
|   |-- summary_statistics.csv
|-- co2_analysis.py
|-- main.py
|-- requirements.txt
|-- report.tex
```

## Dataset

The project uses `owid-co2-data.csv` from Our World in Data:

https://github.com/owid/co2-data

The dataset includes one row per country or region per year and contains total CO2 emissions, CO2 emissions per capita, population, GDP, and emissions by fuel source.

## Setup

From this folder, install the required Python libraries:

```bash
python3 -m pip install -r requirements.txt
```

## Run the Project

To download the dataset and run the full analysis:

```bash
python3 main.py --download
```

If `data/owid-co2-data.csv` is already present:

```bash
python3 main.py
```

The script prints rankings and summary statistics, then saves charts in `figures/` and CSV summary tables in `tables/`.

## Project 1 Deliverables

- Python source code for the numerical results: `co2_analysis.py` and `main.py`
- Generated numerical tables: `tables/`
- Generated visualizations: `figures/`
- IEEE-style LaTeX report source: `report.tex`
- Dependency list: `requirements.txt`

## Analysis Included

- Top 10 countries by total CO2 emissions
- Top 10 countries by CO2 emissions per person
- Emissions trends for the United States, China, India, and Germany
- GDP vs. CO2 emissions scatter plot
- Coal, oil, and gas emissions comparison for selected countries
- Interactive Plotly version of the fuel source comparison

## Notes

Regional aggregate rows such as `World`, `Asia`, `Europe`, and income-group totals are removed from country rankings so the results focus on individual countries.
