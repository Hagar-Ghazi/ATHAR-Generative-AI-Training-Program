# GitHub Copilot Prompts Log

This file records every prompt submitted to GitHub Copilot Desktop, exactly as sent, together with relevant observations of Copilot's response.

- **Application:** GitHub Copilot Desktop (Windows), installed at `%LOCALAPPDATA%\Programs\GitHub Copilot`
- **Workspace:** `student_grade_calculator/`
- **Specification written before the first prompt:** `specification.md`
- **Model:** chosen automatically by Copilot ("Copilot Fusion selected GPT-6 Luna because it was the best choice out of the models available in your plan.")
- **Project source added in Copilot:** only the local folder `C:\Users\WellCome\Downloads\student_grade_calculator`. No other GitHub repositories were added.

---

## Prompt 1 – Initial implementation

**Exact prompt submitted:**

```
Implement a small Python module named grade_calculator.py based on the requirements in specification.md.

The module should calculate the total obtained score, total maximum score, percentage, and pass/fail status using a configurable passing percentage.

Keep the implementation simple, readable, and appropriate for a small academic assignment.

Use appropriate Python functions and input validation where necessary.

Do not create a web application, database, graphical interface, or unnecessary classes and dependencies.

Please generate the implementation and explain the main design decisions.
```

**Date submitted:** 2026-12-03

**Observed response (from the Copilot Desktop conversation, as displayed):**

- "Copilot Fusion selected GPT-6 Luna because it was the best choice out of the models available in your plan."
- Copilot started a session called "Implement grade calculator". The first attempt failed ("Couldn't start Implement grade calculator"). Copilot then retried "with the existing checkout because the default isolated worktree conflicts with the registered folder layout".
- The session card reported: "Implemented grade_calculator.py on master. calculate_grade accepts an iterable of (obtained, maximum) pairs…" (truncated in the UI).
- Copilot then said that the session was "blocked at the repository trust gate" and waiting on a repository trust decision.

- Copilot then reported that "the reported diff points to unrelated files" under `Desktop/Agentic Project/`. It asked its implementation session "to pause and verify its target folder", and the session confirmed the module was in the attached folder and the unrelated changes were untouched. (Those changes were already in `git status` before this assignment started, so they were not made by Copilot.) This was an internal Copilot-to-Copilot step; I did not type a follow-up prompt.
- Final message (as displayed): "Implemented the calculator against the specification. It uses a small `calculate_grade` function with `Decimal`-backed score/threshold comparisons, validates malformed and out-of-range input, and keeps pass/fail classification independent of display rounding; focused assertions and `py_compile` passed."
- The "focused assertions" Copilot mentions were not saved as a file in the project, so they could not be inspected or re-run.

**Total prompts typed to Copilot: 1.** No follow-up prompts were sent. All later corrections were made by hand during review.

**Files produced:** `grade_calculator.py` (3,119 bytes, written 17:38:59). Copilot made no git commit; the latest commit in the parent repository was unchanged.

**Preservation:** the file was copied to `original_copilot_output/` immediately, before anything was reviewed or modified. Both files had the same SHA-256 hash: `D7C703456DF0988A7728B673FF1B3781A32051E3559F99AE746777E9B64FD192`.

**File names in the submission:** to make the two versions easy to tell apart, the files were later renamed. The content was not changed, and the hash is identical.

- `original_copilot_output/grade_calculator_copilot_original.py`: Copilot's code exactly as generated (Copilot created it as `grade_calculator.py`).
- `grade_calculator_corrected.py`: the same code after the corrections described in the critique.
