"""
Generate every dataset used in the report with one command.

  * 110 college-admissions datasets for Algorithm 2:
      11 settings (the default + 10 one-at-a-time changes) x 10 seeds (0-9)
  * 5 uniform random Stable Marriage instances for Algorithm 1:
      n = 100, 250, 500, 1000, 2000 (seed 0)

Run from the project folder:
    python generate_all.py
"""
import json
import os

import pandas as pd

from create_preferences import generate
from generate_uniform import generate_uniform

OUT = "data/generated"
DEFAULT = {"k": 7, "ratio": 1.1, "fit": 0.5, "noise": 0.5}
VARIATIONS = {
    "noise": [0, 0.25, 1, 2],
    "fit": [0, 1],
    "k": [3, 12],
    "ratio": [0.9, 1.5],
}
SEEDS = range(10)
UNIFORM_N = [100, 250, 500, 1000, 2000]


def settings():
    yield dict(DEFAULT)
    for name, values in VARIATIONS.items():
        for v in values:
            s = dict(DEFAULT)
            s[name] = v
            yield s


def file_name(s, seed):
    name = f"k{s['k']}_fit{s['fit']}_sn{s['noise']}_cn{s['noise']}"
    if s["ratio"] != DEFAULT["ratio"]:
        name += f"_ratio{s['ratio']}"
    return f"{name}_seed{seed}.json"


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    colleges = pd.read_csv("data/clean/colleges.csv")

    count = 0
    for s in settings():
        for seed in SEEDS:
            data = generate(colleges, k=s["k"], ratio=s["ratio"], fit=s["fit"],
                            student_noise=s["noise"], college_noise=s["noise"], seed=seed)
            with open(os.path.join(OUT, file_name(s, seed)), "w") as f:
                json.dump(data, f)
            count += 1
    print(f"Saved {count} college-admissions datasets to {OUT}/")

    for n in UNIFORM_N:
        with open(os.path.join(OUT, f"uniform_n{n}_seed0.json"), "w") as f:
            json.dump(generate_uniform(n, 0), f)
    print(f"Saved {len(UNIFORM_N)} uniform Stable Marriage instances to {OUT}/")