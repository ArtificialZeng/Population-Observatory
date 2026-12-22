#!/usr/bin/env python3
"""Build exact certificates for 2016->2023 (k*=8) and 2017->2023 (k*=14) keeping 156,
verify both witnesses step by step, and test leave-one-out on adjacent 3-year pooled
comparisons ending in 2021, 2022, and 2023. Pure Python standard library only.
"""
import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

BASE = Path(__file__).resolve().parent
FERT_PATH = BASE / "fertility24.csv"
LOC_PATH = BASE / "locations24.csv"
WIT_PATH = BASE / "historycert_witnesses.csv"
SCALE = 1000
MAX_DEPTH = 24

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


def to_int(s):
    d = Decimal(s.strip()) * SCALE
    iv = int(d)
    assert d == iv, f"Non-integer after x{SCALE}: {s}"
    return iv


def load_data(needed_years):
    locs = {}
    with LOC_PATH.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            locs[r["id"]] = r["location"]
    n = {y: defaultdict(int) for y in needed_years}
    t = {y: defaultdict(int) for y in needed_years}
    seen = set()
    with FERT_PATH.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            yr = int(r["year"])
            if yr not in needed_years:
                continue
            key = (r["id"], yr, r["age"])
            assert key not in seen, f"Duplicate: {key}"
            seen.add(key)
            val = to_int(r["Births"])
            t[yr][r["id"]] += val
            if r["age"] == "15":
                n[yr][r["id"]] += val
    return locs, n, t


def compute_ub(k_forb, l_num, h_num, den, m_label, m_num, m_den, n0_all, t0_all, n1_all, t1_all, items):
    if m_label == "only_U":
        ub_den = den
        all_val = den * n0_all - l_num * t0_all
        gains = [-(den * n0i - l_num * t0i) for n0i, t0i, _, _ in items]
        gains = [g for g in gains if g > 0]
    else:
        ub_den = m_den * den
        u_all = den * n0_all - l_num * t0_all
        v_all = h_num * t1_all - den * n1_all
        all_val = m_num * u_all + m_den * v_all
        gains = []
        for n0i, t0i, n1i, t1i in items:
            ui = den * n0i - l_num * t0i
            vi = h_num * t1i - den * n1i
            g = -(m_num * ui + m_den * vi)
            if g > 0:
                gains.append(g)
    gains.sort(reverse=True)
    return all_val + sum(gains[:k_forb]), ub_den


def build_cert(k_forb, n0_all, t0_all, n1_all, t1_all, items):
    stack = [(0, 1, 0)]
    leaves = []
    max_d = 0
    while stack:
        l_num, h_num, depth = stack.pop()
        if depth > max_d:
            max_d = depth
        den = 1 << depth
        proved = False
        for m_label, m_num, m_den in M_CANDIDATES:
            ub_num, ub_den = compute_ub(k_forb, l_num, h_num, den, m_label, m_num, m_den, n0_all, t0_all, n1_all, t1_all, items)
            if ub_num < 0:
                proved = True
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
        if not proved:
            assert depth < MAX_DEPTH, f"Hit MAX_DEPTH at {l_num}/{den}"
            stack.append((2 * l_num + 1, 2 * h_num, depth + 1))
            stack.append((2 * l_num, 2 * l_num + 1, depth + 1))
    leaves.sort(key=lambda r: int(r["l_num"]) / int(r["den"]))
    return leaves, max_d


def main():
    needed = set(range(2016, 2024))
    locs, n, t = load_data(needed)
    other_ids = sorted(i for i in locs if i != "900")
    removable = [i for i in other_ids if i != "156"]

    wit_by_win = defaultdict(list)
    with WIT_PATH.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["window"] in ("2016-2023", "2017-2023"):
                wit_by_win[r["window"]].append(r)

    wit_out = []
    for y0, k_forb, out_leaf_name in [(2016, 7, "historycase_leaves_2016.csv"), (2017, 13, "historycase_leaves_2017.csv")]:
        wkey = f"{y0}-2023"
        n0_all, t0_all = n[y0]["900"], t[y0]["900"]
        n1_all, t1_all = n[2023]["900"], t[2023]["900"]
        assert sum(n[y0][i] for i in other_ids) == n0_all
        assert sum(t[y0][i] for i in other_ids) == t0_all
        assert sum(n[2023][i] for i in other_ids) == n1_all
        assert sum(t[2023][i] for i in other_ids) == t1_all

        cn0, ct0, cn1, ct1 = n0_all, t0_all, n1_all, t1_all
        wlist = sorted(wit_by_win[wkey], key=lambda x: int(x["step"]))
        assert len(wlist) == k_forb + 1
        for idx, r in enumerate(wlist):
            rid = r["removed_id"]
            assert rid != "156"
            cn0 -= n[y0][rid]; ct0 -= t[y0][rid]
            cn1 -= n[2023][rid]; ct1 -= t[2023][rid]
            cp = cn1 * ct0 - cn0 * ct1
            assert cp == int(r["exact_cross_prod"])
            flipped = cp <= 0
            assert flipped == (idx == k_forb)
            wit_out.append({
                "window": wkey,
                "step": idx + 1,
                "removed_id": rid,
                "location": locs[rid],
                "rem_delta_pp": f"{100*(cn1/ct1 - cn0/ct0):+.6f}",
                "exact_cross_prod": str(cp),
                "flipped": "YES" if flipped else "NO",
            })

        items = [(n[y0][i], t[y0][i], n[2023][i], t[2023][i]) for i in removable]
        leaves, max_d = build_cert(k_forb, n0_all, t0_all, n1_all, t1_all, items)
        with (BASE / out_leaf_name).open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(leaves[0].keys()))
            w.writeheader()
            w.writerows(leaves)
        print(f"[{wkey}] k*={k_forb+1} PROVED: leaves={len(leaves)} max_depth={max_d} wit_last_cp={wit_out[-1]['exact_cross_prod']}")

    with (BASE / "historycase_witness_check.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(wit_out[0].keys()))
        w.writeheader()
        w.writerows(wit_out)

    pooled_rows = []
    for E in [2021, 2022, 2023]:
        p_yrs = [E - 5, E - 4, E - 3]
        c_yrs = [E - 2, E - 1, E]
        pn_all = sum(n[y]["900"] for y in p_yrs)
        pt_all = sum(t[y]["900"] for y in p_yrs)
        cn_all = sum(n[y]["900"] for y in c_yrs)
        ct_all = sum(t[y]["900"] for y in c_yrs)
        cp_all = cn_all * pt_all - pn_all * ct_all
        sgn_all = 1 if cp_all > 0 else (-1 if cp_all < 0 else 0)
        d_all = 100.0 * (cn_all / ct_all - pn_all / pt_all)

        flippers = []
        for oid in other_ids:
            pn = pn_all - sum(n[y][oid] for y in p_yrs)
            pt = pt_all - sum(t[y][oid] for y in p_yrs)
            cn = cn_all - sum(n[y][oid] for y in c_yrs)
            ct = ct_all - sum(t[y][oid] for y in c_yrs)
            cp = cn * pt - pn * ct
            sgn_o = 1 if cp > 0 else (-1 if cp < 0 else 0)
            if sgn_o * sgn_all < 0:
                d_o = 100.0 * (cn / ct - pn / pt)
                flippers.append((oid, locs[oid], d_o))
        flip_str = ";".join(f"{oid}({loc}):{d:+.4f}pp" for oid, loc, d in flippers)
        print(
            f"[3Y {p_yrs[0]}-{p_yrs[-1]} -> {c_yrs[0]}-{c_yrs[-1]}] "
            f"global={d_all:+.4f}pp (cp={cp_all}) | flippers={len(flippers)} {flip_str}"
        )
        pooled_rows.append({
            "endpoint": E,
            "prev_3y": f"{p_yrs[0]}-{p_yrs[-1]}",
            "curr_3y": f"{c_yrs[0]}-{c_yrs[-1]}",
            "prev_pct": f"{100*pn_all/pt_all:.6f}",
            "curr_pct": f"{100*cn_all/ct_all:.6f}",
            "delta_pp": f"{d_all:+.6f}",
            "exact_cross_prod": str(cp_all),
            "n_flippers": len(flippers),
            "flippers": flip_str,
        })

    with (BASE / "historycase_3y_pooled.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(pooled_rows[0].keys()))
        w.writeheader()
        w.writerows(pooled_rows)
    print("DONE_BUILD")


if __name__ == "__main__":
    main()
