import pandas as pd
import pytest

from load_data import clean_employee_data
from metrics import (
    attrition_rate,
    attrition_by_department,
    attrition_by_overtime,
    attrition_by_travel,
    attrition_by_overtime_and_satisfaction,
    average_income_by_attrition,
    satisfaction_summary,
)


def make_employees(rows):
    """Build a small cleaned dataset. Each row: (department, satisfaction, overtime, travel, income, attrition)."""
    df = pd.DataFrame(
        rows,
        columns=["department", "job_satisfaction", "overtime", "travel_frequency", "monthly_income", "attrition"],
    )
    df.insert(0, "employee_id", range(1, len(df) + 1))
    df["age"] = 30
    df["years_at_company"] = 3
    return clean_employee_data(df)


@pytest.fixture
def employees():
    return make_employees(
        [
            ("Sales", 1, "Yes", "Frequent", 4000, "Yes"),
            ("Sales", 2, "Yes", "Frequent", 4200, "Yes"),
            ("Sales", 3, "No", "Rarely", 6000, "No"),
            ("HR", 2, "Yes", "Occasional", 4500, "Yes"),
            ("HR", 3, "No", "Rarely", 6500, "No"),
            ("HR", 4, "No", "Occasional", 7000, "No"),
        ]
    )


def test_attrition_rate_returns_expected_percent(employees):
    assert attrition_rate(employees) == 50.0


def test_attrition_rate_of_empty_data_is_zero():
    empty = pd.DataFrame({"attrition": pd.Series([], dtype="string")})
    assert attrition_rate(empty) == 0.0


def test_attrition_by_department_returns_expected_columns(employees):
    result = attrition_by_department(employees)
    assert list(result.columns) == ["department", "employees", "leavers", "attrition_rate"]


def test_attrition_by_department_values_and_order(employees):
    result = attrition_by_department(employees)
    assert result["department"].tolist() == ["Sales", "HR"]
    assert result["attrition_rate"].tolist() == [66.67, 33.33]


def test_department_ties_are_listed_alphabetically():
    df = make_employees(
        [
            ("Support", 2, "Yes", "Frequent", 4000, "Yes"),
            ("Sales", 2, "Yes", "Frequent", 4000, "Yes"),
            ("Admin", 3, "No", "Rarely", 6000, "No"),
        ]
    )
    assert attrition_by_department(df)["department"].tolist() == ["Sales", "Support", "Admin"]


def test_rate_never_exceeds_100_when_ids_are_missing():
    # Rows without an ID are removed during cleaning, and groups count rows, not IDs.
    raw = pd.DataFrame(
        {
            "employee_id": [None, None, 3],
            "department": ["Sales", "Sales", "Sales"],
            "age": [30, 30, 30],
            "monthly_income": [4000, 4000, 5000],
            "job_satisfaction": [2, 2, 3],
            "overtime": ["Yes", "Yes", "No"],
            "travel_frequency": ["Frequent", "Frequent", "Rarely"],
            "years_at_company": [2, 2, 2],
            "attrition": ["Yes", "Yes", "No"],
        }
    )
    with pytest.warns(UserWarning):
        cleaned = clean_employee_data(raw)
    result = attrition_by_department(cleaned)
    assert (result["attrition_rate"] <= 100).all()


def test_satisfaction_rate_is_share_of_each_group_who_left(employees):
    # Level 2 has two people and both left, so the rate must be 100%,
    # not "2 of the 3 company leavers" (66.67%).
    result = satisfaction_summary(employees).set_index("job_satisfaction")
    assert result.loc[1, "attrition_rate"] == 100.0
    assert result.loc[2, "attrition_rate"] == 100.0
    assert result.loc[3, "attrition_rate"] == 0.0


def test_satisfaction_rate_is_zero_not_nan_when_nobody_left():
    df = make_employees(
        [
            ("Sales", 3, "No", "Rarely", 6000, "No"),
            ("HR", 4, "No", "Rarely", 6500, "No"),
        ]
    )
    assert satisfaction_summary(df)["attrition_rate"].tolist() == [0.0, 0.0]


def test_group_tables_use_the_same_column_names(employees):
    expected = ["employees", "leavers", "attrition_rate"]
    for table in [
        attrition_by_overtime(employees),
        attrition_by_travel(employees),
        satisfaction_summary(employees),
    ]:
        assert list(table.columns[-3:]) == expected


def test_attrition_by_travel(employees):
    result = attrition_by_travel(employees).set_index("travel_frequency")
    assert result.loc["Frequent", "attrition_rate"] == 100.0
    assert result.loc["Occasional", "attrition_rate"] == 50.0
    assert result.loc["Rarely", "attrition_rate"] == 0.0


def test_overtime_and_satisfaction_table_has_one_row_per_combination(employees):
    result = attrition_by_overtime_and_satisfaction(employees)
    assert list(result.columns) == ["overtime", "job_satisfaction", "employees", "leavers", "attrition_rate"]
    assert result["employees"].sum() == len(employees)


def test_income_summary_includes_median_that_resists_outliers():
    df = make_employees(
        [
            ("Sales", 2, "Yes", "Frequent", 4000, "Yes"),
            ("Sales", 2, "Yes", "Frequent", 4100, "Yes"),
            ("Sales", 2, "Yes", "Frequent", 90000, "Yes"),
            ("Sales", 3, "No", "Rarely", 5000, "No"),
        ]
    )
    result = average_income_by_attrition(df).set_index("attrition")
    assert result.loc["Yes", "avg_monthly_income"] == 32700.0
    assert result.loc["Yes", "median_monthly_income"] == 4100.0
