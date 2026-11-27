"""
Step 3: Turn the raw IPEDS files into a clean table of colleges.

Input:  data/raw/adm20XX.csv  (IPEDS Admissions file)
        data/raw/hd20XX.csv   (IPEDS Directory file: names, states)
Output: data/clean/colleges.csv with columns
        UNITID, name, state, applicants, admits, enrolled,
        admit_rate, prestige, capacity

Examples:
    # 100 most selective 4-year schools with at least 1,000 applicants
    python load_colleges.py --adm data/raw/adm2024.csv --hd data/raw/hd2024.csv --top 100

    # or a regional set instead
    python load_colleges.py --adm data/raw/adm2024.csv --hd data/raw/hd2024.csv \
        --states NE,IA,KS,MO,SD,CO,WY --top 0
"""
import argparse

import pandas as pd


def load_colleges(adm_path, hd_path, states=None, scale=100, top=100, min_applicants=1000,
                  exclude_path=None):
    # IPEDS files are often saved in latin-1 encoding, not utf-8
    adm = pd.read_csv(adm_path, encoding="latin-1")
    hd = pd.read_csv(hd_path, encoding="latin-1")

    # IPEDS column names are upper case; make sure they are, just in case
    # and strip the invisible "byte order mark" some files start with,
    # which otherwise turns UNITID into "ï»¿UNITID"
    for df_ in (adm, hd):
        df_.columns = (df_.columns.str.replace("ï»¿", "", regex=False)
                       .str.replace("\ufeff", "", regex=False)
                       .str.strip().str.upper())

    # Keep only the columns we need
    adm = adm[["UNITID", "APPLCN", "ADMSSN", "ENRLT"]]
    hd = hd[["UNITID", "INSTNM", "STABBR", "ICLEVEL"]]

    # Join on the college ID so each row has a name and state
    df = adm.merge(hd, on="UNITID", how="inner")
    df = df.rename(columns={
        "INSTNM": "name", "STABBR": "state",
        "APPLCN": "applicants", "ADMSSN": "admits", "ENRLT": "enrolled",
    })

    # Some cells are blank or contain codes like "." -> make them NaN, then drop
    for col in ["applicants", "admits", "enrolled"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["applicants", "admits", "enrolled"])
    df = df[(df["applicants"] > 0) & (df["enrolled"] > 0)]

    # Keep only 4-year institutions (IPEDS ICLEVEL 1 = four or more years)
    df = df[pd.to_numeric(df["ICLEVEL"], errors="coerce") == 1]

    # Drop very small applicant pools (specialty schools distort selectivity)
    df = df[df["applicants"] >= min_applicants]

    # Remove hand-picked schools that don't fit the model (see data/exclude.csv)
    if exclude_path:
        excluded = pd.read_csv(exclude_path)["UNITID"]
        df = df[~df["UNITID"].isin(excluded)]

    # Optional: keep only some states
    if states:
        df = df[df["state"].isin(states)]

    # Selectivity: lower admit rate = more prestigious
    df["admit_rate"] = (df["admits"] / df["applicants"]).clip(upper=1.0)
    df["prestige"] = 1 - df["admit_rate"]

    # Capacity = enrolled first-years, scaled down so the algorithm runs fast.
    # Every college keeps at least 1 seat.
    df["capacity"] = (df["enrolled"] / scale).round().clip(lower=1).astype(int)

    df = df.sort_values("prestige", ascending=False).reset_index(drop=True)

    # Optional: keep only the N most selective schools (0 = keep all)
    if top:
        df = df.head(top).reset_index(drop=True)
    return df[["UNITID", "name", "state", "applicants", "admits", "enrolled",
               "admit_rate", "prestige", "capacity"]]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--adm", required=True, help="path to IPEDS ADM csv")
    p.add_argument("--hd", required=True, help="path to IPEDS HD csv")
    p.add_argument("--states", default="", help="comma list, e.g. NE,IA,KS")
    p.add_argument("--scale", type=float, default=100, help="divide enrollment by this")
    p.add_argument("--top", type=int, default=100, help="keep N most selective (0 = all)")
    p.add_argument("--min_applicants", type=int, default=1000)
    p.add_argument("--exclude", default="data/exclude.csv",
                   help="CSV of UNITIDs to drop ('' to skip)")
    p.add_argument("--out", default="data/clean/colleges.csv")
    a = p.parse_args()

    states = [s.strip() for s in a.states.split(",") if s.strip()] or None
    colleges = load_colleges(a.adm, a.hd, states, a.scale, a.top, a.min_applicants,
                             a.exclude or None)
    colleges.to_csv(a.out, index=False)
    print(f"Saved {len(colleges)} colleges, {colleges['capacity'].sum()} total seats -> {a.out}")