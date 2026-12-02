"""
Parameter sweep for Algorithm 2.

Runs collegeAdmissions() on every Algorithm 2 dataset in data/generated/,
checks each result, and saves:
    results/sweep_all_runs.csv   one row per dataset file
    results/sweep_summary.csv    averages over seeds, per experiment and value

Usage:
    python run_sweep.py
"""
import glob
import json
import os
import time

import pandas as pd

from college_admissions import collegeAdmissions, count_blocking_pairs, check_valid

DEFAULTS = {"k": 7, "ratio": 1.1, "fit": 0.5, "noise": 0.5}


def which_experiments(p):
    """Return the experiment(s) a dataset belongs to.
    A default dataset belongs to every experiment (it is the middle point of each)."""
    values = {"k": p["k"], "ratio": p["ratio"], "fit": p["fit"], "noise": p["student_noise"]}
    changed = [name for name, v in values.items() if v != DEFAULTS[name]]
    if not changed:
        return [(name, values[name]) for name in DEFAULTS]   # default point
    return [(changed[0], values[changed[0]])]


rows = []
files = sorted(glob.glob("data/generated/*.json"))
for path in files:
    with open(path) as f:
        d = json.load(f)
    if "student_prefs" not in d:
        continue                               # skip Algorithm 1 (uniform) files

    student_prefs = dict(enumerate(d["student_prefs"]))
    college_prefs = dict(enumerate(d["college_prefs"]))
    capacity = d["capacity"]
    p = d["params"]

    start = time.perf_counter()
    matching, proposals = collegeAdmissions(student_prefs, college_prefs, capacity)
    seconds = time.perf_counter() - start

    check_valid(student_prefs, college_prefs, capacity, matching)
    blocking = count_blocking_pairs(student_prefs, college_prefs, capacity, matching)

    n, seats = p["n"], sum(capacity)
    choice_ranks = [student_prefs[s].index(c) + 1 for s, c in matching.items()]

    for experiment, value in which_experiments(p):
        rows.append({
            "file": os.path.basename(path),
            "experiment": experiment,
            "value": value,
            "seed": p["seed"],
            "students": n,
            "seats": seats,
            "matched": len(matching),
            "unmatched": n - len(matching),
            "empty_seats": seats - len(matching),
            "pct_matched": 100 * len(matching) / n,
            "avg_choice_rank": sum(choice_ranks) / max(len(choice_ranks), 1),
            "pct_first_choice": 100 * sum(r == 1 for r in choice_ranks) / n,
            "proposals": proposals,
            "runtime_ms": seconds * 1000,
            "blocking_pairs": blocking,
        })

os.makedirs("results", exist_ok=True)
runs = pd.DataFrame(rows)
runs.to_csv("results/sweep_all_runs.csv", index=False)

summary = (runs.groupby(["experiment", "value"])
               .agg(seeds=("seed", "nunique"),
                    students=("students", "mean"),
                    pct_matched=("pct_matched", "mean"),
                    empty_seats=("empty_seats", "mean"),
                    avg_choice_rank=("avg_choice_rank", "mean"),
                    pct_first_choice=("pct_first_choice", "mean"),
                    proposals=("proposals", "mean"),
                    runtime_ms=("runtime_ms", "mean"),
                    max_blocking_pairs=("blocking_pairs", "max"))
               .round(2)
               .reset_index())
summary.to_csv("results/sweep_summary.csv", index=False)

print(f"Ran {runs['file'].nunique()} datasets.")
print(f"Blocking pairs in ANY run: {runs['blocking_pairs'].max()}  "
      f"({'all stable' if runs['blocking_pairs'].max() == 0 else 'CHECK THE CODE'})\n")
print(summary.to_string(index=False))
print("\nSaved results/sweep_all_runs.csv and results/sweep_summary.csv")