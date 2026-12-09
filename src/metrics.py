import pandas as pd

# All functions below expect data that has already been through clean_employee_data(),
# so attrition is always exactly "Yes" or "No".


def attrition_rate(df: pd.DataFrame) -> float:
    if len(df) == 0:
        return 0.0
    leavers = df[df["attrition"] == "Yes"]
    return round((len(leavers) / len(df)) * 100, 2)


def attrition_by_group(df: pd.DataFrame, columns) -> pd.DataFrame:
    """Count employees and leavers in each group, and the % of each group who left.

    Groups with a missing value are kept (shown as <NA>) so no one disappears from the report.
    """
    grouped = df.groupby(columns, dropna=False).agg(
        employees=("attrition", "size"),
        leavers=("attrition", lambda s: (s == "Yes").sum()),
    )
    grouped["attrition_rate"] = round((grouped["leavers"] / grouped["employees"]) * 100, 2)
    return grouped.reset_index()


def attrition_by_department(df: pd.DataFrame) -> pd.DataFrame:
    result = attrition_by_group(df, "department")
    # Highest attrition first; ties are listed alphabetically so the order never changes.
    return result.sort_values(
        ["attrition_rate", "department"], ascending=[False, True]
    ).reset_index(drop=True)


def attrition_by_overtime(df: pd.DataFrame) -> pd.DataFrame:
    return attrition_by_group(df, "overtime")


def attrition_by_travel(df: pd.DataFrame) -> pd.DataFrame:
    return attrition_by_group(df, "travel_frequency")


def satisfaction_summary(df: pd.DataFrame) -> pd.DataFrame:
    return attrition_by_group(df, "job_satisfaction").sort_values("job_satisfaction").reset_index(drop=True)


def attrition_by_overtime_and_satisfaction(df: pd.DataFrame) -> pd.DataFrame:
    """Shows whether overtime and low satisfaction affect the same people."""
    return attrition_by_group(df, ["overtime", "job_satisfaction"])


def average_income_by_attrition(df: pd.DataFrame) -> pd.DataFrame:
    # The median is shown too because one very high salary can distort the average.
    return (
        df.groupby("attrition")["monthly_income"]
        .agg(avg_monthly_income="mean", median_monthly_income="median")
        .round(2)
        .reset_index()
    )
