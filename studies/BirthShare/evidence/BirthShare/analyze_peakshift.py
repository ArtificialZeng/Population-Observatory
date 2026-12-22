#!/usr/bin/env python3
"""Deterministic offline analysis for peakshift.

Pre-specified outcome: 15-19 births as % of total all-age births (10-19 and 20-24 controls).
Scopes: global_900, excl_156 (900-156), excl_356 (900-356), excl_156_356 (900-156-356).
Years: 1950..2023 (all 74 years).
Checks:
  - Historical min/max year & value; exact rank of 2023/2022/2021 (1=lowest, 74=highest).
  - All base years b < E for E in {2023, 2022, 2021} (share(E) - share(b) in pp).
  - Pooled adjacent 3-year and 5-year windows (sum num / sum tot) ending at each year,
    comparing all earlier non-overlapping windows against E in {2023, 2022, 2021},
    plus immediately adjacent non-overlapping [E-2w+1..E-w] vs [E-w+1..E].
  - Recent year-over-year changes (2018->2019..2022->2023).
"""
import csv
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent
CSV_PATH = BASE / "fertility24.csv"
NEEDED_IDS = {"900", "156", "356"}
SCOPES = ["global_900", "excl_156", "excl_356", "excl_156_356"]
GROUPS = ["age_15_19", "age_10_19", "age_20_24"]
ENDPOINTS = [2023, 2022, 2021]


def load_births():
    # births[id][year][age_str] = float
    births = {i: defaultdict(dict) for i in NEEDED_IDS}
    all_ids = set()
    dups = 0
    seen = set()
    with CSV_PATH.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            lid = row["id"]
            all_ids.add(lid)
            if lid not in NEEDED_IDS:
                continue
            yr = int(row["year"])
            age = row["age"]
            key = (lid, yr, age)
            if key in seen:
                dups += 1
                continue
            seen.add(key)
            births[lid][yr][age] = float(row["Births"])
    return births, sorted(all_ids), dups


def scope_age_births(births, scope, yr, age):
    b900 = births["900"][yr][age]
    b156 = births["156"][yr][age]
    b356 = births["356"][yr][age]
    if scope == "global_900":
        return b900
    if scope == "excl_156":
        return b900 - b156
    if scope == "excl_356":
        return b900 - b356
    if scope == "excl_156_356":
        return b900 - b156 - b356
    raise ValueError(scope)


def group_num_tot(births, scope, yr, grp):
    ages = sorted(births["900"][yr].keys(), key=int)
    tot = sum(scope_age_births(births, scope, yr, a) for a in ages)
    if grp == "age_15_19":
        num = scope_age_births(births, scope, yr, "15")
    elif grp == "age_10_19":
        num = scope_age_births(births, scope, yr, "10") + scope_age_births(births, scope, yr, "15")
    elif grp == "age_20_24":
        num = scope_age_births(births, scope, yr, "20")
    else:
        raise ValueError(grp)
    return num, tot


def pooled_pct(series_num, series_tot, years_list):
    sn = sum(series_num[y] for y in years_list)
    st = sum(series_tot[y] for y in years_list)
    return 100.0 * sn / st


def main():
    births, all_ids, dups = load_births()
    print(f"DUPLICATES={dups} TOTAL_UNIQUE_IDS={len(all_ids)} NEEDED_PRESENT={all(i in all_ids for i in NEEDED_IDS)}")
    years = sorted(births["900"].keys())
    print(f"YEARS={years[0]}..{years[-1]} (n={len(years)})")

    long_rows = []
    summary_rows = []
    window_rows = []

    for scope in SCOPES:
        for grp in GROUPS:
            s_num = {}
            s_tot = {}
            s_pct = {}
            for y in years:
                n, t = group_num_tot(births, scope, y, grp)
                s_num[y] = n
                s_tot[y] = t
                s_pct[y] = 100.0 * n / t

            # 3y and 5y pooled ending at y
            p3 = {}
            p5 = {}
            for y in years:
                if y - 2 >= years[0]:
                    p3[y] = pooled_pct(s_num, s_tot, [y - 2, y - 1, y])
                if y - 4 >= years[0]:
                    p5[y] = pooled_pct(s_num, s_tot, [y - 4, y - 3, y - 2, y - 1, y])

            # Long table (all 74 years)
            for idx, y in enumerate(years):
                yoy = s_pct[y] - s_pct[years[idx - 1]] if idx > 0 else None
                long_rows.append({
                    "scope": scope,
                    "age_group": grp,
                    "year": y,
                    "share_pct": f"{s_pct[y]:.6f}",
                    "yoy_pp": f"{yoy:.6f}" if yoy is not None else "",
                    "delta_2023_minus_y_pp": f"{s_pct[2023] - s_pct[y]:.6f}",
                    "delta_2022_minus_y_pp": f"{s_pct[2022] - s_pct[y]:.6f}",
                    "delta_2021_minus_y_pp": f"{s_pct[2021] - s_pct[y]:.6f}",
                    "pooled_3y_pct": f"{p3[y]:.6f}" if y in p3 else "",
                    "pooled_5y_pct": f"{p5[y]:.6f}" if y in p5 else "",
                })

            # Ranks (1 = lowest, 74 = highest)
            sorted_asc = sorted(years, key=lambda y: (s_pct[y], y))
            min_y, min_v = sorted_asc[0], s_pct[sorted_asc[0]]
            max_y, max_v = sorted_asc[-1], s_pct[sorted_asc[-1]]
            ranks = {y: i + 1 for i, y in enumerate(sorted_asc)}

            # Base-year counts for endpoints E in {2023, 2022, 2021}
            ep_stats = {}
            for E in ENDPOINTS:
                bases = [b for b in years if b < E]
                up = [b for b in bases if s_pct[E] > s_pct[b]]
                dn = [b for b in bases if s_pct[E] < s_pct[b]]
                fl = [b for b in bases if s_pct[E] == s_pct[b]]
                # Pooled adjacent non-overlapping windows vs [E-w+1..E]
                adj3_prev = pooled_pct(s_num, s_tot, [E - 5, E - 4, E - 3])
                adj3_curr = p3[E]
                adj3_delta = adj3_curr - adj3_prev
                adj5_prev = pooled_pct(s_num, s_tot, [E - 9, E - 8, E - 7, E - 6, E - 5])
                adj5_curr = p5[E]
                adj5_delta = adj5_curr - adj5_prev
                # Non-overlapping earlier 3y / 5y windows (ending <= E - w)
                up3 = sum(1 for y2 in p3 if y2 <= E - 3 and p3[E] > p3[y2])
                dn3 = sum(1 for y2 in p3 if y2 <= E - 3 and p3[E] < p3[y2])
                up5 = sum(1 for y2 in p5 if y2 <= E - 5 and p5[E] > p5[y2])
                dn5 = sum(1 for y2 in p5 if y2 <= E - 5 and p5[E] < p5[y2])

                ep_stats[E] = {
                    "up": len(up),
                    "dn": len(dn),
                    "fl": len(fl),
                    "up_years": up,
                    "adj3_delta": adj3_delta,
                    "adj5_delta": adj5_delta,
                    "up3": up3,
                    "dn3": dn3,
                    "up5": up5,
                    "dn5": dn5,
                }
                window_rows.append({
                    "scope": scope,
                    "age_group": grp,
                    "endpoint": E,
                    "n_bases": len(bases),
                    "base_up_count": len(up),
                    "base_down_count": len(dn),
                    "base_up_years_sample": ",".join(str(x) for x in up[:12]) + ("..." if len(up) > 12 else ""),
                    "adj3_prev_pct": f"{adj3_prev:.6f}",
                    "adj3_curr_pct": f"{adj3_curr:.6f}",
                    "adj3_delta_pp": f"{adj3_delta:.6f}",
                    "nonov3_up": up3,
                    "nonov3_down": dn3,
                    "adj5_prev_pct": f"{adj5_prev:.6f}",
                    "adj5_curr_pct": f"{adj5_curr:.6f}",
                    "adj5_delta_pp": f"{adj5_delta:.6f}",
                    "nonov5_up": up5,
                    "nonov5_down": dn5,
                })

            yoy_22_23 = s_pct[2023] - s_pct[2022]
            yoy_21_22 = s_pct[2022] - s_pct[2021]
            yoy_20_21 = s_pct[2021] - s_pct[2020]
            yoy_19_20 = s_pct[2020] - s_pct[2019]

            summary_rows.append({
                "scope": scope,
                "age_group": grp,
                "min_year": min_y,
                "min_pct": f"{min_v:.6f}",
                "max_year": max_y,
                "max_pct": f"{max_v:.6f}",
                "pct_2021": f"{s_pct[2021]:.6f}",
                "rank_2021_asc": ranks[2021],
                "pct_2022": f"{s_pct[2022]:.6f}",
                "rank_2022_asc": ranks[2022],
                "pct_2023": f"{s_pct[2023]:.6f}",
                "rank_2023_asc": ranks[2023],
                "yoy_19_20_pp": f"{yoy_19_20:.6f}",
                "yoy_20_21_pp": f"{yoy_20_21:.6f}",
                "yoy_21_22_pp": f"{yoy_21_22:.6f}",
                "yoy_22_23_pp": f"{yoy_22_23:.6f}",
                "E2023_up_bases": ep_stats[2023]["up"],
                "E2023_dn_bases": ep_stats[2023]["dn"],
                "E2023_adj3_pp": f"{ep_stats[2023]['adj3_delta']:.6f}",
                "E2023_adj5_pp": f"{ep_stats[2023]['adj5_delta']:.6f}",
            })
            if grp == "age_15_19" or scope == "global_900":
                print(
                    f"[{scope:12s} | {grp:9s}] min={min_y}({min_v:.4f}%) max={max_y}({max_v:.4f}%) | "
                    f"2023={s_pct[2023]:.4f}% rk={ranks[2023]}/74 | "
                    f"yoy21-22={yoy_21_22:+.4f} yoy22-23={yoy_22_23:+.4f} | "
                    f"E23 bases up/dn={ep_stats[2023]['up']}/{ep_stats[2023]['dn']} "
                    f"adj3={ep_stats[2023]['adj3_delta']:+.4f} adj5={ep_stats[2023]['adj5_delta']:+.4f}"
                )

    def write_csv(name, rows):
        path = BASE / name
        with path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(f"WROTE: {path} ({len(rows)} rows)")

    write_csv("peakshift_long.csv", long_rows)
    write_csv("peakshift_summary.csv", summary_rows)
    write_csv("peakshift_windows.csv", window_rows)


if __name__ == "__main__":
    main()
