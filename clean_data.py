"""Clean the Customer Personality Analysis dataset for Task 1.

Run from the repository root:
    python src/clean_data.py
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "marketing_campaign.csv"
PROCESSED_DIR = ROOT / "data" / "processed"
CLEAN_PATH = PROCESSED_DIR / "customer_personality_cleaned.csv"
SUMMARY_PATH = PROCESSED_DIR / "cleaning_summary.json"


def clean_data(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Apply documented cleaning rules and return cleaned data plus audit metrics."""
    original_rows, original_columns = df.shape
    original_nulls = int(df.isna().sum().sum())
    original_duplicates = int(df.duplicated().sum())

    # Normalize column names to lowercase snake_case.
    df = df.rename(columns=lambda c: c.strip().lower().replace(" ", "_"))

    # Remove exact duplicate rows and duplicate customer IDs, keeping the first record.
    df = df.drop_duplicates().copy()
    duplicate_ids_removed = int(df["id"].duplicated().sum())
    df = df.drop_duplicates(subset=["id"], keep="first").copy()

    # Strip whitespace and standardize categorical text.
    text_columns = ["education", "marital_status", "dt_customer"]
    for col in text_columns:
        df[col] = df[col].astype("string").str.strip()

    education_map = {
        "2n Cycle": "2n_cycle",
        "Basic": "basic",
        "Graduation": "graduation",
        "Master": "master",
        "PhD": "phd",
    }
    df["education"] = df["education"].replace(education_map).str.lower()
    marital_map = {
        "Absurd": "other",
        "Alone": "single",
        "Divorced": "divorced",
        "Married": "married",
        "Single": "single",
        "Together": "together",
        "Widow": "widow",
        "YOLO": "other",
    }
    df["marital_status"] = df["marital_status"].replace(marital_map).str.lower()

    # Parse dates consistently as ISO date strings (YYYY-MM-DD) for portability.
    df["dt_customer"] = pd.to_datetime(
        df["dt_customer"], format="%d-%m-%Y", errors="coerce"
    )
    invalid_dates = int(df["dt_customer"].isna().sum())
    df["dt_customer"] = df["dt_customer"].dt.strftime("%Y-%m-%d")

    # Treat implausible birth years before 1900 as invalid, then median-impute.
    invalid_birth_years = int((df["year_birth"] < 1900).sum())
    df.loc[df["year_birth"] < 1900, "year_birth"] = pd.NA
    birth_median = int(round(df["year_birth"].median()))
    df["year_birth"] = df["year_birth"].fillna(birth_median).astype("int64")

    # Income is the only source column with missing values; median imputation is robust to skew.
    missing_income = int(df["income"].isna().sum())
    income_median = float(df["income"].median())
    df["income"] = df["income"].fillna(income_median).round(2)

    # Constant technical columns add no analytical information and are removed.
    constant_columns_removed = [
        col for col in ["z_costcontact", "z_revenue"] if col in df.columns
    ]
    df = df.drop(columns=constant_columns_removed)

    # Enforce numeric types for numeric fields; IDs and binary flags remain integers.
    numeric_columns = [col for col in df.columns if col not in {"education", "marital_status", "dt_customer"}]
    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    integer_columns = [col for col in numeric_columns if col != "income"]
    for col in integer_columns:
        df[col] = df[col].astype("int64")
    df["income"] = df["income"].astype("float64")

    final_nulls = int(df.isna().sum().sum())
    final_duplicates = int(df.duplicated().sum())
    audit = {
        "source_file": "data/raw/marketing_campaign.csv",
        "original_rows": original_rows,
        "original_columns": original_columns,
        "original_missing_cells": original_nulls,
        "exact_duplicate_rows_removed": original_duplicates,
        "duplicate_customer_ids_removed": duplicate_ids_removed,
        "missing_income_values_imputed": missing_income,
        "income_imputation_value": income_median,
        "invalid_birth_years_before_1900_imputed": invalid_birth_years,
        "birth_year_imputation_value": birth_median,
        "invalid_dates_coerced": invalid_dates,
        "constant_columns_removed": constant_columns_removed,
        "final_rows": int(df.shape[0]),
        "final_columns": int(df.shape[1]),
        "final_missing_cells": final_nulls,
        "final_duplicate_rows": final_duplicates,
        "date_format": "YYYY-MM-DD",
        "column_naming": "lowercase_snake_case",
    }
    return df, audit


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(RAW_PATH, sep="\t")
    cleaned, audit = clean_data(raw)
    cleaned.to_csv(CLEAN_PATH, index=False)
    SUMMARY_PATH.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print(json.dumps(audit, indent=2))
    print(f"Wrote {CLEAN_PATH}")


if __name__ == "__main__":
    main()
