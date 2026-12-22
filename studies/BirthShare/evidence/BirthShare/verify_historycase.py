#!/usr/bin/env python3
"""Independent standalone verifier for historycase certificates & witnesses.

Pure Python 3 standard library only.
Reads raw fertility24.csv, locations24.csv, historycase_leaves_2016.csv,
historycase_leaves_2017.csv, and historycase_witness_check.csv.
Verifies exact zero-gap Fraction tiling of [0, 1], UB < 0 on every leaf,
and exact step-by-step witness flips for both 2016->2023 and 2017->2023.
"""
import csv
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

BASE = Path(__file__).resolve().parent
SCALE = 1000


def to_int(s):
    d = Decimal(s.strip()) * SCALE
    iv = int(d)
    assert d == iv
    return iv


def main():
    locs = {}
    with (BASE / "locations24.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            locs[r["id"]] = r["location"]

    n = {y: defaultdict(int) for y in (2016, 2017, 2023)}
    t = {y: defaultdict(int) for y in (2016, 2017, 2023)}
    seen = set()
    with (BASE / "fertility24.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            yr = int(r["year"])
            if yr not in n:
                continue
            key = (r["id"], yr, r["age"])
            assert key not in seen
            seen.add(key)
            val = to_int(r["Births"])
            t[yr][r["id"]] += val
            if r["age"] == "15":
                n[yr][r["id"]] += val

    other_ids = sorted(i for i in locs if i != "900")
    removable = [i for i in other_ids if i != "156"]

    with (BASE / "historycase_witness_check.csv").open("r", encoding="utf-8", newline="") as f:
        wit_rows = list(csv.DictReader(f))

    for y0, k_forb, leaf_name in [(2016, 7, "historycase_leaves_2016.csv"), (2017, 13, "historycase_leaves_2017.csv")]:
        wkey = f"{y0}-2023"
        # Verify leaves
        with (BASE / leaf_name).open("r", encoding="utf-8", newline="") as f:
            leaves = list(csv.DictReader(f))
        intervals = []
        for idx, row in enumerate(leaves):
            l_num, h_num, den = int(row["l_num"]), int(row["h_num"]), int(row["den"])
            assert den > 0 and l_num < h_num
            intervals.append((Fraction(l_num, den), Fraction(h_num, den)))
            assert row["status"] == "PROVED_NEG"
            if row["m_label"] == "only_U":
                all_val = den * n[y0]["900"] - l_num * t[y0]["900"]
                gains = sorted(
                    (-(den * n[y0][i] - l_num * t[y0][i]) for i in removable if -(den * n[y0][i] - l_num * t[y0][i]) > 0),
                    reverse=True,
                )
            else:
                m_num, m_den = int(row["m_num"]), int(row["m_den"])
                assert m_num >= 0 and m_den > 0
                u_all = den * n[y0]["900"] - l_num * t[y0]["900"]
                v_all = h_num * t[2023]["900"] - den * n[2023]["900"]
                all_val = m_num * u_all + m_den * v_all
                gains = []
                for i in removable:
                    ui = den * n[y0][i] - l_num * t[y0][i]
                    vi = h_num * t[2023][i] - den * n[2023][i]
                    g = -(m_num * ui + m_den * vi)
                    if g > 0:
                        gains.append(g)
                gains.sort(reverse=True)
            ub = all_val + sum(gains[:k_forb])
            assert ub == int(row["ub_exact_num"]), f"{wkey} UB mismatch leaf {idx}"
            assert ub < 0, f"{wkey} non-neg UB leaf {idx}: {ub}"

        intervals.sort(key=lambda x: x[0])
        assert intervals[0][0] == Fraction(0, 1)
        assert intervals[-1][1] == Fraction(1, 1)
        for i in range(len(intervals) - 1):
            assert intervals[i][1] == intervals[i + 1][0], f"{wkey} gap at {i}"

        # Verify witness
        wsub = sorted([r for r in wit_rows if r["window"] == wkey], key=lambda x: int(x["step"]))
        assert len(wsub) == k_forb + 1
        cn0, ct0, cn1, ct1 = n[y0]["900"], t[y0]["900"], n[2023]["900"], t[2023]["900"]
        used = set()
        for idx, r in enumerate(wsub):
            rid = r["removed_id"]
            assert rid != "156" and rid not in used and rid in locs
            used.add(rid)
            cn0 -= n[y0][rid]; ct0 -= t[y0][rid]
            cn1 -= n[2023][rid]; ct1 -= t[2023][rid]
            cp = cn1 * ct0 - cn0 * ct1
            assert cp == int(r["exact_cross_prod"])
            if idx < k_forb:
                assert cp > 0
            else:
                assert cp <= 0

        print(f"INDEPENDENT_VERIFY[{wkey}]=PASS | leaves={len(leaves)} | tiling=[0,1]_ZERO_GAPS | k*={k_forb+1}_CLOSED")


if __name__ == "__main__":
    main()
