"""Unit tests for the core functions. Run with: pytest -q"""
import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from la_analysis.pseudonym import pseudonym  # noqa: E402
from la_analysis.grades import ess, task_mean  # noqa: E402
from la_analysis.stats import bh_qvalues, partial_spearman, spearman_ci  # noqa: E402


def test_pseudonym_is_deterministic_and_keyed():
    a = pseudonym("24D", "123", b"k1")
    assert a == pseudonym("24D", "123", b"k1")
    assert a != pseudonym("24D", "123", b"k2")
    assert len(a) == 16


def test_ess_weights():
    df = pd.DataFrame({"interaksi": [100.0], "feedback": [0.0], "presensi": [0.0]})
    assert ess(df).iloc[0] == pytest.approx(30.0)


def test_task_mean_uses_only_valid_tasks():
    t = pd.DataFrame({"cls": ["A"] * 3, "pid": ["p"] * 3, "score": [80, 60, 100],
                      "valid": [True, True, False], "weight": [1, 1, 1]})
    assert task_mean(t).loc[0, "B"] == pytest.approx(70.0)


def test_bh_monotone_and_bounded():
    q = bh_qvalues([0.01, 0.04, 0.03, 0.5])
    assert np.all((q >= 0) & (q <= 1))
    assert q[0] == pytest.approx(0.04)


def test_spearman_ci_contains_rho():
    rng = np.random.default_rng(0)
    x = rng.normal(size=100)
    y = x + rng.normal(size=100)
    r = spearman_ci(x, y)
    assert r["ci_low"] < r["rho"] < r["ci_high"]


def test_partial_spearman_runs():
    rng = np.random.default_rng(0)
    g = np.repeat(["A", "B", "C"], 30)
    x = rng.normal(size=90)
    y = x + rng.normal(size=90)
    r = partial_spearman(x, y, g)
    assert r["df"] == 90 - 2 - 2 and -1 <= r["r"] <= 1
