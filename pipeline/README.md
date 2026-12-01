# Pipeline: raw Edlink log -> manuscript numbers (n = 216)

No raw identifiers are written by any script. Students are pseudonymised with HMAC-SHA256 of "class|NIM" (16 hex characters).
The key is stored outside this folder (/home/claude/work/secret/pseudo_key.bin) and must never be copied here or into any output.

Run order (from this folder):
1. `01_build_dataset.py`          raw log + grade table -> events.pkl, students.pkl (main; excludes E1, E2a, E2b)
   `01_build_dataset.py _sens`    same, excludes E1 only -> events_sens.pkl, students_sens.pkl (n = 218)
2. `05_timing_indicators.py` [_sens]  per-student timing indicators -> timing_indicators.pkl (definitions in the docstring)
3. `02_analyses.py`              class summary, session cells, k-means (k = 2, 3, 4), bootstrap ARI, Spearman with BH -> results.json
4. `03_session_table.py`         Table 4 method (student-level paired Wilcoxon) -> table4.json
5. `04_timing.py`                hour blocks per class and per session; session-order check -> timing.json
6. `06_sensitivity.py`           n = 216 vs n = 218 (needs step 1 and 2 with _sens) -> sensitivity.json, sensitivity_corr.json
7. `07_figures_and_numbers.py`   figures/fig1-4_{en,id}.png and manuscript_numbers.json
8. `08_grades_and_partial.py`    class-controlled partial Spearman (BH over 33 tests) and grade descriptives -> grades_partial.json
9. `09_tables.py`                session, class and profile table values -> tables.json

Sample flow (pseudonymous codes; see excluded_pseudonyms.txt)
- 219 students in raw log (23,422 events)
- E1: no assignment file; not in grade table (48 events) -> 218
- E2a: no Mid Exam, Final Exam or assignment grade (79 events); E2b: 13 events, no Mid Exam or Final Exam grade -> 216
- 2 comment events (class 24H) not analysed
- Sessions 1-12; events on or after 29 Nov 2026 removed (none present)
- Analysed: 216 students, 23,280 events

External inputs (not part of this folder; must be added before release)
- Grade table /home/claude/work/lap/features_B.pkl (columns cls, pid, ESS, B, UTS, UAS, grade). Produced by the earlier grade pipeline, which is not yet in this folder.
- Self-regulation survey: raw data not in the uploads; RQ5 is not analysed in this version.

Privacy note: the .pkl files contain pseudonymised student-level data. Do not publish them. Earlier working files under /home/claude/work/sim/ contain raw identifiers and must not be shared.
