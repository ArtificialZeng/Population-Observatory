#!/usr/bin/env python3
"""Pure Python stdlib WPP2024 historical scan (World=900, 1950-2023) for
counterexamples where Births drop, ASFR drops, and share of all-age births rises.

Primary:   age 15 (15-19) Births (thousands), ASFR (per 1,000), share (%).
Secondary: age 10+15 (10-19) Births (thousands) & share (%); ASFR_10 & ASFR_15
           kept strictly SEPARATE (never summed).
Lags:      1, 3, 5, 10, 15, 20 years across 1950-2023, plus 2018-2023 focus.
No forecasts. No individual-behavior inference.
"""

import csv
from collections import defaultdict


def load_world():
    data = defaultdict(dict)  # year -> age -> (births, asfr)
    with open("fertility24.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["id"] != "900":
                continue
            y = int(r["year"])
            a = int(r["age"])
            data[y][a] = (float(r["Births"]), float(r["ASFR"]))
    years = sorted(data.keys())
    assert years == list(range(1950, 2024)), f"Unexpected years: {years[0]}..{years[-1]}"
    expected_ages = {10, 15, 20, 25, 30, 35, 40, 45, 50}
    for y in years:
        assert set(data[y].keys()) == expected_ages, f"Missing ages in {y}"
    return years, data


def sign(x):
    if x > 0:
        return "+"
    if x < 0:
        return "-"
    return "0"


def longest_streaks(hits):
    """Given sorted list of (start, end) hit tuples (for fixed lag L), return
    (max_len, list of (first_start, last_end, count))."""
    if not hits:
        return 0, []
    streaks = []
    cur = [hits[0]]
    for h in hits[1:]:
        if h[0] == cur[-1][0] + 1:
            cur.append(h)
        else:
            streaks.append(cur)
            cur = [h]
    streaks.append(cur)
    mx = max(len(s) for s in streaks)
    best = [(s[0][0], s[0][1], s[-1][0], s[-1][1], len(s)) for s in streaks if len(s) == mx]
    return mx, best


def write_csv(path, rows):
    if not rows:
        return
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    years, data = load_world()
    annual = {}
    annual_rows = []
    for y in years:
        tot_b = sum(data[y][a][0] for a in data[y])
        b10, r10 = data[y][10]
        b15, r15 = data[y][15]
        b1019 = b10 + b15
        sh15 = 100.0 * b15 / tot_b
        sh1019 = 100.0 * b1019 / tot_b
        annual[y] = {
            "tot_b": tot_b,
            "b15": b15, "r15": r15, "sh15": sh15,
            "b10": b10, "r10": r10,
            "b1019": b1019, "sh1019": sh1019,
        }
        annual_rows.append({
            "year": y,
            "world_total_births_k": f"{tot_b:.4f}",
            "births_15_19_k": f"{b15:.4f}",
            "asfr_15_19_per_1000": f"{r15:.4f}",
            "share_15_19_pct": f"{sh15:.6f}",
            "births_10_14_k": f"{b10:.4f}",
            "asfr_10_14_per_1000": f"{r10:.4f}",
            "births_10_19_k": f"{b1019:.4f}",
            "share_10_19_pct": f"{sh1019:.6f}",
        })

    lags = [1, 3, 5, 10, 15, 20]
    window_rows = []
    summary_rows = []

    print("=== FOCUS: WORLD (900) 2018-2023 ANNUAL (Primary 15-19, Secondary 10-19) ===")
    for y in range(2018, 2024):
        a = annual[y]
        print(
            f"  {y}: Total={a['tot_b']:.2f}k | 15-19: B={a['b15']:.2f}k, ASFR={a['r15']:.3f}, sh={a['sh15']:.4f}% | "
            f"10-14 ASFR={a['r10']:.3f} | 10-19: B={a['b1019']:.2f}k, sh={a['sh1019']:.4f}%"
        )

    print("\n=== FULL HISTORICAL SCAN (1950-2023): Births-, ASFR-, Share+ ===")
    for L in lags:
        hits15 = []
        hits1019_both = []
        hits1019_r15 = []
        for y0 in years:
            y1 = y0 + L
            if y1 > 2023:
                continue
            a0, a1 = annual[y0], annual[y1]
            db15 = a1["b15"] - a0["b15"]
            dr15 = a1["r15"] - a0["r15"]
            dsh15 = a1["sh15"] - a0["sh15"]
            dbtot = a1["tot_b"] - a0["tot_b"]
            db1019 = a1["b1019"] - a0["b1019"]
            dr10 = a1["r10"] - a0["r10"]
            dsh1019 = a1["sh1019"] - a0["sh1019"]

            is_hit15 = (db15 < 0 and dr15 < 0 and dsh15 > 0)
            is_hit1019_both = (db1019 < 0 and dr10 < 0 and dr15 < 0 and dsh1019 > 0)
            is_hit1019_r15 = (db1019 < 0 and dr15 < 0 and dsh1019 > 0)

            if is_hit15:
                hits15.append((y0, y1, db15, dr15, dsh15, dbtot))
            if is_hit1019_both:
                hits1019_both.append((y0, y1, db1019, dr10, dr15, dsh1019))
            if is_hit1019_r15:
                hits1019_r15.append((y0, y1, db1019, dr10, dr15, dsh1019))

            window_rows.append({
                "lag_years": L,
                "start_year": y0,
                "end_year": y1,
                "d_world_births_k": f"{dbtot:.4f}",
                "d_births_15_19_k": f"{db15:.4f}",
                "d_asfr_15_19": f"{dr15:.4f}",
                "d_share_15_19_pp": f"{dsh15:.6f}",
                "signs_15_19_B_R_S": f"{sign(db15)}{sign(dr15)}{sign(dsh15)}",
                "hit_15_19_minus_minus_plus": "YES" if is_hit15 else "NO",
                "d_births_10_19_k": f"{db1019:.4f}",
                "d_asfr_10_14": f"{dr10:.4f}",
                "d_share_10_19_pp": f"{dsh1019:.6f}",
                "hit_10_19_both_rates_down": "YES" if is_hit1019_both else "NO",
            })

        n_win = 2023 - 1950 + 1 - L
        mx15, st15 = longest_streaks([(h[0], h[1]) for h in hits15])
        mx1019, st1019 = longest_streaks([(h[0], h[1]) for h in hits1019_both])
        first15 = f"{hits15[0][0]}-{hits15[0][1]}" if hits15 else "NONE"
        last15 = f"{hits15[-1][0]}-{hits15[-1][1]}" if hits15 else "NONE"
        st15_str = ";".join(f"{a}->{b}..{c}->{d}({n})" for a, b, c, d, n in st15)
        st1019_str = ";".join(f"{a}->{b}..{c}->{d}({n})" for a, b, c, d, n in st1019)

        summary_rows.append({
            "lag_years": L,
            "n_windows": n_win,
            "hits_15_19": len(hits15),
            "first_15_19": first15,
            "last_15_19": last15,
            "longest_streak_15_19": mx15,
            "longest_streak_15_19_span": st15_str,
            "hits_10_19_both_rates_down": len(hits1019_both),
            "hits_10_19_r15_down": len(hits1019_r15),
            "longest_streak_10_19_both": mx1019,
            "longest_streak_10_19_span": st1019_str,
        })

        print(f"\nLag L={L:2d} ({n_win} windows): 15-19 hits={len(hits15)} | first={first15} | last={last15} | max_streak={mx15} {st15_str}")
        print(f"         10-19 (both ASFR down) hits={len(hits1019_both)} (r15 only={len(hits1019_r15)}) | max_streak={mx1019} {st1019_str}")
        if L in (1, 3, 5) and hits15:
            print(f"         15-19 recent hits (up to last 8):")
            for h in hits15[-8:]:
                print(f"           {h[0]}->{h[1]}: dB15={h[2]:+.2f}k, dR15={h[3]:+.3f}, dSh15={h[4]:+.4f}pp, dTot={h[5]:+.2f}k")
        elif hits15:
            print(f"         15-19 sample hits (first 3 & last 3):")
            for h in hits15[:3] + (hits15[-3:] if len(hits15) > 3 else []):
                print(f"           {h[0]}->{h[1]}: dB15={h[2]:+.2f}k, dR15={h[3]:+.3f}, dSh15={h[4]:+.4f}pp, dTot={h[5]:+.2f}k")

    # Min/max share records for context
    min_sh15 = min(years, key=lambda y: annual[y]["sh15"])
    max_sh15 = max(years, key=lambda y: annual[y]["sh15"])
    min_b15 = min(years, key=lambda y: annual[y]["b15"])
    min_r15 = min(years, key=lambda y: annual[y]["r15"])
    print(f"\n=== 1950-2023 EXTREMES (15-19) ===")
    print(f"  Share min: {min_sh15} ({annual[min_sh15]['sh15']:.4f}%), max: {max_sh15} ({annual[max_sh15]['sh15']:.4f}%)")
    print(f"  Births min: {min_b15} ({annual[min_b15]['b15']:.2f}k), ASFR min: {min_r15} ({annual[min_r15]['r15']:.3f})")
    print(f"  2018->2023 (5y): dB15={annual[2023]['b15']-annual[2018]['b15']:+.2f}k, dR15={annual[2023]['r15']-annual[2018]['r15']:+.3f}, dSh15={annual[2023]['sh15']-annual[2018]['sh15']:+.4f}pp")
    print(f"  2018->2023 (10-19): dB={annual[2023]['b1019']-annual[2018]['b1019']:+.2f}k, dR10={annual[2023]['r10']-annual[2018]['r10']:+.3f}, dSh={annual[2023]['sh1019']-annual[2018]['sh1019']:+.4f}pp")

    write_csv("ratefall_annual.csv", annual_rows)
    write_csv("ratefall_windows.csv", window_rows)
    write_csv("ratefall_summary.csv", summary_rows)
    print(f"\nWrote ratefall_annual.csv ({len(annual_rows)}), ratefall_windows.csv ({len(window_rows)}), ratefall_summary.csv ({len(summary_rows)})")


if __name__ == "__main__":
    main()
