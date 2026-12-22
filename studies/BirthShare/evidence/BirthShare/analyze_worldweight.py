"""Offline standard-library recomputation of 2018->2023 global birth share
changes for maternal ages 15-19 (primary) and 10-19 (secondary), with exact
symmetric decomposition, fixed-weight checks, leave-one-region-out, and
single-region counterfactual swaps (both 2023->2018 and 2018->2023).

Descriptive accounting only; no causal claims.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "fertility24.csv"

METRICS = {
    "age_15_19": {15},
    "age_10_19": {10, 15},
}


def load_data() -> tuple[list[int], list[int], dict[tuple[int, int, int], float]]:
    births: dict[tuple[int, int, int], float] = defaultdict(float)
    ids: set[int] = set()
    ages: set[int] = set()
    with DATA_PATH.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            yr = int(r["year"])
            if yr not in (2018, 2023):
                continue
            lid = int(r["id"])
            age = int(r["age"])
            bs = r["Births"].strip()
            b = 0.0 if bs == "" else float(bs)
            if b < 0:
                raise ValueError(f"Negative births: {r}")
            ids.add(lid)
            ages.add(age)
            births[(lid, yr, age)] = b
    return sorted(ids), sorted(ages), births


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    ids, ages, births = load_data()
    regions = [i for i in ids if i < 900]
    assert [i for i in ids if i >= 900] == [900]
    assert len(regions) == 237

    # Zero-birth check in 2018 and 2023
    zero_regs = []
    for r in regions:
        b18 = sum(births[(r, 2018, a)] for a in ages)
        b23 = sum(births[(r, 2023, a)] for a in ages)
        if b18 == 0.0 or b23 == 0.0:
            zero_regs.append((r, b18, b23))

    summary_rows = []
    cf_rows = []

    for mname, age_set in METRICS.items():
        # Totals and numerators for 2018 and 2023
        b18 = {r: sum(births[(r, 2018, a)] for a in ages) for r in regions}
        b23 = {r: sum(births[(r, 2023, a)] for a in ages) for r in regions}
        n18 = {r: sum(births[(r, 2018, a)] for a in age_set) for r in regions}
        n23 = {r: sum(births[(r, 2023, a)] for a in age_set) for r in regions}

        W18_900 = sum(births[(900, 2018, a)] for a in ages)
        W23_900 = sum(births[(900, 2023, a)] for a in ages)
        N18_900 = sum(births[(900, 2018, a)] for a in age_set)
        N23_900 = sum(births[(900, 2023, a)] for a in age_set)

        W18 = sum(b18.values())
        W23 = sum(b23.values())
        N18 = sum(n18.values())
        N23 = sum(n23.values())

        assert abs(W18 - W18_900) / W18_900 < 1e-14
        assert abs(W23 - W23_900) / W23_900 < 1e-14
        assert abs(N18 - N18_900) / N18_900 < 1e-14
        assert abs(N23 - N23_900) / N23_900 < 1e-14

        P18 = N18 / W18
        P23 = N23 / W23
        delta = P23 - P18

        # Regional shares & proportions (None when total births == 0)
        p18 = {r: (n18[r] / b18[r] if b18[r] > 0 else None) for r in regions}
        p23 = {r: (n23[r] / b23[r] if b23[r] > 0 else None) for r in regions}

        # Symmetric Kitagawa decomposition
        within = 0.0
        share = 0.0
        # Fixed-weight evaluations (skipping zero-birth regions with explicit note)
        fix18_val = 0.0
        fix18_wsum = 0.0
        fix23_val = 0.0
        fix23_wsum = 0.0
        for r in regions:
            s18 = b18[r] / W18
            s23 = b23[r] / W23
            v18, v23 = p18[r], p23[r]
            if v18 is None and v23 is None:
                continue
            if v18 is None and v23 is not None:
                share += s23 * v23
                continue
            if v18 is not None and v23 is None:
                share -= s18 * v18
                continue
            assert v18 is not None and v23 is not None
            within += 0.5 * (s18 + s23) * (v23 - v18)
            share += 0.5 * (v18 + v23) * (s23 - s18)
            fix18_val += s18 * v23
            fix18_wsum += s18
            fix23_val += s23 * v18
            fix23_wsum += s23

        fix18_share = fix18_val / fix18_wsum
        fix23_share = fix23_val / fix23_wsum
        recon_err = (within + share) - delta
        assert abs(recon_err) < 1e-12

        summary_rows.append(
            {
                "metric": mname,
                "W_2018_k": f"{W18:.3f}",
                "W_2023_k": f"{W23:.3f}",
                "N_2018_k": f"{N18:.3f}",
                "N_2023_k": f"{N23:.3f}",
                "global_2018": f"{P18:.8f}",
                "global_2023": f"{P23:.8f}",
                "delta_2023_minus_2018": f"{delta:+.8f}",
                "kitagawa_within": f"{within:+.8f}",
                "kitagawa_share": f"{share:+.8f}",
                "recon_err": f"{recon_err:.2e}",
                "fixed_w2018_with_p2023": f"{fix18_share:.8f}",
                "fixed_w2018_delta_vs_2018": f"{(fix18_share - P18):+.8f}",
                "fixed_w2023_with_p2018": f"{fix23_share:.8f}",
                "fixed_w2023_delta_2023_minus_cf": f"{(P23 - fix23_share):+.8f}",
                "zero_birth_regions": ";".join(f"{r}({a:.3f},{b:.3f})" for r, a, b in zero_regs) or "NONE",
            }
        )

        # Single-region leave-one-out + 3 backward counterfactuals + 3 forward counterfactuals
        flips = {
            "loo": [],
            "b23_all_to_18": [],
            "b23_tot_to_18_keep_p23": [],
            "b23_p_to_18_keep_tot23": [],
            "f18_all_to_23": [],
            "f18_tot_to_23_keep_p18": [],
            "f18_p_to_23_keep_tot18": [],
        }
        for r in regions:
            # Leave-one-region-out
            loo_p18 = (N18 - n18[r]) / (W18 - b18[r])
            loo_p23 = (N23 - n23[r]) / (W23 - b23[r])
            loo_d = loo_p23 - loo_p18

            # Backward (from 2023, swap r back to 2018; compare resulting global vs actual 2018)
            cf_b_all = (N23 - n23[r] + n18[r]) / (W23 - b23[r] + b18[r])
            d_b_all = cf_b_all - P18

            # Fix r's total births to 2018, keep r's 2023 age share
            nr_b_tot = b18[r] * p23[r] if (b18[r] > 0 and p23[r] is not None) else 0.0
            cf_b_tot = (N23 - n23[r] + nr_b_tot) / (W23 - b23[r] + b18[r])
            d_b_tot = cf_b_tot - P18

            # Fix r's age share to 2018, keep r's 2023 total births
            nr_b_p = b23[r] * p18[r] if (b23[r] > 0 and p18[r] is not None) else 0.0
            cf_b_p = (N23 - n23[r] + nr_b_p) / W23
            d_b_p = cf_b_p - P18

            # Forward (from 2018, swap r forward to 2023; compare resulting global vs actual 2018)
            cf_f_all = (N18 - n18[r] + n23[r]) / (W18 - b18[r] + b23[r])
            d_f_all = cf_f_all - P18

            nr_f_tot = b23[r] * p18[r] if (b23[r] > 0 and p18[r] is not None) else 0.0
            cf_f_tot = (N18 - n18[r] + nr_f_tot) / (W18 - b18[r] + b23[r])
            d_f_tot = cf_f_tot - P18

            nr_f_p = b18[r] * p23[r] if (b18[r] > 0 and p23[r] is not None) else 0.0
            cf_f_p = (N18 - n18[r] + nr_f_p) / W18
            d_f_p = cf_f_p - P18

            # Actual delta > 0 for both 15-19 and 10-19; check sign flip (<= 0 when global > 0)
            if delta > 0:
                if loo_d <= 0:
                    flips["loo"].append((r, loo_d))
                if d_b_all <= 0:
                    flips["b23_all_to_18"].append((r, d_b_all))
                if d_b_tot <= 0:
                    flips["b23_tot_to_18_keep_p23"].append((r, d_b_tot))
                if d_b_p <= 0:
                    flips["b23_p_to_18_keep_tot23"].append((r, d_b_p))
                # For forward swaps from 2018: check if swapping r forward gives OPPOSITE sign to actual global delta (< 0)
                if d_f_all < 0:
                    flips["f18_all_to_23"].append((r, d_f_all))
                if d_f_tot < 0:
                    flips["f18_tot_to_23_keep_p18"].append((r, d_f_tot))
                if d_f_p < 0:
                    flips["f18_p_to_23_keep_tot18"].append((r, d_f_p))

            cf_rows.append(
                {
                    "metric": mname,
                    "region_id": r,
                    "b2018_k": f"{b18[r]:.3f}",
                    "b2023_k": f"{b23[r]:.3f}",
                    "p2018": "" if p18[r] is None else f"{p18[r]:.8f}",
                    "p2023": "" if p23[r] is None else f"{p23[r]:.8f}",
                    "loo_delta": f"{loo_d:+.8f}",
                    "b23_all_to_18_delta": f"{d_b_all:+.8f}",
                    "b23_tot_to_18_delta": f"{d_b_tot:+.8f}",
                    "b23_p_to_18_delta": f"{d_b_p:+.8f}",
                    "f18_all_to_23_delta": f"{d_f_all:+.8f}",
                    "f18_tot_to_23_delta": f"{d_f_tot:+.8f}",
                    "f18_p_to_23_delta": f"{d_f_p:+.8f}",
                }
            )

        print(f"\n=== {mname} (2018->2023) ===")
        print(f"  Global: {P18:.8f} -> {P23:.8f} (delta={delta:+.8f})")
        print(f"  Kitagawa: within={within:+.8f}, share={share:+.8f}, err={recon_err:.2e}")
        print(f"  Fixed 2018 weights w/ 2023 p: {fix18_share:.8f} (delta vs 2018 = {fix18_share - P18:+.8f})")
        print(f"  Fixed 2023 weights w/ 2018 p: {fix23_share:.8f} (2023 minus cf = {P23 - fix23_share:+.8f})")
        for k, v in flips.items():
            v_sorted = sorted(v, key=lambda x: x[1])
            print(f"  Flip [{k}]: count={len(v_sorted)} -> {[(rid, f'{dv:+.6f}') for rid, dv in v_sorted[:8]]}")

    write_csv(ROOT / "worldweight_summary.csv", summary_rows)
    write_csv(ROOT / "worldweight_region_counterfactuals.csv", cf_rows)
    print(f"\nZero-birth regions in 2018 or 2023: {zero_regs}")


if __name__ == "__main__":
    main()
