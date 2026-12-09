from pathlib import Path

from load_data import load_employee_data, clean_employee_data
from metrics import (
    attrition_rate,
    attrition_by_department,
    attrition_by_overtime,
    attrition_by_travel,
    attrition_by_overtime_and_satisfaction,
    average_income_by_attrition,
    satisfaction_summary,
)

# Find the data file relative to this script, so it runs from any folder.
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "employees.csv"


def print_section(title, value):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)
    print(value)


if __name__ == "__main__":
    df = load_employee_data(DATA_PATH)
    df = clean_employee_data(df)

    print_section("Overall Attrition Rate", f"{attrition_rate(df)}% ({len(df)} employees)")
    print_section("Attrition by Department", attrition_by_department(df).to_string(index=False))
    print_section("Attrition by Overtime", attrition_by_overtime(df).to_string(index=False))
    print_section("Attrition by Travel Frequency", attrition_by_travel(df).to_string(index=False))
    print_section("Monthly Income by Attrition", average_income_by_attrition(df).to_string(index=False))
    print_section("Job Satisfaction Summary", satisfaction_summary(df).to_string(index=False))
    print_section(
        "Overtime x Job Satisfaction (do these overlap?)",
        attrition_by_overtime_and_satisfaction(df).to_string(index=False),
    )
    print(
        "\nNote: groups are small (about 5 people per department), so one person can move a"
        "\nrate by 20 points. Treat these as signals to investigate, not firm conclusions."
    )
