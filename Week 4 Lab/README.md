# Week 4 Lab: Build It with Copilot, Then Critique It

**Assignment:** Build one small Python module with GitHub Copilot, then write a critique of the generated code: what it got right, what it got wrong and what had to change. See [Week_4_Lab_Deliverable.pdf](Week_4_Lab_Deliverable.pdf)

## Submission: Student Grade Calculator

A small module that takes several assessments, each with an obtained and a maximum score, and returns the total obtained score, total maximum score, percentage and Pass/Fail status. The passing percentage is chosen by the caller. A short specification was written first. GitHub Copilot Desktop then generated the module from a single prompt. The original output was preserved unchanged, tested against an independent pytest suite and corrected.

| Section | Summary |
|---|---|
| What Copilot got right | Exact arithmetic with `Decimal`, a threshold check free of rounding errors, thorough value validation and a simple design. 25 of 34 tests passed on the original code. |
| What Copilot got wrong | `ValueError` instead of `TypeError` for wrong-type input, a hidden default pass mark of 50% and totals that could overflow to `inf`. |
| What I changed | Four small fixes: 13 lines added and 5 removed. Each was verified by a test. The corrected code passes all 34 tests. |

## The Two Versions of the Module

| File | What it is | Tests |
|---|---|---|
| [original_copilot_output/grade_calculator_copilot_original.py](original_copilot_output/grade_calculator_copilot_original.py) | **Written by GitHub Copilot.** Kept exactly as generated (Copilot named it `grade_calculator.py`), so the critique can be checked against it. | 25 passed, 9 failed |
| [grade_calculator_corrected.py](grade_calculator_corrected.py) | **Corrected by me** after review. Same code with four fixes: `TypeError` for wrong-type input (2 places), a required passing percentage and an error instead of `inf` totals. | 34 passed |

The arithmetic, the `Decimal` approach and the Pass/Fail comparison were already correct and were not changed. To see the exact difference:

```powershell
git diff --no-index original_copilot_output/grade_calculator_copilot_original.py grade_calculator_corrected.py
```

## Files

- [Specification_and_Critique.pdf](Specification_and_Critique.pdf): the specification and the critique in one document
- [copilot_prompts.md](copilot_prompts.md): the exact prompt sent to Copilot and its observed response
- [grade_calculator_corrected.py](grade_calculator_corrected.py): the final module, after my corrections
- [original_copilot_output/grade_calculator_copilot_original.py](original_copilot_output/grade_calculator_copilot_original.py): Copilot's code, unchanged
- [test_grade_calculator.py](test_grade_calculator.py): independent test suite based on the specification
- [test_results/test_report.txt](test_results/test_report.txt): test results for the original and corrected versions
- [Week_4_Lab_Deliverable.pdf](Week_4_Lab_Deliverable.pdf): assignment description

## Running

Requires Python 3.8+ and `pytest`.

```python
from grade_calculator_corrected import calculate_grade

calculate_grade([(18, 20), (15, 20), (40, 60)], passing_percentage=50)
# {'total_obtained': 73.0, 'total_maximum': 100.0, 'percentage': 73.0, 'status': 'Pass'}
```

```powershell
python -m pytest -v                                                        # grade_calculator_corrected.py
$env:GRADE_MODULE="original"; python -m pytest -v; Remove-Item Env:GRADE_MODULE   # grade_calculator_copilot_original.py
```

All scores are synthetic. No real student data is used.
