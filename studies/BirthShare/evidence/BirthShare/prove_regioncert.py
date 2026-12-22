#!/usr/bin/env python3
"""Exact adaptive integer certificate proving |S| <= 13 cannot reverse 2018->2023 15-19 share
when keeping region 156 (China) in WPP2024.

Pure Python stdlib. Zero floating-point arithmetic in the proof!
Births scaled by 1000 via Decimal -> exact big int.
For any interval [l, h] = [l_num/DEN, h_num/DEN] covering p in [0, 1]:
  U(S) = N18_rem - l * T18_rem >= 0
  V(S) = h * T23_rem - N23_rem >= 0
  For multiplier m = m_num/m_den (or m='INF' for pure U):
    max_{|S|<=13} (m*U(S) + V(S))
      = (m*U_all + V_all) + sum of top-13 positive values of -(m*u_i + v_i).
  If strictly < 0, NO subset S (|S|<=13, 156 not in S) can satisfy p in [l, h].
"""
import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

BASE = Path(__file__).resolve().parent
FERT_PATH = BASE / "fertility24.csv"
LOC_PATH = BASE / "locations24.csv"
WIT_PATH = BASE / "weightbounds_witness.csv"
SCALE = 1000
K_TARGET = 13
MAX_DEPTH = 28

# Candidate multipliers: (label, m_num, m_den); None means pure U (m = +infinity)
M_CANDIDATES = [
    ("m=1", 1, 1),
    ("only_U", None, None),
    ("only_V", 0, 1),
    ("m=0.7", 7, 10),
    ("m=0.8", 8, 10),
    ("m=0.9", 9, 10),
    ("m=1.1", 11, 10),
    ("m=1.2", 12, 10),
    ("m=1.3", 13, 10),
    ("m=2", 2, 1),
    ("m=10", 10, 1),
]


def to_int_exact(s):
    d = Decimal(s.strip()) * SCALE
    iv = int(d)
    if d != iv:
        raise ValueError(f"Non-integer after x{SCALE}: {s}")
    return iv


def load_data():
    locs = {}
    with LOC_PATH.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            locs[row["id"]] = row["location"]

    n = {2018: defaultdict(int), 2023: defaultdict(int)}
    t = {2018: defaultdict(int), 2023: defaultdict(int)}
    dups = 0
    seen = set()
    with FERT_PATH.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            yr = int(row["year"])
            if yr not in (2018, 2023):
                continue
            lid = row["id"]
            age = row["age"]
            key = (lid, yr, age)
            if key in seen:
                dups += 1
                continue
            seen.add(key)
            val = to_int_exact(row["Births"])
            t[yr][lid] += val
            if age == "15":
                n[yr][lid] += val
    return locs, n, t, dups


def compute_ub_exact(l_num, h_num, den, m_label, m_num, m_den, n18_all, t18_all, n23_all, t23_all, items):
    """Return exact (ub_num, ub_den) for max_{|S|<=K_TARGET} (m*U(S) + V(S)).

    U_i = den * n18_i - l_num * t18_i   (denominator = den)
    V_i = h_num * t23_i - den * n23_i   (denominator = den)
    If only_U: score_i = U_i (denominator = den)
    Else:      score_i = m_num * U_i + m_den * V_i (denominator = m_den * den)
    Removal gain = -score_i.
    """
    if m_label == "only_U":
        ub_den = den
        all_val = den * n18_all - l_num * t18_all
        gains = []
        for n18i, t18i, n23i, t23i in items:
            g = -(den * n18i - l_num * t18i)
            if g > 0:
                gains.append(g)
    else:
        ub_den = m_den * den
        u_all = den * n18_all - l_num * t18_all
        v_all = h_num * t23_all - den * n23_all
        all_val = m_num * u_all + m_den * v_all
        gains = []
        for n18i, t18i, n23i, t23i in items:
            ui = den * n18i - l_num * t18i
            vi = h_num * t23i - den * n23i
            g = -(m_num * ui + m_den * vi)
            if g > 0:
                gains.append(g)

    if len(gains) > K_TARGET:
        gains.sort(reverse=True)
        top_sum = sum(gains[:K_TARGET])
    else:
        top_sum = sum(gains)
    return all_val + top_sum, ub_den


def main():
    locs, n, t, dups = load_data()
    all_nw = sorted(i for i in locs.keys() if i != "900")
    removable = [i for i in all_nw if i != "156"]

    n18_all, t18_all = n[2018]["900"], t[2018]["900"]
    n23_all, t23_all = n[2023]["900"], t[2023]["900"]
    assert sum(n[2018][i] for i in all_nw) == n18_all
    assert sum(t[2018][i] for i in all_nw) == t18_all
    assert sum(n[2023][i] for i in all_nw) == n23_all
    assert sum(t[2023][i] for i in all_nw) == t23_all
    print(f"EXACT_SUM_CHECK=PASS dups={dups} removable={len(removable)}")

    # 1) Verify original 14-region witness row by row
    wit_rows = []
    cur_n18, cur_t18, cur_n23, cur_t23 = n18_all, t18_all, n23_all, t23_all
    with WIT_PATH.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            rid = row["removed_id"].strip()
            assert rid != "156", "Witness illegally removes 156!"
            cur_n18 -= n[2018][rid]
            cur_t18 -= t[2018][rid]
            cur_n23 -= n[2023][rid]
            cur_t23 -= t[2023][rid]
            cp = cur_n23 * cur_t18 - cur_n18 * cur_t23
            flipped = cp <= 0
            wit_rows.append({
                "step": row["step"],
                "removed_id": rid,
                "location": locs[rid],
                "rem_n18_x1000": str(cur_n18),
                "rem_t18_x1000": str(cur_t18),
                "rem_n23_x1000": str(cur_n23),
                "rem_t23_x1000": str(cur_t23),
                "exact_cross_prod": str(cp),
                "delta_pp": f"{100*(cur_n23/cur_t23 - cur_n18/cur_t18):+.6f}",
                "flipped": "YES" if flipped else "NO",
            })
    assert len(wit_rows) == 14
    assert wit_rows[12]["flipped"] == "NO" and wit_rows[13]["flipped"] == "YES"
    print(f"WITNESS_14_CHECK=PASS (step13 cp={wit_rows[12]['exact_cross_prod']}, step14 cp={wit_rows[13]['exact_cross_prod']})")

    # 2) Build exact adaptive certificate covering [0, 1]
    items = [(n[2018][i], t[2018][i], n[2023][i], t[2023][i]) for i in removable]

    # Stack of (l_num, h_num, depth) where denominator = 2**depth
    stack = [(0, 1, 0)]
    leaves = []
    gaps = 0
    max_depth_seen = 0
    m_usage = defaultdict(int)

    while stack:
        l_num, h_num, depth = stack.pop()
        if depth > max_depth_seen:
            max_depth_seen = depth
        den = 1 << depth

        proved = False
        best_ub_num = None
        best_ub_den = None
        best_m = None
        for m_label, m_num, m_den in M_CANDIDATES:
            ub_num, ub_den = compute_ub_exact(
                l_num, h_num, den, m_label, m_num, m_den,
                n18_all, t18_all, n23_all, t23_all, items
            )
            if ub_num < 0:
                proved = True
                m_usage[m_label] += 1
                leaves.append({
                    "l_num": str(l_num),
                    "h_num": str(h_num),
                    "den": str(den),
                    "depth": depth,
                    "l_float": f"{l_num/den:.8f}",
                    "h_float": f"{h_num/den:.8f}",
                    "m_label": m_label,
                    "m_num": "" if m_num is None else str(m_num),
                    "m_den": "" if m_den is None else str(m_den),
                    "ub_exact_num": str(ub_num),
                    "ub_exact_den": str(ub_den),
                    "status": "PROVED_NEG",
                })
                break
            if best_ub_num is None or ub_num * best_ub_den < best_ub_num * ub_den:
                best_ub_num, best_ub_den = ub_num, ub_den
                best_m = (m_label, m_num, m_den)

        if not proved:
            if depth >= MAX_DEPTH:
                gaps += 1
                leaves.append({
                    "l_num": str(l_num),
                    "h_num": str(h_num),
                    "den": str(den),
                    "depth": depth,
                    "l_float": f"{l_num/den:.8f}",
                    "h_float": f"{h_num/den:.8f}",
                    "m_label": best_m[0],
                    "m_num": "" if best_m[1] is None else str(best_m[1]),
                    "m_den": "" if best_m[2] is None else str(best_m[2]),
                    "ub_exact_num": str(best_ub_num),
                    "ub_exact_den": str(best_ub_den),
                    "status": "GAP",
                })
            else:
                # Bisect [l_num/den, h_num/den] at midpoint
                stack.append((2 * l_num + 1, 2 * h_num, depth + 1))
                stack.append((2 * l_num, 2 * l_num + 1, depth + 1))

    # Sort leaves by left endpoint
    leaves.sort(key=lambda r: int(r["l_num"]) / int(r["den"]))
    print(f"CERTIFICATE_DONE: leaves={len(leaves)} gaps={gaps} max_depth={max_depth_seen}")
    print(f"M_USAGE: {dict(m_usage)}")

    summary_rows = [{
        "edition": "WPP2024",
        "window": "2018-2023",
        "age_group": "15-19",
        "k_forbidden_max": K_TARGET,
        "witness_k_valid": 14,
        "witness_check": "PASS",
        "total_leaves": len(leaves),
        "proved_neg_leaves": sum(1 for r in leaves if r["status"] == "PROVED_NEG"),
        "gap_leaves": gaps,
        "max_depth": max_depth_seen,
        "m_usage": ";".join(f"{k}:{v}" for k, v in sorted(m_usage.items())),
        "verdict": f"PROVED_IMPOSSIBLE_LE_{K_TARGET}" if gaps == 0 else f"INCOMPLETE_GAPS_{gaps}",
    }]

    def write_csv(name, rows):
        path = BASE / name
        with path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(f"WROTE: {path} ({len(rows)} rows)")

    write_csv("regioncert_witness_check.csv", wit_rows)
    write_csv("regioncert_leaves.csv", leaves)
    write_csv("regioncert_summary.csv", summary_rows)


if __name__ == "__main__":
    main()
