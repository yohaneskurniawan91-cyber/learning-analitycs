# Changelog: v33 -> v34 (rewrite on a verified pipeline)

## Summary
The manuscript is rewritten around three findings (activity follows the assignment calendar; three descriptive profiles that are stable but not validated; timing indicators not associated with exam performance after correction). Every number in v34 comes from `pipeline/` (n = 216). Figures are regenerated in English and Indonesian. The v33 figures used non-reproducible data and are not used.

## Privacy and identifiers
- Raw student names and NIMs removed from all scripts, outputs, README and CHANGELOG. Previous versions listed three NIMs in these files; they are now referred to by codes E1, E2a and E2b.
- Pseudonymisation is applied at the first step (`01_build_dataset.py`) using HMAC-SHA256 of "class|NIM" with the key outside the folder. The raw "Nama Mahasiswa" and "NIM" columns are not carried into any saved file.
- Pseudonym convention verified against the existing grade table (pid matches HMAC of class|NIM).

## Sample and exclusions
- 219 enrolled -> 216 analysed; 23,422 raw events -> 23,280 analysed (23,422 - 48 - 79 - 13 - 2 = 23,280).
- E1 (no assignment file, not in grade table): excluded.
- E2a and E2b: excluded as incomplete or not representative records. Not described as outliers: under Tukey's fences the lower fence for total actions is negative (no statistical outlier).
- Correction to the earlier recommendation: the exclusion criterion cannot be described as "applied before results were examined". The criterion was formulated after an earlier review of the data, and the manuscript states this. Results at n = 218 are reported (Table 9).
- Sensitivity (n = 218): session totals 14.34 vs 1.98 (main 14.42 vs 1.99); cluster sizes 89/88/41; adjusted Rand index 0.94 on the 216 common students; exam correlations identical; assignment-grade correlations change by 0.01 or less.

## Analysis corrections
- Session comparison: two tests are now reported. The student-level paired Wilcoxon (Table 4 method) is the primary test. The cell-level Mann-Whitney used in the earlier draft is shown as a sensitivity: materials p = 0.31 and video p = 0.07 (not significant), total actions p < 0.001. The earlier draft reported materials and video as significant without this caveat.
- Bootstrap stability: the median ARI is now 0.905 (5-95%: 0.752-1.000). The earlier run gave 0.937 for the same method. The difference comes from row order (k-means and the bootstrap depend on row position); rows are now sorted by pseudonym in `01_build_dataset.py`, so the result is deterministic.
- Cluster sizes (k = 3): 86 / 90 / 40 (earlier 85 / 91 / 40 before the row-order fix). Silhouette 0.399.
- Kruskal-Wallis across profiles: Mid Exam p = 0.858, Final Exam p = 0.871 (earlier 0.728), assignment grade p = 0.150.
- Weekend share vs Mid Exam: crude rho = 0.227, q = 0.067 (not significant after BH over 33 tests). Class-controlled rho = 0.025, q = 0.917. Previously reported as q = 0.04 (timing-only family): removed.
- New: class-controlled partial Spearman (rank residualisation on class), BH over 33 tests. Result: active calendar days vs assignment grade rho = 0.203, p = 0.003, q = 0.026 (exploratory; not present in the crude analysis, q = 0.501). The Engagement Score shows partial rho 0.26-0.35, q <= 0.006; it shares its data source with the log and is not interpreted as independent evidence.
- Timing indicators now computed inside the pipeline (`05_timing_indicators.py`). Definitions were checked against an earlier per-student file before that file was retired (maximum absolute difference 0.00000 for days, night, late, weekend, Rw and R).

## Removed from the manuscript
- Self-regulation survey (RQ5): removed from the main text. Survey collected; analysis reported separately or on request. Methods and Limitations state this.
- Derived final grade (former Section 4.9) and the sensitivity grade with activity score: removed.
- The 4.15% session-order claim: removed (log check: 0 of 23,064 consecutive pairs decrease).
- Composite timing score from the per-student file: not used (could not be reproduced from the log).
- Algorithm comparison (Calinski-Harabasz, Davies-Bouldin), access ratios, and the random-forest and LPA analyses from the uploaded results documents: not in this pipeline and not reported.
- Wording "membuktikan" and "prediktor terpenting": removed; claims are described as consistent with, exploratory, or descriptive.

## Figures and tables
- Figure 1 (hour distribution), Figure 2 (session activity), Figure 3 (profiles), Figure 4 (timing vs exams): regenerated from the pipeline in English and Indonesian versions (`figures/*_en.png`, `figures/*_id.png`).
- Hour distribution (v33 Table 2 values 7.7/25.3/26.5/26.7/13.9% replaced): 00-06 23.3%, 07-08 14.2%, 09-12 25.0%, 13-16 13.5%, 17-20 13.5%, 21-23 10.5%.
- Export cutoff 28 November 2026 applied everywhere. The 3 December date remains only as the Final Exam deadline for two classes, which falls after the cutoff and is stated as a limitation.
- Tables 2-9 are generated from the pipeline JSON outputs.

## Open items before submission
1. Confirm the two exclusions with the lecturer records (E2a and E2b). Confirm whether E2b's assignment grade should be included.
2. Add the grade pipeline (features_B.pkl producer) to the release. Current grades depend on it.
3. Verify every reference marked [AUTHORS TO VERIFY]: Bannert et al. (2014), MacQueen (1967), Tukey (1977), von Elm et al. (2007). Verify Sevima Edlink access date and the ESS components against the official guide.
4. Complete placeholders: ethics approval and permit letter numbers, consent procedure for the survey, affiliation, ORCID, funding statement, AI-tool disclosure, STROBE checklist.
5. Confirm competing-interest statement wording (author is lecturer and assessor) and whether the journal requires an independent re-assessment of a sample of grades. This is strongly recommended.
6. Language check of the English version by a professional editor.
7. Decide whether the Indonesian version is submitted with the English version or kept as a companion text.
