import pandas as pd
import pytest

from load_data import clean_employee_data


def make_raw(**overrides):
    """A tiny raw dataset of two employees; pass column=[value1, value2] to change a column."""
    data = {
        "employee_id": [1, 2],
        "department": ["Sales", "HR"],
        "age": [30, 40],
        "monthly_income": [4000, 6000],
        "job_satisfaction": [2, 3],
        "overtime": ["Yes", "No"],
        "travel_frequency": ["Frequent", "Rarely"],
        "years_at_company": [2, 8],
        "attrition": ["Yes", "No"],
    }
    data.update(overrides)
    return pd.DataFrame(data)


def test_missing_required_column_raises_error():
    with pytest.raises(ValueError, match="attrition"):
        clean_employee_data(make_raw().drop(columns=["attrition"]))


def test_yes_no_values_are_standardized():
    cleaned = clean_employee_data(make_raw(attrition=[" yes", "N"], overtime=["y ", "no"]))
    assert cleaned["attrition"].tolist() == ["Yes", "No"]
    assert cleaned["overtime"].tolist() == ["Yes", "No"]


def test_attrition_coded_as_1_and_0_is_understood():
    cleaned = clean_employee_data(make_raw(attrition=[1, 0]))
    assert cleaned["attrition"].tolist() == ["Yes", "No"]


def test_blank_attrition_row_is_removed_with_warning():
    with pytest.warns(UserWarning, match="attrition"):
        cleaned = clean_employee_data(make_raw(attrition=[None, "No"]))
    assert cleaned["employee_id"].tolist() == [2]


def test_duplicate_employees_are_removed_with_warning():
    with pytest.warns(UserWarning, match="duplicate"):
        cleaned = clean_employee_data(make_raw(employee_id=[1, 1]))
    assert len(cleaned) == 1


def test_blank_overtime_and_travel_become_unknown_not_guessed():
    cleaned = clean_employee_data(make_raw(overtime=[None, "No"], travel_frequency=[None, "rarely"]))
    assert cleaned["overtime"].tolist() == ["Unknown", "No"]
    assert cleaned["travel_frequency"].tolist() == ["Unknown", "Rarely"]


def test_blank_satisfaction_stays_missing_and_scores_stay_whole_numbers():
    cleaned = clean_employee_data(make_raw(job_satisfaction=[None, 3]))
    assert pd.isna(cleaned.loc[0, "job_satisfaction"])
    assert cleaned.loc[1, "job_satisfaction"] == 3
    assert str(cleaned["job_satisfaction"].dtype) == "Int64"


def test_out_of_range_satisfaction_is_treated_as_missing():
    with pytest.warns(UserWarning, match="outside 1-4"):
        cleaned = clean_employee_data(make_raw(job_satisfaction=[9, 3]))
    assert pd.isna(cleaned.loc[0, "job_satisfaction"])


def test_income_written_as_text_is_parsed():
    cleaned = clean_employee_data(make_raw(monthly_income=["$4,000", "6000"]))
    assert cleaned["monthly_income"].tolist() == [4000.0, 6000.0]


def test_blank_income_is_filled_with_median_and_warns():
    raw = make_raw(
        employee_id=[1, 2, 3],
        department=["Sales", "HR", "IT"],
        age=[30, 40, 35],
        monthly_income=[4000, None, 6000],
        job_satisfaction=[2, 3, 3],
        overtime=["Yes", "No", "No"],
        travel_frequency=["Frequent", "Rarely", "Rarely"],
        years_at_company=[2, 8, 5],
        attrition=["Yes", "No", "No"],
    )
    with pytest.warns(UserWarning, match="median"):
        cleaned = clean_employee_data(raw)
    assert cleaned.loc[1, "monthly_income"] == 5000.0


def test_real_dataset_cleans_without_warnings():
    import warnings
    from pathlib import Path

    path = Path(__file__).resolve().parent.parent / "data" / "employees.csv"
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        cleaned = clean_employee_data(pd.read_csv(path))
    assert len(cleaned) == 30
