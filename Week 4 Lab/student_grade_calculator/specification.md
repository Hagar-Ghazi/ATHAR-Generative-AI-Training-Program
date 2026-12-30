# Specification: Student Grade Calculator

*Written before any implementation was generated.*

## Purpose

The module calculates a student's total obtained score, total maximum possible score, percentage and pass/fail status from several assessment components (for example: assignment, quiz, final exam).

## Inputs

- A collection of assessments. Each assessment has:
  - an **obtained score** and
  - a **maximum possible score**.
- A **passing percentage** (the threshold for passing), configurable by the caller. Different institutions use different thresholds, so no single value may be hard-coded as the only option.

## Outputs

- **Total obtained score**: sum of all obtained scores.
- **Total maximum score**: sum of all maximum scores.
- **Percentage**: `total obtained / total maximum × 100`.
- **Status**: `"Pass"` or `"Fail"`.

## Rules

- A student passes when their percentage is **greater than or equal to** the passing percentage.
- Classification must use the actual percentage, not a value rounded in a way that changes the result (e.g. 49.6% must not become a pass at a 50% threshold).

## Validation Requirements

The module must handle the following explicitly, raising a clear error (rather than returning a misleading result or crashing with an unrelated error) for invalid input:

1. **Negative obtained scores** – invalid.
2. **Obtained score greater than its maximum score** – invalid.
3. **Empty assessment collection** – invalid; there is nothing to grade.
4. **Zero total maximum score** – must not cause division by zero; invalid. A maximum score for a single assessment should also be positive.
5. **Invalid passing percentage** – must be a number between 0 and 100 inclusive.
6. **Missing values** (e.g. `None` instead of a score) – invalid; must not be silently treated as zero.
7. **Non-numeric values** (e.g. the string `"18"`) – invalid. Booleans are not valid scores.
8. **Decimal scores** (e.g. 17.5) – valid and must be calculated correctly.
9. **Percentage exactly equal to the threshold** – Pass.
10. **Percentage slightly below / slightly above the threshold** – Fail / Pass respectively.

## Example (synthetic data)

| Assessment | Obtained | Maximum |
|---|---:|---:|
| Assignment | 18 | 20 |
| Quiz | 15 | 20 |
| Final Exam | 40 | 60 |

With a passing percentage of 50: total obtained = 73, total maximum = 100, percentage = 73.0, status = Pass.

## Out of Scope

Databases, user accounts, web/graphical interfaces, file or spreadsheet import, letter grades, weighting schemes beyond the raw maximum scores.
