"""Behavioural features from LMS activity logs.

Definitions follow the analysis scripts used for the article:
- The class window is the set of sessions in which the class had any
  view or download activity.
- total: views + downloads inside the window.
- regularity: share of windowed sessions with at least one action.
- breadth_share: share of the categories available in the class that the
  student touched inside the window.
- tugas_share: share of the student's windowed actions on tasks.
"""
import numpy as np
import pandas as pd

ACTIONS = ("view", "download")


def class_windows(act: pd.DataFrame) -> dict:
    """Map class -> sorted list of sessions with activity (the class window)."""
    a = act[act["action"].isin(ACTIONS)]
    cs = a.groupby(["cls", "session"], as_index=False)["count"].sum()
    return {
        c: sorted(g.loc[g["count"] > 0, "session"].tolist())
        for c, g in cs.groupby("cls")
    }


def activity_features(act: pd.DataFrame, roster: pd.DataFrame) -> pd.DataFrame:
    """Compute per-student features for every row of `roster` (cls, pid).

    `act` columns: cls, pid, session, category, action, count.
    Students with no windowed activity receive zeros.
    """
    a = act[act["action"].isin(ACTIONS)].copy()
    win = class_windows(a)
    in_win = [s in set(win.get(c, [])) for c, s in zip(a["cls"], a["session"])]
    a = a[in_win]
    avail = a.groupby("cls")["category"].apply(lambda s: set(s)).to_dict()

    rows = []
    for (c, pid), g in a.groupby(["cls", "pid"]):
        W = len(win[c])
        total = float(g["count"].sum())
        active = int((g.groupby("session")["count"].sum() > 0).sum())
        cats = g.groupby("category")["count"].sum()
        n_av = len(avail[c])
        rows.append({
            "cls": c,
            "pid": pid,
            "total": total,
            "regularity": active / W if W else 0.0,
            "breadth_share": (int((cats > 0).sum()) / n_av) if n_av else 0.0,
            "tugas_share": float(cats.get("Tugas", 0.0)) / total if total > 0 else 0.0,
        })
    feats = pd.DataFrame(rows, columns=["cls", "pid", "total", "regularity",
                                        "breadth_share", "tugas_share"])
    out = roster[["cls", "pid"]].drop_duplicates().merge(feats, on=["cls", "pid"], how="left")
    return out.fillna({"total": 0.0, "regularity": 0.0,
                       "breadth_share": 0.0, "tugas_share": 0.0})
