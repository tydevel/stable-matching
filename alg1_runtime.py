"""
Algorithm 1 runtime experiment: does Stable Marriage grow like O(n^2)?

Runs Cody's stableMarriage() on every uniform_n*_seed*.json file in data/generated/,
times it (best of 3 runs), counts proposals, checks stability, and saves:
    results/alg1_runtime.csv
    results/alg1_runtime.png   (if matplotlib is installed)

Usage:
    python alg1_runtime.py
"""
import glob
import json
import os
import time

import pandas as pd

from stable_marriage import stableMarriage   # Cody's code, unchanged


def count_proposals(men_prefs, women_prefs):
    """Replays the same algorithm (same order as stableMarriage) and counts proposals.
    Kept separate so Cody's function stays exactly as written and timing isn't affected."""
    w_rank = {w: {m: i for i, m in enumerate(p)} for w, p in women_prefs.items()}
    free_men = list(men_prefs)
    current = {}
    nxt = {m: 0 for m in men_prefs}
    while free_men:
        man = free_men.pop()
        woman = men_prefs[man][nxt[man]]
        nxt[man] += 1
        if woman not in current:
            current[woman] = man
        elif w_rank[woman][man] < w_rank[woman][current[woman]]:
            free_men.append(current[woman])
            current[woman] = man
        else:
            free_men.append(man)
    return sum(nxt.values())


def count_blocking_pairs(men_prefs, women_prefs, matching):
    """A pair (m, w) blocks if m prefers w to his wife AND w prefers m to her husband."""
    wife = matching
    husband = {w: m for m, w in matching.items()}
    w_rank = {w: {m: i for i, m in enumerate(p)} for w, p in women_prefs.items()}
    blocking = 0
    for m, prefs in men_prefs.items():
        for w in prefs:
            if w == wife[m]:
                break                       # every woman after his wife is worse for him
            if w_rank[w][m] < w_rank[w][husband[w]]:
                blocking += 1
    return blocking


rows = []
for path in sorted(glob.glob("data/generated/uniform_n*_seed*.json")):
    with open(path) as f:
        d = json.load(f)
    men_prefs = dict(enumerate(d["M"]))
    women_prefs = dict(enumerate(d["W"]))
    n = d["params"]["n"]

    times = []
    for _ in range(3):                      # best of 3 removes random slowdowns
        start = time.perf_counter()
        matching = stableMarriage(men_prefs, women_prefs)
        times.append(time.perf_counter() - start)

    assert len(matching) == n, "not everyone was matched"
    blocking = count_blocking_pairs(men_prefs, women_prefs, matching)
    proposals = count_proposals(men_prefs, women_prefs)

    rows.append({
        "n": n,
        "seed": d["params"]["seed"],
        "runtime_ms": min(times) * 1000,
        "proposals": proposals,
        "n_squared": n * n,
        "proposals_per_n_squared": proposals / (n * n),
        "pairs": len(matching),
        "blocking_pairs": blocking,
    })

os.makedirs("results", exist_ok=True)
df = pd.DataFrame(rows).sort_values("n")
df.to_csv("results/alg1_runtime.csv", index=False)
print(df.round(4).to_string(index=False))
print("\nSaved results/alg1_runtime.csv")

# Optional chart: runtime and proposals vs n
try:
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    axes[0].plot(df["n"], df["runtime_ms"], marker="o")
    axes[0].set_xlabel("n (men = women)")
    axes[0].set_ylabel("Runtime (ms)")
    axes[0].set_title("Runtime vs n")
    axes[1].plot(df["n"], df["proposals"], marker="o", label="Proposals")
    axes[1].plot(df["n"], df["n_squared"], linestyle="--", label="n² (worst case)")
    axes[1].set_xlabel("n (men = women)")
    axes[1].set_ylabel("Count")
    axes[1].set_title("Proposals vs n² bound")
    axes[1].legend()
    fig.tight_layout()
    fig.savefig("results/alg1_runtime.png", dpi=150)
    print("Saved results/alg1_runtime.png")
except ImportError:
    print("matplotlib not installed; skipped the chart (pip install matplotlib)")