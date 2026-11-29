"""
Data for Algorithm 1 (Stable Marriage): n men and n women,
every person ranks everyone on the other side uniformly at random.

Example:
    python generate_uniform.py --n 1000 --seed 0
"""
import argparse
import json

import numpy as np


def generate_uniform(n, seed=0):
    rng = np.random.default_rng(seed)
    M = [rng.permutation(n).tolist() for _ in range(n)]  # men's rankings of women
    W = [rng.permutation(n).tolist() for _ in range(n)]  # women's rankings of men
    return {"params": {"n": n, "seed": seed}, "M": M, "W": W}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=100)
    p.add_argument("--seed", type=int, default=0)
    a = p.parse_args()
    out = f"data/generated/uniform_n{a.n}_seed{a.seed}.json"
    with open(out, "w") as f:
        json.dump(generate_uniform(a.n, a.seed), f)
    print(f"Saved {out}")