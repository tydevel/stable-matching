"""
Step 8: Print the summary-statistics table for the Datasets section,
plus sanity checks.

Example:
    python summary.py data/generated/k7_sn0.5_cn0.5_seed0.json
"""
import json
import sys

import numpy as np


def summarize(path):
    with open(path) as f:
        d = json.load(f)

    cap = np.array(d["capacity"])
    rate = np.array(d["admit_rate"])
    s_len = np.array([len(r) for r in d["student_prefs"]])
    apps = np.array([len(r) for r in d["college_prefs"]])

    rows = [
        ("Colleges (m)", d["params"]["m"]),
        ("Students (n)", d["params"]["n"]),
        ("Total seats", int(cap.sum())),
        ("Students per seat", round(d["params"]["n"] / cap.sum(), 2)),
        ("Capacity: mean / min / max", f"{cap.mean():.1f} / {cap.min()} / {cap.max()}"),
        ("Admit rate: min / median / max",
         f"{rate.min():.2f} / {np.median(rate):.2f} / {rate.max():.2f}"),
        ("Colleges ranked per student", f"{s_len.mean():.1f}"),
        ("Applications per college: mean / max", f"{apps.mean():.1f} / {apps.max()}"),
        ("Applications per seat: max", f"{(apps / cap).max():.1f}"),
        ("Colleges with zero applicants", int((apps == 0).sum())),
    ]
    print(f"| Statistic | Value |\n| --- | --- |")
    for name, val in rows:
        print(f"| {name} | {val} |")

    # Sanity checks: every list must point to valid indices with no repeats
    n, m = d["params"]["n"], d["params"]["m"]
    for r in d["student_prefs"]:
        assert len(set(r)) == len(r) and all(0 <= c < m for c in r)
    for c, r in enumerate(d["college_prefs"]):
        assert len(set(r)) == len(r) and all(0 <= s < n for s in r)
        assert all(c in d["student_prefs"][s] for s in r), "college ranked a non-applicant"
    print("\nSanity checks passed.")


if __name__ == "__main__":
    summarize(sys.argv[1])