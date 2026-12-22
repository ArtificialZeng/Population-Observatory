#!/usr/bin/env python3
"""Pure Python stdlib comparison of WPP2022 (fertility22.csv) vs WPP2024
(fertility24.csv) over common historical years 1950-2021 (all 2,556 windows).

Focus: World (900) age 15-19 (age=15) Births (thousands), ASFR (per 1,000),
share of all-age births (%), and World minus China (id=156) share (%).
Zeros/equalities are tracked explicitly as '0'. Vintage differences are NOT
causally attributed.
"""

import csv
import itertools
from collections import Counter, defaultdict


def load_vintage(path):
    w_data = defaultdict(dict)  # year -> age -> (births, asfr)
    c_data = defaultdict(dict)  # year -> age -> (births, asfr)
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            lid = r["id"]
            if lid not in ("900", "156"):
                continue
            y = int(r["year"])
            if y < 1950 or y > 2021:
                continue
            a = int(r["age"])
            val = (float(r["Births"]), float(r["ASFR"]))
            if lid == "900":
                w_data[y][a] = val
            else:
                c_data[y][a] = val

    years = sorted(w_data.keys())
    assert years == list(range(1950, 2022)), f"{path}: unexpected years"
    assert sorted(c_data.keys()) == years, f"{path}: China years mismatch"

    annual = {}
    for y in years:
        w_tot = sum(v[0] for v in w_data[y].values())
        w_b15, w_r15 = w_data[y][15]
        w_sh15 = 100.0 * w_b15 / w_tot

        c_tot = sum(v[0] for v in c_data[y].values())
        c_b15 = c_data[y][15][0]

        ex_tot = w_tot - c_tot
        ex_b15 = w_b15 - c_b15
        ex_sh15 = 100.0 * ex_b15 / ex_tot

        annual[y] = {
            "world_total_births_k": w_tot,
            "world_births_15_19_k": w_b15,
            "world_asfr_15_19_per_1000": w_r15,
            "world_share_15_19_pct": w_sh15,
            "china_total_births_k": c_tot,
            "china_births_15_19_k": c_b15,
            "ex156_total_births_k": ex_tot,
            "ex156_births_15_19_k": ex_b15,
            "ex156_share_15_19_pct": ex_sh15,
        }
    return years, annual


def sgn(x):
    if x > 0:
        return "+"
    if x < 0:
        return "-"
    return "0"


def write_csv(path, rows):
    if not rows:
        return
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    years, a22 = load_vintage("fertility22.csv")
    years24, a24 = load_vintage("fertility24.csv")
    assert years == years24

    # Annual long table
    annual_rows = []
    for vname, ad in [("WPP2022", a22), ("WPP2024", a24)]:
        for y in years:
            r = ad[y]
            annual_rows.append({
                "vintage": vname,
                "year": y,
                "world_total_births_k": f"{r['world_total_births_k']:.4f}",
                "world_births_15_19_k": f"{r['world_births_15_19_k']:.4f}",
                "world_asfr_15_19_per_1000": f"{r['world_asfr_15_19_per_1000']:.4f}",
                "world_share_15_19_pct": f"{r['world_share_15_19_pct']:.6f}",
                "china_total_births_k": f"{r['china_total_births_k']:.4f}",
                "china_births_15_19_k": f"{r['china_births_15_19_k']:.4f}",
                "ex156_total_births_k": f"{r['ex156_total_births_k']:.4f}",
                "ex156_births_15_19_k": f"{r['ex156_births_15_19_k']:.4f}",
                "ex156_share_15_19_pct": f"{r['ex156_share_15_19_pct']:.6f}",
            })

    # All C(72, 2) = 2,556 windows
    win_rows = []
    pat22 = Counter()
    pat24 = Counter()
    zeros_count = Counter()
    rev22_list = []
    rev24_list = []
    rev_both_list = []
    rev_only22 = []
    rev_only24 = []
    brs_mmp_both = 0
    brs_mmp_only22 = []
    brs_mmp_only24 = []
    key_wins = []

    for y0, y1 in itertools.combinations(years, 2):
        # WPP2022 diffs
        b22 = a22[y1]["world_births_15_19_k"] - a22[y0]["world_births_15_19_k"]
        r22 = a22[y1]["world_asfr_15_19_per_1000"] - a22[y0]["world_asfr_15_19_per_1000"]
        s22 = a22[y1]["world_share_15_19_pct"] - a22[y0]["world_share_15_19_pct"]
        ex22 = a22[y1]["ex156_share_15_19_pct"] - a22[y0]["ex156_share_15_19_pct"]
        p22 = sgn(b22) + sgn(r22) + sgn(s22)

        # WPP2024 diffs
        b24 = a24[y1]["world_births_15_19_k"] - a24[y0]["world_births_15_19_k"]
        r24 = a24[y1]["world_asfr_15_19_per_1000"] - a24[y0]["world_asfr_15_19_per_1000"]
        s24 = a24[y1]["world_share_15_19_pct"] - a24[y0]["world_share_15_19_pct"]
        ex24 = a24[y1]["ex156_share_15_19_pct"] - a24[y0]["ex156_share_15_19_pct"]
        p24 = sgn(b24) + sgn(r24) + sgn(s24)

        pat22[p22] += 1
        pat24[p24] += 1
        if "0" in p22 or sgn(ex22) == "0":
            zeros_count["WPP2022_any_zero"] += 1
        if "0" in p24 or sgn(ex24) == "0":
            zeros_count["WPP2024_any_zero"] += 1

        # World share UP, ex-156 share DOWN
        is_rev22 = (s22 > 0 and ex22 < 0)
        is_rev24 = (s24 > 0 and ex24 < 0)
        if is_rev22:
            rev22_list.append((y0, y1, s22, ex22, s24, ex24))
        if is_rev24:
            rev24_list.append((y0, y1, s22, ex22, s24, ex24))
        if is_rev22 and is_rev24:
            rev_both_list.append((y0, y1))
        elif is_rev22 and not is_rev24:
            rev_only22.append((y0, y1, s22, ex22, s24, ex24))
        elif is_rev24 and not is_rev22:
            rev_only24.append((y0, y1, s22, ex22, s24, ex24))

        # B- R- S+ comparison
        mmp22 = (p22 == "--+")
        mmp24 = (p24 == "--+")
        if mmp22 and mmp24:
            brs_mmp_both += 1
        elif mmp22 and not mmp24:
            brs_mmp_only22.append((y0, y1, p24))
        elif mmp24 and not mmp22:
            brs_mmp_only24.append((y0, y1, p22))

        if y1 == 2021 and 2015 <= y0 <= 2020:
            key_wins.append((y0, y1, p22, s22, ex22, is_rev22, p24, s24, ex24, is_rev24))

        win_rows.append({
            "start_year": y0,
            "end_year": y1,
            "lag_years": y1 - y0,
            "wpp22_d_births_k": f"{b22:.4f}",
            "wpp22_d_asfr": f"{r22:.4f}",
            "wpp22_d_share_pp": f"{s22:.6f}",
            "wpp22_signs_BRS": p22,
            "wpp22_d_ex156_share_pp": f"{ex22:.6f}",
            "wpp22_ex156_sign": sgn(ex22),
            "wpp22_world_up_ex156_down": "YES" if is_rev22 else "NO",
            "wpp24_d_births_k": f"{b24:.4f}",
            "wpp24_d_asfr": f"{r24:.4f}",
            "wpp24_d_share_pp": f"{s24:.6f}",
            "wpp24_signs_BRS": p24,
            "wpp24_d_ex156_share_pp": f"{ex24:.6f}",
            "wpp24_ex156_sign": sgn(ex24),
            "wpp24_world_up_ex156_down": "YES" if is_rev24 else "NO",
            "brs_agree": "YES" if p22 == p24 else "NO",
            "ex156_rev_agree": "YES" if is_rev22 == is_rev24 else "NO",
        })

    # Summary CSV
    summary_rows = [
        {"metric": "total_windows_1950_2021", "wpp2022": 2556, "wpp2024": 2556, "both_agree": 2556, "only_wpp2022": 0, "only_wpp2024": 0},
        {"metric": "brs_all_down_minus_minus_minus", "wpp2022": pat22["---"], "wpp2024": pat24["---"], "both_agree": sum(1 for r in win_rows if r["wpp22_signs_BRS"] == "---" and r["wpp24_signs_BRS"] == "---"), "only_wpp2022": sum(1 for r in win_rows if r["wpp22_signs_BRS"] == "---" and r["wpp24_signs_BRS"] != "---"), "only_wpp2024": sum(1 for r in win_rows if r["wpp22_signs_BRS"] != "---" and r["wpp24_signs_BRS"] == "---")},
        {"metric": "brs_births_rate_down_share_up", "wpp2022": pat22["--+"], "wpp2024": pat24["--+"], "both_agree": brs_mmp_both, "only_wpp2022": len(brs_mmp_only22), "only_wpp2024": len(brs_mmp_only24)},
        {"metric": "world_share_up_ex156_share_down", "wpp2022": len(rev22_list), "wpp2024": len(rev24_list), "both_agree": len(rev_both_list), "only_wpp2022": len(rev_only22), "only_wpp2024": len(rev_only24)},
        {"metric": "any_zero_or_equal_diff", "wpp2022": zeros_count["WPP2022_any_zero"], "wpp2024": zeros_count["WPP2024_any_zero"], "both_agree": "", "only_wpp2022": "", "only_wpp2024": ""},
    ]

    print(f"=== WPP2022 vs WPP2024 COMMON WINDOWS (1950-2021, n={len(win_rows)}) ===")
    print(f"BRS '---' (all down): WPP22={pat22['---']}, WPP24={pat24['---']}")
    print(f"BRS '--+' (B-,R-,S+): WPP22={pat22['--+']}, WPP24={pat24['--+']} | both={brs_mmp_both}, only22={len(brs_mmp_only22)}, only24={len(brs_mmp_only24)}")
    print(f"World S+ & ex-156 S-: WPP22={len(rev22_list)}, WPP24={len(rev24_list)} | both={len(rev_both_list)}, only22={len(rev_only22)}, only24={len(rev_only24)}")
    print(f"Any zero/equal diff : WPP22={zeros_count['WPP2022_any_zero']}, WPP24={zeros_count['WPP2024_any_zero']}")
    print(f"Exact BRS pattern agreement: {sum(1 for r in win_rows if r['brs_agree']=='YES')}/2556")
    print(f"Exact ex-156 reversal agreement: {sum(1 for r in win_rows if r['ex156_rev_agree']=='YES')}/2556")

    print("\n=== KEY WINDOWS ENDING IN 2021 (2015..2020 -> 2021) ===")
    for kw in key_wins:
        y0, y1, p22, s22, ex22, ir22, p24, s24, ex24, ir24 = kw
        print(
            f"  {y0}->{y1}: WPP22[{p22}] S={s22:+.4f}pp ex156={ex22:+.4f}pp rev={str(ir22):5s} | "
            f"WPP24[{p24}] S={s24:+.4f}pp ex156={ex24:+.4f}pp rev={str(ir24):5s}"
        )

    if rev_only22:
        print(f"\nSample rev_only22 (up to 5 of {len(rev_only22)}):")
        for x in rev_only22[:5]:
            print(f"  {x[0]}->{x[1]}: WPP22(S={x[2]:+.4f},ex={x[3]:+.4f}) vs WPP24(S={x[4]:+.4f},ex={x[5]:+.4f})")
    if rev_only24:
        print(f"\nSample rev_only24 (up to 5 of {len(rev_only24)}):")
        for x in rev_only24[:5]:
            print(f"  {x[0]}->{x[1]}: WPP22(S={x[2]:+.4f},ex={x[3]:+.4f}) vs WPP24(S={x[4]:+.4f},ex={x[5]:+.4f})")

    write_csv("agevintages_annual_long.csv", annual_rows)
    write_csv("agevintages_windows.csv", win_rows)
    write_csv("agevintages_summary.csv", summary_rows)
    print(f"\nWrote agevintages_annual_long.csv ({len(annual_rows)}), agevintages_windows.csv ({len(win_rows)}), agevintages_summary.csv ({len(summary_rows)})")


if __name__ == "__main__":
    main()
