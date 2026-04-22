from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


COLUMNS_TO_DROP = [
    "index",
    "Temperature",
    "Fuel_Price",
    "MarkDown1",
    "MarkDown2",
    "MarkDown3",
    "MarkDown4",
    "MarkDown5",
    "Type",
    "Size",
    "Date",
]


def extract(store_data_path: Path, extra_data_path: Path) -> pd.DataFrame:
    store_df = pd.read_csv(store_data_path)
    extra_df = pd.read_parquet(extra_data_path)
    return store_df.merge(extra_df, on="index")


def transform(raw_data: pd.DataFrame) -> pd.DataFrame:
    clean_data = raw_data.copy()
    clean_data.fillna(
        {
            "CPI": clean_data["CPI"].mean(),
            "Weekly_Sales": clean_data["Weekly_Sales"].mean(),
            "Unemployment": clean_data["Unemployment"].mean(),
        },
        inplace=True,
    )

    clean_data["Date"] = pd.to_datetime(clean_data["Date"], format="%Y-%m-%d")
    clean_data["Month"] = clean_data["Date"].dt.month
    clean_data = clean_data.loc[clean_data["Weekly_Sales"] > 10000, :]

    removable_columns = [column for column in COLUMNS_TO_DROP if column in clean_data.columns]
    clean_data = clean_data.drop(removable_columns, axis=1)
    return clean_data


def avg_weekly_sales_per_month(clean_data: pd.DataFrame) -> pd.DataFrame:
    return (
        clean_data.groupby("Month", as_index=False)
        .agg(Avg_Sales=("Weekly_Sales", "mean"))
        .round(2)
    )


def load(
    full_data: pd.DataFrame,
    aggregated_data: pd.DataFrame,
    output_dir: Path,
) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)

    clean_path = output_dir / "clean_data.csv"
    agg_path = output_dir / "agg_data.csv"

    full_data.to_csv(clean_path, index=False)
    aggregated_data.to_csv(agg_path, index=False)

    return {"clean_data": clean_path, "agg_data": agg_path}


def validate_output(file_path: Path) -> None:
    if not file_path.exists():
        raise FileNotFoundError(f"There is no file at the path {file_path}")


def run_pipeline(
    grocery_sales_path: Path,
    extra_data_path: Path,
    output_dir: Path,
) -> dict[str, Path]:
    merged_df = extract(grocery_sales_path, extra_data_path)
    clean_data = transform(merged_df)
    aggregated_data = avg_weekly_sales_per_month(clean_data)
    output_paths = load(clean_data, aggregated_data, output_dir)

    for file_path in output_paths.values():
        validate_output(file_path)

    return output_paths


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the retail ETL pipeline.")
    parser.add_argument(
        "--grocery-sales",
        type=Path,
        default=Path("grocery_sales.csv"),
        help="Path to the grocery sales CSV file.",
    )
    parser.add_argument(
        "--extra-data",
        type=Path,
        default=Path("extra_data.parquet"),
        help="Path to the parquet enrichment file.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs"),
        help="Directory where the processed files will be written.",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    output_paths = run_pipeline(args.grocery_sales, args.extra_data, args.output_dir)

    print("Retail pipeline executed successfully.")
    for name, path in output_paths.items():
        print(f"- {name}: {path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())