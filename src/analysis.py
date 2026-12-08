"""Paired analysis for the sealed GRN ablation."""
import math

import numpy as np
from scipy import stats


def paired_summary(diff):
    d = np.asarray(diff, dtype=float)
    n = len(d)
    mean, sd = float(d.mean()), float(d.std(ddof=1))
    half = float(stats.t.ppf(0.975, n - 1)) * sd / math.sqrt(n)
    return {"n": n, "mean": mean, "sd": sd, "ci95": [mean - half, mean + half]}


def mcnemar_exact(on_correct, off_correct):
    on_correct, off_correct = np.asarray(on_correct, bool), np.asarray(off_correct, bool)
    b = int((on_correct & ~off_correct).sum())
    c = int((~on_correct & off_correct).sum())
    p = float(stats.binomtest(b, b + c, 0.5).pvalue) if b + c else 1.0
    return {"on_only": b, "off_only": c, "discordant": b + c, "p_two_sided": p,
            "acc_on": float(on_correct.mean()), "acc_off": float(off_correct.mean())}


def classify(cos_ci, acc_drop_points):
    """Outcome labels fixed in PROTOCOL.md."""
    lo, hi = cos_ci
    if lo >= 0.02 and acc_drop_points >= 2:
        return "H1 diversity"
    if -0.01 <= lo and hi <= 0.01 and acc_drop_points >= 2:
        return "H0 scale only"
    if -0.01 <= lo and hi <= 0.01 and abs(acc_drop_points) < 2:
        return "H2 redundant"
    return "inconclusive"
