# Retail Sales ETL Pipeline

This project implements a small retail ETL pipeline that combines grocery sales data with an enrichment dataset, cleans and filters the result, and exports analysis-ready CSV files.

The default pipeline run has been verified in this workspace with:

```bash
"d:/TI/Datacamp Projects/Retail Pipeline/.venv/Scripts/python.exe" pipeline.py
```

## Project Summary

The pipeline performs four stages:

1. Extract data from `grocery_sales.csv` and `extra_data.parquet`.
2. Merge both datasets on the `index` column.
3. Transform the merged data by filling missing values, converting dates, deriving the month, filtering low-sales rows, and removing unused columns.
4. Load two CSV outputs into the `outputs/` directory.

It also validates that the exported files were created successfully.

## Repository Structure

```text
.
|-- grocery_sales.csv
|-- extra_data.parquet
|-- notebook.ipynb
|-- pipeline.py
|-- requirements.txt
`-- outputs/
    |-- agg_data.csv
    `-- clean_data.csv
```

## Requirements

- Python 3.12 or compatible Python 3 environment
- Packages listed in `requirements.txt`

Install dependencies with:

```bash
pip install -r requirements.txt
```

## How To Run

Run the pipeline with the default files in the project root:

```bash
python pipeline.py
```

You can also pass custom paths:

```bash
python pipeline.py --grocery-sales path/to/grocery_sales.csv --extra-data path/to/extra_data.parquet --output-dir path/to/output_folder
```

### Command-Line Arguments

- `--grocery-sales`: path to the grocery sales CSV file. Default: `grocery_sales.csv`
- `--extra-data`: path to the parquet enrichment file. Default: `extra_data.parquet`
- `--output-dir`: directory where generated files are written. Default: `outputs`

## Transformation Logic

The transformation step in `pipeline.py` applies the following rules:

- Fill missing values in `CPI`, `Weekly_Sales`, and `Unemployment` with the column mean.
- Convert `Date` to a datetime type.
- Create a `Month` column from the `Date` field.
- Keep only rows where `Weekly_Sales > 10000`.
- Drop columns that are not needed for downstream analysis, including markdown fields and store metadata.

The cleaned output contains these columns:

- `Store_ID`
- `Dept`
- `Weekly_Sales`
- `IsHoliday`
- `CPI`
- `Unemployment`
- `Month`

## Outputs

After a successful run, the pipeline writes:

- `outputs/clean_data.csv`: row-level cleaned and filtered retail data.
- `outputs/agg_data.csv`: average weekly sales grouped by month.

Example console output:

```text
Retail pipeline executed successfully.
- clean_data: outputs\clean_data.csv
- agg_data: outputs\agg_data.csv
```

## Notebook

`notebook.ipynb` documents the same ETL workflow in notebook form and is useful for step-by-step exploration or demonstration.

## Main Script Entry Points

The pipeline logic is organized into small functions inside `pipeline.py`:

- `extract(...)`
- `transform(...)`
- `avg_weekly_sales_per_month(...)`
- `load(...)`
- `run_pipeline(...)`

This makes the project easy to extend with additional validation, metrics, or output targets.