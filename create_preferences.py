"""
Steps 4-7: Simulate students and both sides' rankings, then save to JSON.

Students:
    quality[s] ~ Normal(0, 1)
    utility[s][c] = z(prestige[c])
                    - fit * (z(prestige[c]) - quality[s])**2    # prefer schools near your level
                    + student_noise * Normal(0, 1)
    each student ranks their top k colleges by utility (the rest are unacceptable)

Colleges:
    each college ranks ONLY the students who applied to it, by
    score[c][s] = quality[s] + college_noise * Normal(0, 1)

fit = 0 means every student chases the most selective schools; fit > 0 spreads
applications out like real reach / match / safety lists.

Noise = 0 means everyone agrees (maximum congestion); large noise means
rankings are close to random.

Example:
    python generate_prefs.py --colleges data/clean/colleges.csv \
        --k 7 --ratio 1.1 --fit 0.5 --student_noise 0.5 --college_noise 0.5 --seed 1
"""
import argparse
import json

import numpy as np
import pandas as pd


def generate(colleges, k=7, ratio=1.1, fit=0.5, student_noise=0.5, college_noise=0.5, seed=0):
    rng = np.random.default_rng(seed)  # fixed seed -> same data every run

    m = len(colleges)
    capacity = colleges["capacity"].to_numpy()
    n = int(round(ratio * capacity.sum()))  # a bit more students than seats
    k = min(k, m)

    # --- Step 4: students ---
    quality = rng.normal(0, 1, size=n)

    # --- Step 5: student preferences ---
    prestige = colleges["prestige"].to_numpy()
    z_prestige = (prestige - prestige.mean()) / (prestige.std() or 1)
    utility = (z_prestige[None, :]
               - fit * (z_prestige[None, :] - quality[:, None]) ** 2
               + student_noise * rng.normal(0, 1, size=(n, m)))
    # argsort descending, keep the top k column indices = ranked college list
    student_prefs = np.argsort(-utility, axis=1)[:, :k].tolist()

    # --- Step 6: college preferences (only over their applicants) ---
    applicants = [[] for _ in range(m)]
    for s, prefs in enumerate(student_prefs):
        for c in prefs:
            applicants[c].append(s)

    college_prefs = []
    for c in range(m):
        apps = np.array(applicants[c], dtype=int)
        score = quality[apps] + college_noise * rng.normal(0, 1, size=len(apps))
        college_prefs.append(apps[np.argsort(-score)].tolist())

    return {
        "params": {"k": k, "ratio": ratio, "fit": fit, "student_noise": student_noise,
                   "college_noise": college_noise, "seed": seed, "n": n, "m": m},
        "college_names": colleges["name"].tolist(),
        "capacity": capacity.tolist(),
        "admit_rate": colleges["admit_rate"].round(4).tolist(),
        "student_quality": quality.round(4).tolist(),
        "student_prefs": student_prefs,   # n lists of college indices, best first
        "college_prefs": college_prefs,   # m lists of student indices, best first
    }


def pad(prefs, width):
    """Turn ragged lists into the null-padded matrix Algorithm 2 expects."""
    return [row + [None] * (width - len(row)) for row in prefs]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--colleges", default="data/clean/colleges.csv")
    p.add_argument("--k", type=int, default=7)
    p.add_argument("--ratio", type=float, default=1.1)
    p.add_argument("--fit", type=float, default=0.5)
    p.add_argument("--student_noise", type=float, default=0.5)
    p.add_argument("--college_noise", type=float, default=0.5)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", default=None)
    a = p.parse_args()

    colleges = pd.read_csv(a.colleges)
    data = generate(colleges, a.k, a.ratio, a.fit, a.student_noise, a.college_noise, a.seed)

    out = a.out or (f"data/generated/k{a.k}_fit{a.fit}_sn{a.student_noise}_cn{a.college_noise}"
                    f"_seed{a.seed}.json")
    with open(out, "w") as f:
        json.dump(data, f)
    print(f"n={data['params']['n']} students, m={data['params']['m']} colleges -> {out}")