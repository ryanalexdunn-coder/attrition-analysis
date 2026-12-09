import warnings

import pandas as pd

REQUIRED_COLUMNS = [
    "employee_id",
    "department",
    "age",
    "monthly_income",
    "job_satisfaction",
    "overtime",
    "travel_frequency",
    "years_at_company",
    "attrition",
]

# Different HR systems write yes/no answers in different ways.
# Anything not listed here is treated as missing.
YES_NO_VALUES = {
    "yes": "Yes",
    "y": "Yes",
    "1": "Yes",
    "true": "Yes",
    "no": "No",
    "n": "No",
    "0": "No",
    "false": "No",
}

VALID_SATISFACTION_SCORES = [1, 2, 3, 4]


def load_employee_data(path) -> pd.DataFrame:
    df = pd.read_csv(path)
    return df


def standardize_yes_no(values: pd.Series) -> pd.Series:
    """Turn values like 'yes', ' Y ', 1 or 'TRUE' into 'Yes' or 'No'."""
    text = values.astype("string").str.strip().str.lower()
    return text.map(YES_NO_VALUES)


def clean_employee_data(df: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    cleaned = df.copy()

    # Rows without an employee ID cannot be counted reliably, so remove them.
    no_id = cleaned["employee_id"].isna()
    if no_id.any():
        warnings.warn(f"Removed {no_id.sum()} row(s) with no employee_id.")
        cleaned = cleaned[~no_id]

    # The same employee listed twice would be counted twice.
    duplicates = cleaned["employee_id"].duplicated()
    if duplicates.any():
        warnings.warn(f"Removed {duplicates.sum()} duplicate employee_id row(s).")
        cleaned = cleaned[~duplicates]

    # Attrition is the outcome we measure, so we cannot guess it.
    cleaned["attrition"] = standardize_yes_no(cleaned["attrition"])
    unknown_attrition = cleaned["attrition"].isna()
    if unknown_attrition.any():
        warnings.warn(
            f"Removed {unknown_attrition.sum()} row(s) with a blank or unrecognized attrition value."
        )
        cleaned = cleaned[~unknown_attrition]

    # Blank answers become "Unknown" instead of being guessed,
    # so they show up as their own group in the report.
    cleaned["department"] = cleaned["department"].fillna("Unknown").astype(str).str.strip()
    cleaned["overtime"] = standardize_yes_no(cleaned["overtime"]).fillna("Unknown")
    cleaned["travel_frequency"] = (
        cleaned["travel_frequency"].fillna("Unknown").astype(str).str.strip().str.capitalize()
    )

    # Satisfaction must be a whole number from 1 to 4. Anything else is kept as missing
    # (shown as <NA> in the report) rather than filled with a made-up score.
    satisfaction = pd.to_numeric(cleaned["job_satisfaction"], errors="coerce")
    out_of_range = satisfaction.notna() & ~satisfaction.isin(VALID_SATISFACTION_SCORES)
    if out_of_range.any():
        warnings.warn(
            f"Treated {out_of_range.sum()} job_satisfaction value(s) outside 1-4 as missing."
        )
        satisfaction = satisfaction.where(~out_of_range)
    cleaned["job_satisfaction"] = satisfaction.astype("Int64")

    # Income may arrive as text like "$4,000". Blanks are filled with the median income.
    income_text = cleaned["monthly_income"].astype("string").str.replace(r"[$,]", "", regex=True)
    income = pd.to_numeric(income_text, errors="coerce")
    if income.isna().any():
        warnings.warn(
            f"Filled {income.isna().sum()} blank or unreadable monthly_income value(s) with the median."
        )
        income = income.fillna(income.median())
    cleaned["monthly_income"] = income

    return cleaned.reset_index(drop=True)
