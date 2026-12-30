# Build It with Copilot, Then Critique It — Student Grade Calculator

## 1. Introduction

For this assignment I chose a small Python module that turns a set of assessment scores into a total, a percentage and a Pass/Fail result. The module is deliberately small so that the focus stays on the critique: what GitHub Copilot produced, how I tested it, what it got right, what it got wrong and what I changed.

All example data in this project is synthetic.

## 2. Specification Summary

The specification (`specification.md`) was written before Copilot was used. In short:

- **Input:** a collection of assessments, each with an obtained score and a maximum score, plus a passing percentage chosen by the caller.
- **Output:** total obtained, total maximum, percentage and `"Pass"`/`"Fail"`.
- **Rule:** percentage ≥ passing percentage means Pass. Classification must not be affected by rounding.
- **Edge cases to handle:** negative scores, scores above the maximum, empty input, zero total maximum, invalid passing percentage, missing values, non-numeric values, decimal scores and scores exactly at, just below or just above the threshold.
- **Policy note:** institutions use different grading policies, so the module should not assume one.

## 3. How GitHub Copilot Was Used

- **Tool:** GitHub Copilot Desktop on Windows. Copilot's "Fusion" mode picked the model automatically ("GPT-6 Luna").
- **Project source:** only the local `student_grade_calculator` folder was added to the Copilot project. My other GitHub repositories were left unselected.
- **Prompts:** one prompt, recorded word for word in `copilot_prompts.md`. I sent no follow-up prompts.
- **What happened:** Copilot started an implementation session, but it failed at first because the "default isolated worktree conflicts with the registered folder layout". Copilot then retried directly in the existing checkout. The folder sits inside a larger git repository (my user folder), so Copilot reported that it had "Implemented grade_calculator.py on master". It then noticed unrelated uncommitted changes elsewhere in that repository and told its own sub-session to check its target folder. Those changes already existed before the assignment. Copilot did not modify them. Copilot made no commits.
- **Preservation:** as soon as `grade_calculator.py` appeared, I copied it to `original_copilot_output/` and checked that the SHA-256 hashes matched (`d7c70345…b64fd192`). After Copilot finished, I checked the hash again and it had not changed. The preserved copy was never edited.
- **File names:** to keep the two versions clearly apart, the submission uses `original_copilot_output/grade_calculator_copilot_original.py` for Copilot's untouched code and `grade_calculator_corrected.py` for my corrected version. Renaming did not change the content (same hash).

Copilot's own summary said the code "validates malformed and out-of-range input, and keeps pass/fail classification independent of display rounding; focused assertions and `py_compile` passed." Those assertions were not saved in the project, so I could not check them. I therefore wrote my own test suite from the specification.

## 4. What Copilot Got Right

On the core requirements, the original implementation was better than I expected. **25 of my 34 tests passed against it unchanged.**

1. **Correct arithmetic, including decimals.** The specification example `[(18,20),(15,20),(40,60)]` gives 73 / 100 / 73.0% / Pass. `[(17.5,20),(12.25,20)]` gives 29.75 / 40 / 74.375%. Tests: `test_normal_scores_example_from_specification`, `test_decimal_scores`.

2. **Floating-point safety through `Decimal`.** Every number is converted with `Decimal(str(value))` before summing:
   ```python
   number = Decimal(str(value))
   ```
   This handles a case that a plain float version would get wrong. In float arithmetic, `0.7 + 0.1` is `0.7999999999999999`, so `[(0.7,1),(0.1,1)]` would come out at 39.999…% and Fail a 40% threshold. Copilot's version correctly returns exactly 40% and Pass (`test_float_rounding_does_not_flip_exact_threshold`).

3. **The threshold comparison avoids division and rounding.**
   ```python
   if total_obtained * Decimal("100") >= passing * total_maximum
   ```
   Cross-multiplying means the Pass/Fail decision never depends on a rounded percentage. Exactly 50% passes, 49.99% fails, 50.01% passes and 49.5% (`99/200`) is not rounded up into a pass. All of the boundary tests passed.

4. **Thorough value validation.** Negative scores, scores above the maximum, a zero or negative maximum, empty input, thresholds outside 0–100, `NaN`/`inf` values and malformed pairs such as `(18,)` are all rejected with readable messages that name the assessment, e.g. *"Assessment 1 obtained score cannot exceed its maximum score."*. Division by zero cannot happen, because every maximum must be positive and at least one assessment is required.

5. **Booleans are rejected on purpose.** In Python `True` is an `int`, so a naive `isinstance(value, int)` check would accept `True` as a score of 1. Copilot checks `isinstance(value, bool)` first. Strings such as `"18"` and `None` are also rejected rather than converted or treated as 0.

6. **It followed the "keep it simple" instruction.** There is one public function, one small helper, no classes and no third-party dependencies. The code is about 80 lines. It also accepts any iterable (for example a generator), not just a list.

## 5. What Copilot Got Wrong

None of these is a dramatic arithmetic bug. They are the kind of issues a reviewer is meant to catch. Each one was reproduced with the original code.

### Issue 1: Wrong exception type for wrong-type input

**Generated code:**
```python
def _as_decimal(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise ValueError(f"{name} must be a number.")
```
```python
    try:
        assessment_iterator = iter(assessments)
    except TypeError:
        raise ValueError("Assessments must be a non-empty iterable of score pairs.") from None
```

**Problematic input:** `calculate_grade([("18", 20)], 50)`, `calculate_grade([(None, 20)], 50)`, `calculate_grade(EXAMPLE, "50")`, `calculate_grade(None, 50)`.

**Expected behaviour:** the specification asks for a clear error for missing and non-numeric values. In Python, a value of the wrong *type* is normally reported with `TypeError` (for example `abs("x")` or `sum(["a"])`). `ValueError` is kept for a value of the right type that is out of range.

**Actual behaviour:** all of these raised `ValueError`. In the `iter()` case, Copilot actually caught the correct `TypeError` and converted it into a `ValueError`.

**How it was discovered:** `test_wrong_type_score_raises_type_error`, `test_wrong_type_passing_percentage_raises_type_error` and `test_non_iterable_assessments_raises_type_error` failed (7 test cases in total).

**Why it matters:** a caller cannot tell "the data is the wrong kind" apart from "the number is out of range" without parsing message strings. Code that follows the normal convention (`except TypeError`) will not catch these errors. The messages themselves are fine, so this is a design flaw rather than a crash. I should be honest that the specification did not name an exception type, so this test encodes my interpretation of "clear error".

### Issue 2: A hidden default grading policy (`passing_percentage=50`)

**Generated code:**
```python
def calculate_grade(assessments, passing_percentage=50):
```

**Problematic input:** `calculate_grade([(18,20),(15,20),(40,60)])`, with the threshold omitted.

**Expected behaviour:** the specification says the threshold is "configurable by the caller" and that the module must not assume one institution's policy.

**Actual behaviour:** the call succeeded and silently used 50%, returning `'status': 'Pass'`. Neither the docstring nor the summary Copilot gave me mentions this default.

**How it was discovered:** code inspection, confirmed by `test_passing_percentage_must_be_supplied` (failed: *DID NOT RAISE TypeError*).

**Why it matters:** this is exactly the unstated assumption the specification warned against. A program written for a department with a 60% pass mark that forgets the argument would quietly mark 55% students as passing. Nothing would signal the mistake.

### Issue 3: Results can overflow to infinity

**Generated code:**
```python
    return {
        "total_obtained": float(total_obtained),
        "total_maximum": float(total_maximum),
        ...
```

**Problematic input:** `calculate_grade([(1e308, 1e308), (1e308, 1e308)], 50)` (synthetic and extreme).

**Expected behaviour:** valid results or an error if the totals cannot be represented.

**Actual behaviour:** `{'total_obtained': inf, 'total_maximum': inf, 'percentage': 100.0, 'status': 'Pass'}`. The sum is exact inside `Decimal`, but converting it back to `float` overflows. The function returns `inf` as a "total score" even though Copilot had rejected `inf` as an *input*.

**How it was discovered:** an edge-case probe, then `test_outputs_are_finite_numbers` (failed: `isfinite(inf)` is False).

**Why it matters:** real grades will never be this large, so the practical risk is low. I include it because it is a real inconsistency: the function validates its inputs carefully but does not validate its own outputs.

### Limitation (documented, not fixed): the displayed percentage can contradict the status

`calculate_grade([(Decimal('49.99999999999999999'), 100)], 50)` returns `'percentage': 50.0, 'status': 'Fail'`. The status is correct, because the true value is below 50%. However, the percentage is converted to a float and shows 50.0, which a reader would take as a pass. This is the other side of Copilot's good decision in point 3 of Section 4: classification uses the exact value, but the reported value is rounded. It only shows up with more than about 16 significant digits, so I left it unchanged and recorded it here.

### Assumptions Copilot made

- **Missing scores are not treated as zero:** correct; `None` is rejected.
- **Decimal marks are allowed:** correct and handled exactly.
- **Exceeding the maximum is not allowed:** correct; no bonus marks are possible. A different policy would need a code change.
- **Equality with the threshold means Pass:** correct and matches the specification.
- **Rounding before classification:** none, which is correct.
- **Default threshold of 50%:** an unstated assumption (Issue 2).
- **Input shape:** Copilot chose plain `(obtained, maximum)` tuples with no assessment names. This is valid, but the natural input from the specification table, a dict such as `{"Quiz": (15, 20)}`, fails with *"Assessment 1 must contain exactly two values"*. That message is confusing, because the values look fine to the user. I am noting this as a usability limitation rather than a bug.
- **Integer totals come back as floats** (`73.0` instead of `73`). This is numerically equal and harmless, but slightly surprising.

## 6. Changes I Made

All changes are in `grade_calculator_corrected.py`. Copilot's file, `original_copilot_output/grade_calculator_copilot_original.py`, is unchanged (same SHA-256 hash before and after). The complete diff is 13 lines added and 5 removed.

| # | Original behaviour | Modified behaviour | Reason | Verified by | Result |
|---|---|---|---|---|---|
| 1 | Wrong-type score or threshold → `ValueError("... must be a number.")` | `TypeError("... must be a number, not str.")` | Python convention; lets callers tell type errors from range errors | `test_wrong_type_score_raises_type_error` ×3, `test_wrong_type_passing_percentage_raises_type_error` ×3 | 6/6 pass |
| 2 | Non-iterable `assessments` → caught `TypeError`, re-raised as `ValueError` | Raises `TypeError` | Same reason as change 1 | `test_non_iterable_assessments_raises_type_error` | pass |
| 3 | `passing_percentage=50` default | Required parameter; the docstring explains why | The specification says not to assume one grading policy | `test_passing_percentage_must_be_supplied` | pass |
| 4 | Totals could be returned as `inf` | Raises `ValueError("Total scores are too large to represent.")` if a returned total is not finite | Outputs should satisfy the same "finite number" rule as inputs | `test_outputs_are_finite_numbers` | pass |

Out-of-range values (negative, above maximum, `NaN`/`inf` inputs, invalid thresholds) still raise `ValueError`, as before. I did not change the arithmetic, the `Decimal` approach or the threshold comparison, because the tests showed they were already correct. I also left the percentage display limitation and the integer-as-float output unchanged, because fixing them would mean changing the return types, which is more refactoring than the problems justify.

## 7. Testing Results

The test suite (`test_grade_calculator.py`) has 34 test cases written from the specification. It can run against either version through the `GRADE_MODULE` environment variable. Full raw output for both runs is in `test_results/test_report.txt`.

| Version | Passed | Failed |
|---|---:|---:|
| Original Copilot code | 25 | 9 |
| Corrected code | 34 | 0 |

The nine original failures were seven wrong-exception-type cases (Issue 1), one missing-threshold case (Issue 2) and one overflow case (Issue 3). Every arithmetic, boundary, empty-input, zero-maximum and range-validation test passed on the original.

## 8. Overall Evaluation

**Was Copilot useful?** Yes. From one prompt and a short specification it produced a working, readable module that got every calculation and boundary case right. It also used `Decimal` with cross-multiplication for the threshold, which avoids a floating-point trap I would probably not have handled myself on a first attempt.

**Where did it need supervision?** In two places. First, in the code: it filled gaps in the specification with its own choices, such as the 50% default and `ValueError` for everything, without saying so. It also validated inputs more carefully than outputs. Second, in the process: after its isolated worktree failed, it fell back to working directly in my main checkout (the repository that holds my whole user folder) and paused at a "repository trust" prompt. It handled this carefully, but I would not have wanted it to have trusted access to that whole repository for a single-file task. Its claim that "focused assertions … passed" could not be checked, because no test file was left behind.

**What did testing reveal?** Mostly that the code was correct. The failures came from tests that asked questions Copilot's own summary did not raise: what happens if the threshold is left out, what kind of error a caller receives and whether the outputs are always valid. Two of the three issues are matters of interpretation, as I noted above. The third (overflow) is a real but unlikely defect.

**Why review AI-generated code?** Copilot's summary sounded complete and confident. The code looked clean, ran and produced correct answers for the obvious example. None of the three issues would appear in a quick manual check. They only showed up through deliberate edge-case testing and by reading each line against the specification. AI assistants write plausible code quickly, but deciding whether it matches the actual requirements, including the unstated assumptions, is still the reviewer's job.
