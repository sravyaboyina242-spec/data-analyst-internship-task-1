# Task 1 — Cleaning Summary

## Dataset

This submission uses the public Kaggle **Customer Personality Analysis** dataset. The raw file is stored at `data/raw/marketing_campaign.csv`. It contains customer demographics, purchasing behaviour, campaign responses, and channel activity.

## Before cleaning

The raw file contained 2,240 rows and 29 columns. It had 24 missing `Income` values, two implausible `Year_Birth` values before 1900, and categorical values that needed standardization. There were no exact duplicate rows and no duplicate customer IDs. The customer enrollment date was stored as text in `DD-MM-YYYY` format.

## Cleaning actions

1. Renamed every column to lowercase `snake_case`.
2. Removed exact duplicate rows and duplicate customer IDs while keeping the first record.
3. Trimmed whitespace from text fields.
4. Standardized `education` values to lowercase labels and converted `2n Cycle` to `2n_cycle`.
5. Grouped the inconsistent `Absurd`, `Alone`, and `YOLO` marital-status labels into analytically useful values: `other` or `single`.
6. Parsed `dt_customer` with the day-first format and saved it consistently as `YYYY-MM-DD`.
7. Replaced birth years before 1900 with missing values and median-imputed them from valid birth years.
8. Median-imputed the 24 missing incomes; the imputation value is recorded in `data/processed/cleaning_summary.json`.
9. Converted numeric columns to numeric types and binary/count fields to integer types.
10. Removed the constant technical columns `z_costcontact` and `z_revenue`, which contain no analytical variation.

## Result

The cleaned file is `data/processed/customer_personality_cleaned.csv`. It contains 2,240 rows and 27 columns, with zero missing cells and zero duplicate rows. The full audit trail is available in `data/processed/cleaning_summary.json`.

## Reproduce

From the repository root:

```bash
pip install -r requirements.txt
python src/clean_data.py
```
