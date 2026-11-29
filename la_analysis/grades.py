"""Engagement Score (ESS) and final-grade computation.

Primary final grade (ESS-only engagement component):
    Nakhir = 0.2*B + 0.1*ESS + 0.2*UTS + 0.5*UAS

Sensitivity version (activity component replaces ESS in the 10% slot):
    Nakhir_act = 0.2*B + 0.1*(0.5*ESS + 0.5*activity)
    activity   = mean of percentile ranks (0-100) of total and regularity

B is the weighted mean of valid task scores. A task is valid when the
lecturer marked it as gradable; weights are taken from the input file.
Only students with all four components are included in the final grade.
"""
import numpy as np
import pandas as pd
from scipy.stats import rankdata

ESS_WEIGHTS = {"interaksi": 0.30, "feedback": 0.30, "presensi": 0.40}


def ess(df: pd.DataFrame) -> pd.Series:
    """ESS from the three components (each 0-100)."""
    return sum(w * df[k] for k, w in ESS_WEIGHTS.items())


def task_mean(tasks: pd.DataFrame) -> pd.DataFrame:
    """B per student. `tasks` columns: cls, pid, score, valid, weight."""
    v = tasks[tasks["valid"].astype(bool)]
    rows = []
    for (c, pid), g in v.groupby(["cls", "pid"]):
        rows.append({"cls": c, "pid": pid,
                     "B": float(np.average(g["score"], weights=g["weight"]))})
    return pd.DataFrame(rows, columns=["cls", "pid", "B"])


def exam_wide(exams: pd.DataFrame) -> pd.DataFrame:
    """Wide UTS/UAS table using only scored rows. Columns: cls, pid, exam, status, score."""
    s = exams[exams["status"] == "scored"]
    w = s.pivot_table(index=["cls", "pid"], columns="exam", values="score", aggfunc="first")
    return w.reset_index().rename_axis(None, axis=1)


def activity_score(feats: pd.DataFrame) -> pd.Series:
    """Mean percentile rank (0-100) of total activity and regularity."""
    pr_total = rankdata(feats["total"], method="average") / len(feats) * 100
    pr_reg = rankdata(feats["regularity"], method="average") / len(feats) * 100
    return pd.Series((pr_total + pr_reg) / 2, index=feats.index)


def final_grades(ess_df, feats, tasks, exams) -> pd.DataFrame:
    """Return one row per student with B, ESS, UTS, UAS and both final-grade versions."""
    D = ess_df[["cls", "pid", "interaksi", "feedback", "presensi"]].copy()
    D["ESS"] = ess(D)
    D = D.merge(task_mean(tasks), on=["cls", "pid"], how="left")
    D = D.merge(exam_wide(exams), on=["cls", "pid"], how="left")
    D = D.merge(feats[["cls", "pid", "total", "regularity"]], on=["cls", "pid"], how="left")
    complete = D[["B", "ESS", "UTS", "UAS"]].notna().all(axis=1)
    D["activity"] = np.nan
    D.loc[complete, "activity"] = activity_score(D.loc[complete].assign(
        total=D.loc[complete, "total"], regularity=D.loc[complete, "regularity"])).values
    D["final_primary"] = np.where(complete,
        0.2 * D["B"] + 0.1 * D["ESS"] + 0.2 * D["UTS"] + 0.5 * D["UAS"], np.nan)
    D["final_activity"] = np.where(complete,
        0.2 * D["B"] + 0.1 * (0.5 * D["ESS"] + 0.5 * D["activity"])
        + 0.2 * D["UTS"] + 0.5 * D["UAS"], np.nan)
    return D
