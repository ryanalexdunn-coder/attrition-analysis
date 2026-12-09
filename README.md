# Attrition Analysis

BrightPath Manufacturing has been experiencing rising employee attrition.  The People Analytics team has been asked to review employee data and identify attrition patterns.

## Business Objective
Use Python to analyze employee attrition and recommend actions for HR leaders.

## Repository Goals
- Clean and explore employee data
- Calculate attrition patterns by department, overtime, travel, and job satisfaction
- Improve code quality and reliability
- Add or improve tests
- Strengthen project documentation

## Files
- `data/employees.csv` - employee dataset
- `src/load_data.py` - data loading and cleaning helpers
- `src/metrics.py` - analysis functions
- `src/analyze_attrition.py` - main script
- `tests/` - tests for the cleaning and metric functions
- `pytest.ini` - tells pytest where to find the code in `src/`
- `CLAUDE.md` - project guidance for Claude Code

## How to Run
```bash
pip install -r requirements.txt
python src/analyze_attrition.py   # prints the attrition report (works from any folder)
pytest                            # runs the tests
```

## How the Data Is Cleaned
`clean_employee_data()` prints a warning whenever it changes or removes data, so nothing is hidden:
- Yes/No answers written as `yes`, `Y`, `1`, `TRUE` (and the "no" versions) are standardized to `Yes` / `No`.
- Rows with no `employee_id`, duplicate employees, or a blank/unrecognized `attrition` value are removed.
- Blank `overtime`, `travel_frequency` or `department` values become `Unknown` rather than being guessed.
- `job_satisfaction` outside 1-4 or blank is kept as missing (`<NA>`) rather than filled with a made-up score.
- `monthly_income` written as text like `$4,000` is converted to a number; blanks are filled with the median.

## Key Findings (current dataset of 30 employees)
- **Overall attrition is 43%.**
- **Overtime, low job satisfaction and frequent travel are all strongly linked to leaving.**
  Every employee who worked overtime left, as did every employee with satisfaction 1-2 and every frequent traveller.
- **Sales and Support** have the highest attrition (60%); **Finance** the lowest (20%).
- **Leavers earn less** (median $4,300 vs $6,200 a month).

## Caveats - Read Before Acting on the Findings
- **Overtime and low satisfaction overlap completely.** The same 13 people worked overtime *and* rated
  satisfaction 1-2, so this data cannot tell us which one drives attrition. See the
  "Overtime x Job Satisfaction" table in the report.
- **The income gap may really be a seniority gap.** Leavers average 29 years old and 2.2 years at the company;
  stayers average 39 and 8.1 years. Junior staff are paid less, so lower pay may reflect tenure, not cause leaving.
- **The sample is very small.** With about 5 people per department, one person moves a rate by 20 points.
  Treat these as signals to investigate further, not proven causes.

