"""Run the full analysis on pseudonymised input tables.

Usage:
    python scripts/run_analysis.py --input data/raw --output outputs

Input tables (CSV, see data/README.md):
    activity.csv, tasks.csv, exams.csv, ess.csv, roster.csv
Outputs (aggregate CSVs and one figure) are written to --output.
"""
import argparse
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from la_analysis.clustering import profile_clusters  # noqa: E402
from la_analysis.features import activity_features  # noqa: E402
from la_analysis.grades import final_grades  # noqa: E402
from la_analysis.stats import bh_qvalues, partial_spearman, spearman_ci  # noqa: E402


def load(input_dir):
    p = lambda n: os.path.join(input_dir, n)
    return {
        "activity": pd.read_csv(p("activity.csv")),
        "tasks": pd.read_csv(p("tasks.csv")),
        "exams": pd.read_csv(p("exams.csv")),
        "ess": pd.read_csv(p("ess.csv")),
        "roster": pd.read_csv(p("roster.csv")),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="data/raw")
    ap.add_argument("--output", default="outputs")
    args = ap.parse_args()
    os.makedirs(args.output, exist_ok=True)

    d = load(args.input)
    feats = activity_features(d["activity"], d["roster"])
    labels, sil, _ = profile_clusters(feats)
    feats["cluster"] = labels

    grades = final_grades(d["ess"], feats, d["tasks"], d["exams"])
    D = grades.merge(feats[["cls", "pid", "breadth_share", "tugas_share", "cluster"]],
                     on=["cls", "pid"], how="left")
    D.to_csv(os.path.join(args.output, "student_grades_features.csv"), index=False)

    # Correlations with task mean B and with UTS/UAS (family for BH correction)
    tests = []
    for x in ["total", "regularity", "breadth_share", "tugas_share", "interaksi",
              "feedback", "presensi", "ESS"]:
        tests.append(("B", x, spearman_ci(D[x], D["B"])))
    for y in ["UTS", "UAS"]:
        for x in ["total", "regularity", "B", "ESS"]:
            tests.append((y, x, spearman_ci(D[x], D[y])))
        tests.append((y, "partial total | kelas",
                      {**partial_spearman(D["total"], D[y], D["cls"])}))
    rows = []
    for outcome, x, r in tests:
        rows.append({"outcome": outcome, "predictor": x, **{k: r.get(k) for k in
                     ["n", "rho", "r", "p", "ci_low", "ci_high"]}})
    T = pd.DataFrame(rows)
    T["rho_or_r"] = T["rho"].fillna(T["r"])
    T["q"] = bh_qvalues(T["p"].values)
    T.to_csv(os.path.join(args.output, "correlations_bh.csv"), index=False)

    summary = (D.groupby("cluster")
               .agg(n=("pid", "size"), median_final_primary=("final_primary", "median"),
                    median_final_activity=("final_activity", "median"))
               .round(2))
    summary.to_csv(os.path.join(args.output, "profile_summary.csv"))

    fig, ax = plt.subplots(figsize=(6, 4))
    groups = [D.loc[D.cluster == c, "final_primary"].dropna() for c in sorted(D.cluster.unique())]
    ax.boxplot(groups, tick_labels=[f"Profil {c}" for c in sorted(D.cluster.unique())])
    ax.set_ylabel("Nilai akhir (versi utama)")
    fig.tight_layout()
    fig.savefig(os.path.join(args.output, "nilai_per_profil.png"), dpi=200)

    print(f"Silhouette k=3: {sil:.3f}")
    print(summary.to_string())
    print(T[["outcome", "predictor", "n", "rho_or_r", "p", "q"]].round(4).to_string(index=False))


if __name__ == "__main__":
    main()
