#!/usr/bin/env python3
"""Independent standalone verifier for regioncert certificate.

Reads fertility24.csv, locations24.csv, regioncert_leaves.csv, regioncert_witness_check.csv.
Verifies:
  1. Exact zero-gap tiling of [0, 1] by the leaf intervals using exact Fractions.
  2. Strict negativity (UB < 0) on EVERY leaf recomputed from scratch with Python big ints.
  3. Exact integer verification of the 14-region witness (step 13 > 0, step 14 <= 0, 156 kept).
Python 3 stdlib only.
"""
import csv
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

BASE = Path(__file__).resolve().parent
SCALE = 1000
K_FORBIDDEN = 13


def to_int(s):
    d = Decimal(s.strip()) * SCALE
    iv = int(d)
    assert d == iv, f"Scaling error: {s}"
    return iv


def main():
    locs = {}
    with (BASE / "locations24.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            locs[r["id"]] = r["location"]

    n18, t18, n23, t23 = defaultdict(int), defaultdict(int), defaultdict(int), defaultdict(int)
    seen = set()
    with (BASE / "fertility24.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            yr = int(r["year"])
            if yr not in (2018, 2023):
                continue
            key = (r["id"], yr, r["age"])
            assert key not in seen, f"Duplicate: {key}"
            seen.add(key)
            val = to_int(r["Births"])
            if yr == 2018:
                t18[r["id"]] += val
                if r["age"] == "15":
                    n18[r["id"]] += val
            else:
                t23[r["id"]] += val
                if r["age"] == "15":
                    n23[r["id"]] += val

    other_ids = sorted(i for i in locs if i != "900")
    removable = [i for i in other_ids if i != "156"]
    assert sum(n18[i] for i in other_ids) == n18["900"]
    assert sum(t18[i] for i in other_ids) == t18["900"]
    assert sum(n23[i] for i in other_ids) == n23["900"]
    assert sum(t23[i] for i in other_ids) == t23["900"]

    # 1) Verify tiling and every leaf UB < 0
    with (BASE / "regioncert_leaves.csv").open("r", encoding="utf-8", newline="") as f:
        leaves = list(csv.DictReader(f))
    intervals = []
    for idx, row in enumerate(leaves):
        l_num, h_num, den = int(row["l_num"]), int(row["h_num"]), int(row["den"])
        assert den > 0 and l_num < h_num, f"Bad leaf {idx}"
        intervals.append((Fraction(l_num, den), Fraction(h_num, den)))
        assert row["status"] == "PROVED_NEG", f"Unproved leaf {idx}: {row['status']}"
        ml = row["m_label"]
        if ml == "only_U":
            all_val = den * n18["900"] - l_num * t18["900"]
            gains = sorted(
                (-(den * n18[i] - l_num * t18[i]) for i in removable if -(den * n18[i] - l_num * t18[i]) > 0),
                reverse=True,
            )
            ub = all_val + sum(gains[:K_FORBIDDEN])
        else:
            m_num, m_den = int(row["m_num"]), int(row["m_den"])
            assert m_num >= 0 and m_den > 0
            u_all = den * n18["900"] - l_num * t18["900"]
            v_all = h_num * t23["900"] - den * n23["900"]
            all_val = m_num * u_all + m_den * v_all
            gains = []
            for i in removable:
                ui = den * n18[i] - l_num * t18[i]
                vi = h_num * t23[i] - den * n23[i]
                g = -(m_num * ui + m_den * vi)
                if g > 0:
                    gains.append(g)
            gains.sort(reverse=True)
            ub = all_val + sum(gains[:K_FORBIDDEN])
        assert ub == int(row["ub_exact_num"]), f"UB mismatch at leaf {idx}"
        assert ub < 0, f"Non-negative UB at leaf {idx}: {ub}"

    intervals.sort(key=lambda x: x[0])
    assert intervals[0][0] == Fraction(0, 1), f"Left gap: {intervals[0][0]}"
    assert intervals[-1][1] == Fraction(1, 1), f"Right gap: {intervals[-1][1]}"
    for i in range(len(intervals) - 1):
        assert intervals[i][1] == intervals[i + 1][0], f"Gap between {intervals[i]} and {intervals[i+1]}"

    # 2) Verify 14-region witness from scratch
    with (BASE / "regioncert_witness_check.csv").open("r", encoding="utf-8", newline="") as f:
        wrows = list(csv.DictReader(f))
    assert len(wrows) == 14
    cn18, ct18, cn23, ct23 = n18["900"], t18["900"], n23["900"], t23["900"]
    seen_w = set()
    for idx, r in enumerate(wrows):
        rid = r["removed_id"]
        assert rid != "156" and rid not in seen_w and rid in locs
        seen_w.add(rid)
        cn18 -= n18[rid]; ct18 -= t18[rid]
        cn23 -= n23[rid]; ct23 -= t23[rid]
        cp = cn23 * ct18 - cn18 * ct23
        assert cp == int(r["exact_cross_prod"])
        if idx < 13:
            assert cp > 0, f"Premature flip at step {idx+1}"
        else:
            assert cp <= 0, "Witness did not flip at step 14"

    print(f"INDEPENDENT_VERIFY=PASS | leaves={len(leaves)} | tiling=[0,1]_EXACT_ZERO_GAPS | all_UB_strictly_neg=True | witness_14=PASS")


if __name__ == "__main__":
    main()
