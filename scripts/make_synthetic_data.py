"""Generate random synthetic tables with the same schema as the real inputs.

Use it to test the pipeline without any student data:
    python scripts/make_synthetic_data.py --output data/synthetic
    python scripts/run_analysis.py --input data/synthetic --output outputs_synthetic
"""
import argparse
import os

import numpy as np
import pandas as pd

CLASSES = ["24D", "24E", "24F", "24G", "24H"]
CATEGORIES = ["Materi", "Tugas", "Video Conference", "Quiz"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", default="data/synthetic")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--per_class", type=int, default=44)
    args = ap.parse_args()
    rng = np.random.default_rng(args.seed)
    os.makedirs(args.output, exist_ok=True)

    roster, act, tasks, exams, ess = [], [], [], [], []
    for c in CLASSES:
        for i in range(args.per_class):
            pid = f"{c}-{i:03d}"
            roster.append({"cls": c, "pid": pid})
            intensity = rng.uniform(0.2, 2.0)
            for s in range(1, 13):
                for cat in CATEGORIES:
                    if rng.random() < 0.3 * intensity / 2:
                        for action in ("view", "download"):
                            act.append({"cls": c, "pid": pid, "session": s, "category": cat,
                                        "action": action, "count": int(rng.integers(1, 5))})
            for t in range(1, 4):
                tasks.append({"cls": c, "pid": pid, "task_id": f"T{t}",
                              "score": float(np.clip(rng.normal(75, 8), 0, 100)),
                              "valid": bool(rng.random() > 0.05), "weight": 1.0})
            for ex in ("UTS", "UAS"):
                exams.append({"cls": c, "pid": pid, "exam": ex,
                              "status": "scored" if rng.random() > 0.05 else "missing",
                              "score": float(np.clip(rng.normal(78, 7), 0, 100))})
            ess.append({"cls": c, "pid": pid,
                        "interaksi": float(np.clip(rng.normal(50, 20), 0, 100)),
                        "feedback": float(np.clip(rng.normal(50, 20), 0, 100)),
                        "presensi": float(np.clip(rng.normal(70, 15), 0, 100))})

    pd.DataFrame(roster).to_csv(os.path.join(args.output, "roster.csv"), index=False)
    pd.DataFrame(act).to_csv(os.path.join(args.output, "activity.csv"), index=False)
    pd.DataFrame(tasks).to_csv(os.path.join(args.output, "tasks.csv"), index=False)
    pd.DataFrame(exams).to_csv(os.path.join(args.output, "exams.csv"), index=False)
    pd.DataFrame(ess).to_csv(os.path.join(args.output, "ess.csv"), index=False)
    print("synthetic data written to", args.output)


if __name__ == "__main__":
    main()
