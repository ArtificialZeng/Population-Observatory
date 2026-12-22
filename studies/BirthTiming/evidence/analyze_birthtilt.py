"""Offline standard-library analysis of historical birth-weighted maternal age
and 30+ birth share decomposition (1950-2023) using fertility.csv.

Strictly excludes aggregate row id=900 from regional sums after verifying that
the 237 non-aggregate regions (id < 900) sum exactly to id=900.
No forecasting years beyond 2023 exist or are used.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

BASE_YEARS = [1950, 1990, 2000, 2010, 2015]
ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "fertility.csv"


def load_data() -> tuple[
    list[int],
    list[int],
    list[int],
    dict[tuple[int, int, int], float],
    dict[str, int],
]:
    births: dict[tuple[int, int, int], float] = defaultdict(float)
    ids: set[int] = set()
    years: set[int] = set()
    ages: set[int] = set()
    stats = {
        "total_rows": 0,
        "empty_births": 0,
        "empty_asfr": 0,
        "neg_births": 0,
        "zero_births_rows": 0,
        "forecast_rows_dropped": 0,
    }

    with DATA_PATH.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            stats["total_rows"] += 1
            yr = int(r["year"])
            if yr > 2023:
                stats["forecast_rows_dropped"] += 1
                continue
            lid = int(r["id"])
            age = int(r["age"])
            bs = r["Births"].strip()
            af = r["ASFR"].strip()
            if bs == "":
                stats["empty_births"] += 1
                b = 0.0
            else:
                b = float(bs)
                if b < 0:
                    raise ValueError(f"Negative births encountered: {r}")
                if b == 0:
                    stats["zero_births_rows"] += 1
            if af == "":
                stats["empty_asfr"] += 1
            ids.add(lid)
            years.add(yr)
            ages.add(age)
            births[(lid, yr, age)] = b

    return sorted(ids), sorted(years), sorted(ages), births, stats


def region_metrics(
    births: dict[tuple[int, int, int], float],
    lid: int,
    yr: int,
    ages: list[int],
) -> tuple[float, float | None, float | None]:
    total = sum(births[(lid, yr, a)] for a in ages)
    if total == 0.0:
        return 0.0, None, None
    mean_age = sum(births[(lid, yr, a)] * (a + 2.5) for a in ages) / total
    share_30p = sum(births[(lid, yr, a)] for a in ages if a >= 30) / total
    return total, mean_age, share_30p


def decompose(
    regions: list[int],
    births: dict[tuple[int, int, int], float],
    ages: list[int],
    t0: int,
    t1: int,
    metric: str,
) -> dict[str, float | int | str]:
    # Precompute totals and metrics for t0 and t1
    b0 = {}
    b1 = {}
    m0 = {}
    m1 = {}
    tot0 = 0.0
    tot1 = 0.0
    for r in regions:
        t_b0, ma0, sp0 = region_metrics(births, r, t0, ages)
        t_b1, ma1, sp1 = region_metrics(births, r, t1, ages)
        b0[r] = t_b0
        b1[r] = t_b1
        tot0 += t_b0
        tot1 += t_b1
        m0[r] = ma0 if metric == "mean_age" else sp0
        m1[r] = ma1 if metric == "mean_age" else sp1

    val0 = sum((b0[r] / tot0) * m0[r] for r in regions if b0[r] > 0.0 and m0[r] is not None)
    val1 = sum((b1[r] / tot1) * m1[r] for r in regions if b1[r] > 0.0 and m1[r] is not None)
    delta = val1 - val0

    within = 0.0
    share_eff = 0.0
    entry_exit = 0.0
    n_both = 0
    n_up = 0
    n_down = 0
    n_flat = 0
    n_zero_both = 0
    n_zero_one = 0

    for r in regions:
        s0 = b0[r] / tot0
        s1 = b1[r] / tot1
        v0 = m0[r]
        v1 = m1[r]
        if v0 is None and v1 is None:
            n_zero_both += 1
            continue
        if v0 is None and v1 is not None:
            n_zero_one += 1
            # Exact accounting: entering region contributes s1 * v1 to share/entry-exit effect
            entry_exit += s1 * v1
            continue
        if v0 is not None and v1 is None:
            n_zero_one += 1
            # Exact accounting: exiting region contributes -s0 * v0 to share/entry-exit effect
            entry_exit -= s0 * v0
            continue
        assert v0 is not None and v1 is not None
        n_both += 1
        d_m = v1 - v0
        if d_m > 1e-12:
            n_up += 1
        elif d_m < -1e-12:
            n_down += 1
        else:
            n_flat += 1
        within += 0.5 * (s0 + s1) * d_m
        share_eff += 0.5 * (v0 + v1) * (s1 - s0)

    total_share = share_eff + entry_exit
    recon_err = (within + total_share) - delta
    opp_comp = (within * total_share < 0.0) and (abs(within) > 1e-9) and (abs(total_share) > 1e-9)

    if n_up > n_down:
        maj_dir = "up"
    elif n_down > n_up:
        maj_dir = "down"
    else:
        maj_dir = "tie"

    glob_dir = "up" if delta > 1e-12 else ("down" if delta < -1e-12 else "flat")
    glob_vs_maj_opp = (maj_dir in ("up", "down")) and (glob_dir in ("up", "down")) and (maj_dir != glob_dir)

    return {
        "base_year": t0,
        "year": t1,
        "metric": metric,
        "val_base": val0,
        "val_year": val1,
        "delta_total": delta,
        "within_effect": within,
        "share_effect": total_share,
        "zero_birth_entry_exit_effect": entry_exit,
        "recon_error": recon_err,
        "opposite_components": "YES" if opp_comp else "NO",
        "n_regions_valid_both": n_both,
        "n_zero_both": n_zero_both,
        "n_zero_one": n_zero_one,
        "n_regions_up": n_up,
        "n_regions_down": n_down,
        "n_regions_flat": n_flat,
        "global_dir": glob_dir,
        "majority_region_dir": maj_dir,
        "global_vs_majority_opposite": "YES" if glob_vs_maj_opp else "NO",
    }


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    ids, years, ages, births, stats = load_data()
    agg_ids = [i for i in ids if i >= 900]
    regions = [i for i in ids if i < 900]
    assert agg_ids == [900], f"Unexpected aggregate IDs: {agg_ids}"
    assert years[0] == 1950 and years[-1] == 2023 and len(years) == 74
    assert stats["forecast_rows_dropped"] == 0

    # 1. Annual global series & reconciliation check
    annual_rows = []
    max_rel_diff = 0.0
    for yr in years:
        w_tot, w_ma, w_sp = region_metrics(births, 900, yr, ages)
        r_tot = sum(births[(r, yr, a)] for r in regions for a in ages)
        rel_diff = abs(w_tot - r_tot) / w_tot if w_tot else 0.0
        if rel_diff > max_rel_diff:
            max_rel_diff = rel_diff
        annual_rows.append(
            {
                "year": yr,
                "world_900_births_k": f"{w_tot:.3f}",
                "sum_237_regions_births_k": f"{r_tot:.3f}",
                "rel_diff": f"{rel_diff:.2e}",
                "mean_age_midpoint": f"{w_ma:.6f}",
                "share_30plus": f"{w_sp:.6f}",
            }
        )
    write_csv(ROOT / "birthtilt_annual_global.csv", annual_rows)

    # 2. Symmetric decomposition across all base years and comparison years
    decomp_rows = []
    for metric in ("mean_age", "share_30plus"):
        for t0 in BASE_YEARS:
            for t1 in years:
                if t1 <= t0:
                    continue
                res = decompose(regions, births, ages, t0, t1, metric)
                assert abs(float(res["recon_error"])) < 1e-12, f"Recon error: {res}"
                fmt = {
                    k: (f"{v:.8f}" if isinstance(v, float) else v)
                    for k, v in res.items()
                }
                decomp_rows.append(fmt)
    write_csv(ROOT / "birthtilt_decomp_summary.csv", decomp_rows)

    # 3. Collect strongest counterexamples (both opposite components and global vs majority)
    opp_comp_rows = [r for r in decomp_rows if r["opposite_components"] == "YES"]
    opp_maj_rows = [r for r in decomp_rows if r["global_vs_majority_opposite"] == "YES"]

    counterexamples = []
    for metric in ("mean_age", "share_30plus"):
        # Rank opposite components by min(|within|, |share|)
        sub_c = [r for r in opp_comp_rows if r["metric"] == metric]
        sub_c.sort(
            key=lambda r: min(abs(float(r["within_effect"])), abs(float(r["share_effect"]))),
            reverse=True,
        )
        for r in sub_c[:10]:
            counterexamples.append({"counterexample_type": "opposite_within_vs_share", **r})
        # Rank global vs majority opposite by |delta_total|
        sub_m = [r for r in opp_maj_rows if r["metric"] == metric]
        sub_m.sort(key=lambda r: abs(float(r["delta_total"])), reverse=True)
        for r in sub_m[:10]:
            counterexamples.append({"counterexample_type": "global_vs_majority_opposite", **r})
    write_csv(ROOT / "birthtilt_counterexamples.csv", counterexamples)

    # 4. Leave-one-large-region-out stress tests on top 10 regions by total 1950-2023 births
    reg_totals = sorted(
        ((sum(births[(r, yr, a)] for yr in years for a in ages), r) for r in regions),
        reverse=True,
    )
    top10_regions = [r for _, r in reg_totals[:10]]

    # Target pairs: all 5 base years -> 2023, plus top counterexample pair per metric (if not already included)
    target_pairs = [(t0, 2023) for t0 in BASE_YEARS]
    for metric in ("mean_age", "share_30plus"):
        sub_m = [r for r in opp_maj_rows if r["metric"] == metric]
        sub_m.sort(key=lambda r: abs(float(r["delta_total"])), reverse=True)
        if sub_m:
            pair = (int(sub_m[0]["base_year"]), int(sub_m[0]["year"]))
            if pair not in target_pairs:
                target_pairs.append(pair)
        sub_c = [r for r in opp_comp_rows if r["metric"] == metric]
        sub_c.sort(
            key=lambda r: min(abs(float(r["within_effect"])), abs(float(r["share_effect"]))),
            reverse=True,
        )
        if sub_c:
            pair = (int(sub_c[0]["base_year"]), int(sub_c[0]["year"]))
            if pair not in target_pairs:
                target_pairs.append(pair)

    stress_rows = []
    for metric in ("mean_age", "share_30plus"):
        for t0, t1 in target_pairs:
            full = decompose(regions, births, ages, t0, t1, metric)
            stress_rows.append(
                {
                    "metric": metric,
                    "base_year": t0,
                    "year": t1,
                    "dropped_id": "NONE",
                    "delta_total": f"{float(full['delta_total']):.8f}",
                    "within_effect": f"{float(full['within_effect']):.8f}",
                    "share_effect": f"{float(full['share_effect']):.8f}",
                    "opposite_components": full["opposite_components"],
                    "global_vs_majority_opposite": full["global_vs_majority_opposite"],
                    "n_regions_up": full["n_regions_up"],
                    "n_regions_down": full["n_regions_down"],
                }
            )
            for drop_id in top10_regions:
                sub = [r for r in regions if r != drop_id]
                res = decompose(sub, births, ages, t0, t1, metric)
                stress_rows.append(
                    {
                        "metric": metric,
                        "base_year": t0,
                        "year": t1,
                        "dropped_id": str(drop_id),
                        "delta_total": f"{float(res['delta_total']):.8f}",
                        "within_effect": f"{float(res['within_effect']):.8f}",
                        "share_effect": f"{float(res['share_effect']):.8f}",
                        "opposite_components": res["opposite_components"],
                        "global_vs_majority_opposite": res["global_vs_majority_opposite"],
                        "n_regions_up": res["n_regions_up"],
                        "n_regions_down": res["n_regions_down"],
                    }
                )
    write_csv(ROOT / "birthtilt_stress_tests.csv", stress_rows)

    # Print compact console summary
    print("=== DATA AUDIT ===")
    print(f"Rows: {stats['total_rows']}, Years: {years[0]}-{years[-1]} ({len(years)}), Ages: {ages}")
    print(f"Aggregate excluded: {agg_ids}, Regions used: {len(regions)}")
    print(f"Empty Births: {stats['empty_births']}, Empty ASFR: {stats['empty_asfr']}, Zero-birth rows: {stats['zero_births_rows']}")
    print(f"Max rel diff World(900) vs sum(237 regions): {max_rel_diff:.2e}")
    print(f"Top 10 regions (by 1950-2023 total births): {top10_regions}")
    print(f"\n=== DECOMPOSITION COUNTS ({len(decomp_rows)} total rows) ===")
    for metric in ("mean_age", "share_30plus"):
        sub = [r for r in decomp_rows if r["metric"] == metric]
        oc = sum(1 for r in sub if r["opposite_components"] == "YES")
        om = sum(1 for r in sub if r["global_vs_majority_opposite"] == "YES")
        print(f"  {metric}: total={len(sub)}, opposite_components={oc}, global_vs_majority_opposite={om}")


if __name__ == "__main__":
    main()
