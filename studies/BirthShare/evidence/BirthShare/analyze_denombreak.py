#!/usr/bin/env python3
"""Deterministic offline analysis for denombreak.

Primary dataset: fertility24.csv + locations24.csv (2024 edition).
Age groups: age_15_19 (primary, age=='15'), age_10_19 (control, age in {'10','15'}).
Intervals [t0, t1]: 2018-2023, 2015-2023, 2017-2023, 2019-2023.
Critical total births T_i* holding rest-of-world (900 - i) constant at t1:
  (N_r + s_i * T_i*) / (T_r + T_i*) = p0  =>  T_i* = (p0 * T_r - N_r) / (s_i - p0)
  where p0 = N_w(t0) / T_w(t0), tested for s_i = s_i(t1) and s_i = s_i(t0).
Checks whether T_i* lies strictly between actual T_i(t0) and T_i(t1),
and verifies global share on both sides T_i* - eps and T_i* + eps.
Note: Pure accounting counterfactual; NOT a causal estimate.
"""
import csv
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent
FERT_PATH = BASE / "fertility24.csv"
LOC_PATH = BASE / "locations24.csv"
INTERVALS = [(2018, 2023), (2015, 2023), (2017, 2023), (2019, 2023)]
NEEDED_YEARS = {2015, 2017, 2018, 2019, 2023}
GROUPS = [("age_15_19", {"15"}), ("age_10_19", {"10", "15"})]
EPS_REL = 0.001


def load_locations():
    locs = {}
    with LOC_PATH.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            locs[row["id"]] = row["location"]
    return locs


def load_births():
    # num[grp][id][year], tot[id][year]
    tot = defaultdict(lambda: defaultdict(float))
    num = {gname: defaultdict(lambda: defaultdict(float)) for gname, _ in GROUPS}
    dups = 0
    seen = set()
    with FERT_PATH.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            yr = int(row["year"])
            if yr not in NEEDED_YEARS:
                continue
            lid = row["id"]
            age = row["age"]
            key = (lid, yr, age)
            if key in seen:
                dups += 1
                continue
            seen.add(key)
            b = float(row["Births"])
            tot[lid][yr] += b
            for gname, aset in GROUPS:
                if age in aset:
                    num[gname][lid][yr] += b
    return num, tot, dups


def solve_critical(nw0, tw0, ni1, ti1, si):
    p0 = nw0 / tw0
    nw1 = nw0  # unused
    nr = None
    return p0


def calc_t_star(p0, n_row, t_row, si):
    denom = si - p0
    if abs(denom) < 1e-15:
        return None, "ZERO_DENOM"
    t_star = (p0 * t_row - n_row) / denom
    if t_star < 0:
        return t_star, "NEGATIVE"
    return t_star, "VALID"


def main():
    locs = load_locations()
    num, tot, dups = load_births()
    other_ids = sorted(i for i in locs.keys() if i != "900")
    print(f"DUPLICATES={dups} N_LOCS={len(locs)} N_NON_WORLD={len(other_ids)}")

    # Verify sum check at 2023
    sum_2023 = sum(tot[i][2023] for i in other_ids)
    w_2023 = tot["900"][2023]
    print(f"SUM_CHECK_2023: sum_non_world={sum_2023:.3f} world_900={w_2023:.3f} diff={sum_2023 - w_2023:.6f}")

    summary_rows = []
    region_rows = []

    for gname, _ in GROUPS:
        print(f"\n=== GROUP: {gname} ===")
        for t0, t1 in INTERVALS:
            nw0, tw0 = num[gname]["900"][t0], tot["900"][t0]
            nw1, tw1 = num[gname]["900"][t1], tot["900"][t1]
            p0 = nw0 / tw0
            p1 = nw1 / tw1

            # Region 156 and RoW
            n156_0, t156_0 = num[gname]["156"][t0], tot["156"][t0]
            n156_1, t156_1 = num[gname]["156"][t1], tot["156"][t1]
            s156_0 = n156_0 / t156_0
            s156_1 = n156_1 / t156_1
            nr_156 = nw1 - n156_1
            tr_156 = tw1 - t156_1

            row_entry = {
                "age_group": gname,
                "interval": f"{t0}-{t1}",
                "world_tot_t0": f"{tw0:.3f}",
                "world_num_t0": f"{nw0:.3f}",
                "world_pct_t0": f"{100*p0:.6f}",
                "world_tot_t1": f"{tw1:.3f}",
                "world_num_t1": f"{nw1:.3f}",
                "world_pct_t1": f"{100*p1:.6f}",
                "world_delta_pp": f"{100*(p1-p0):.6f}",
                "r156_tot_t0": f"{t156_0:.3f}",
                "r156_num_t0": f"{n156_0:.3f}",
                "r156_pct_t0": f"{100*s156_0:.6f}",
                "r156_tot_t1": f"{t156_1:.3f}",
                "r156_num_t1": f"{n156_1:.3f}",
                "r156_pct_t1": f"{100*s156_1:.6f}",
                "r156_delta_pp": f"{100*(s156_1-s156_0):.6f}",
                "row_tot_t0": f"{tw0-t156_0:.3f}",
                "row_num_t0": f"{nw0-n156_0:.3f}",
                "row_pct_t0": f"{100*(nw0-n156_0)/(tw0-t156_0):.6f}",
                "row_tot_t1": f"{tr_156:.3f}",
                "row_num_t1": f"{nr_156:.3f}",
                "row_pct_t1": f"{100*nr_156/tr_156:.6f}",
            }

            for label, si in [("end_share", s156_1), ("start_share", s156_0)]:
                ts, status = calc_t_star(p0, nr_156, tr_156, si)
                lo, hi = min(t156_0, t156_1), max(t156_0, t156_1)
                in_between = (status == "VALID" and lo <= ts <= hi)
                if status == "VALID":
                    eps = max(1.0, EPS_REL * ts)
                    p_lo = 100.0 * (nr_156 + si * (ts - eps)) / (tr_156 + (ts - eps))
                    p_hi = 100.0 * (nr_156 + si * (ts + eps)) / (tr_156 + (ts + eps))
                    rel_chg = 100.0 * (ts - t156_1) / t156_1
                    abs_chg = ts - t156_1
                else:
                    p_lo = p_hi = rel_chg = abs_chg = None
                row_entry[f"r156_{label}_status"] = status
                row_entry[f"r156_{label}_Tstar"] = f"{ts:.3f}" if ts is not None else ""
                row_entry[f"r156_{label}_rel_vs_t1_pct"] = f"{rel_chg:.3f}" if rel_chg is not None else ""
                row_entry[f"r156_{label}_abs_vs_t1"] = f"{abs_chg:.3f}" if abs_chg is not None else ""
                row_entry[f"r156_{label}_in_t0_t1"] = "YES" if in_between else "NO"
                row_entry[f"r156_{label}_p_minus_eps"] = f"{p_lo:.6f}" if p_lo is not None else ""
                row_entry[f"r156_{label}_p_plus_eps"] = f"{p_hi:.6f}" if p_hi is not None else ""

            summary_rows.append(row_entry)
            print(
                f"  [{t0}-{t1}] W: {100*p0:.4f}%->{100*p1:.4f}% ({100*(p1-p0):+.4f}pp) | "
                f"156 T0={t156_0:.1f} T1={t156_1:.1f} s0={100*s156_0:.3f}% s1={100*s156_1:.3f}% | "
                f"T*(s1)={row_entry['r156_end_share_Tstar']} ({row_entry['r156_end_share_status']}, between={row_entry['r156_end_share_in_t0_t1']}, rel={row_entry['r156_end_share_rel_vs_t1_pct']}%) | "
                f"T*(s0)={row_entry['r156_start_share_Tstar']} ({row_entry['r156_start_share_status']}, between={row_entry['r156_start_share_in_t0_t1']}, rel={row_entry['r156_start_share_rel_vs_t1_pct']}%)"
            )

            # Evaluate ALL other regions (holding s_i = s_i(t1))
            valid_list = []
            for lid in other_ids:
                ti0, ti1 = tot[lid][t0], tot[lid][t1]
                ni0, ni1 = num[gname][lid][t0], num[gname][lid][t1]
                if ti1 <= 0:
                    continue
                si1 = ni1 / ti1
                nr_i = nw1 - ni1
                tr_i = tw1 - ti1
                ts, status = calc_t_star(p0, nr_i, tr_i, si1)
                if status != "VALID":
                    continue
                rel_abs = abs(ts - ti1) / ti1
                abs_diff = abs(ts - ti1)
                in_b = min(ti0, ti1) <= ts <= max(ti0, ti1)
                valid_list.append({
                    "lid": lid,
                    "loc": locs[lid],
                    "ti0": ti0,
                    "ti1": ti1,
                    "si1": si1,
                    "ts": ts,
                    "abs_diff": abs_diff,
                    "signed_diff": ts - ti1,
                    "rel_abs": rel_abs,
                    "signed_rel": (ts - ti1) / ti1,
                    "in_between": in_b,
                })

            by_rel = sorted(valid_list, key=lambda x: (x["rel_abs"], x["lid"]))[:5]
            by_abs = sorted(valid_list, key=lambda x: (x["abs_diff"], x["lid"]))[:5]
            for rk, item in enumerate(by_rel, start=1):
                region_rows.append({
                    "age_group": gname,
                    "interval": f"{t0}-{t1}",
                    "rank_by": "relative",
                    "rank": rk,
                    "id": item["lid"],
                    "location": item["loc"],
                    "tot_t0": f"{item['ti0']:.3f}",
                    "tot_t1": f"{item['ti1']:.3f}",
                    "share_t1_pct": f"{100*item['si1']:.4f}",
                    "Tstar": f"{item['ts']:.3f}",
                    "signed_abs_chg": f"{item['signed_diff']:.3f}",
                    "signed_rel_pct": f"{100*item['signed_rel']:.3f}",
                    "in_t0_t1": "YES" if item["in_between"] else "NO",
                })
            for rk, item in enumerate(by_abs, start=1):
                region_rows.append({
                    "age_group": gname,
                    "interval": f"{t0}-{t1}",
                    "rank_by": "absolute",
                    "rank": rk,
                    "id": item["lid"],
                    "location": item["loc"],
                    "tot_t0": f"{item['ti0']:.3f}",
                    "tot_t1": f"{item['ti1']:.3f}",
                    "share_t1_pct": f"{100*item['si1']:.4f}",
                    "Tstar": f"{item['ts']:.3f}",
                    "signed_abs_chg": f"{item['signed_diff']:.3f}",
                    "signed_rel_pct": f"{100*item['signed_rel']:.3f}",
                    "in_t0_t1": "YES" if item["in_between"] else "NO",
                })
            print(
                f"    nearest REL #1: {by_rel[0]['lid']}({by_rel[0]['loc']}) rel={100*by_rel[0]['signed_rel']:+.2f}% T*={by_rel[0]['ts']:.1f} (between={by_rel[0]['in_between']}) | "
                f"nearest ABS #1: {by_abs[0]['lid']}({by_abs[0]['loc']}) abs={by_abs[0]['signed_diff']:+.1f} T*={by_abs[0]['ts']:.1f} (between={by_abs[0]['in_between']})"
            )

    def write_csv(name, rows):
        path = BASE / name
        with path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(f"WROTE: {path} ({len(rows)} rows)")

    write_csv("denombreak_summary.csv", summary_rows)
    write_csv("denombreak_regions_top.csv", region_rows)


if __name__ == "__main__":
    main()
