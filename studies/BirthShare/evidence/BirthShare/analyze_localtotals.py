"""Offline standard-library scale sensitivity & two-group symmetric decomposition
for China (id=156) birth weights using WPP2024 (fertility24.csv) and NBS total
birth checkpoints (checkpoints.csv).

NOTE: NBS checkpoints report TOTAL births only and do NOT provide maternal age
breakdowns. All NBS-substituted scenarios are hypothetical hybrid sensitivity
tests, NOT demographic re-estimations.
"""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "fertility24.csv"
CP_PATH = ROOT / "checkpoints.csv"

METRICS = {
    "age_15_19": {15},
    "age_10_19": {10, 15},
}


def load_checkpoints() -> dict[int, float]:
    out = {}
    with CP_PATH.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            out[int(r["year"])] = float(r["china_total_births"]) / 1000.0  # in thousands
    return out


def load_wpp24() -> tuple[dict[int, float], dict[int, float], dict[str, dict[int, float]], dict[str, dict[int, float]]]:
    w_tot = {2018: 0.0, 2023: 0.0}
    c_tot = {2018: 0.0, 2023: 0.0}
    w_num = {m: {2018: 0.0, 2023: 0.0} for m in METRICS}
    c_num = {m: {2018: 0.0, 2023: 0.0} for m in METRICS}

    with DATA_PATH.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            yr = int(r["year"])
            if yr not in (2018, 2023):
                continue
            lid = int(r["id"])
            age = int(r["age"])
            b = float(r["Births"].strip() or 0.0)
            if lid == 900:
                w_tot[yr] += b
                for m, aset in METRICS.items():
                    if age in aset:
                        w_num[m][yr] += b
            elif lid == 156:
                c_tot[yr] += b
                for m, aset in METRICS.items():
                    if age in aset:
                        c_num[m][yr] += b
    return w_tot, c_tot, w_num, c_num


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    nbs = load_checkpoints()
    w_tot, c_tot, w_num, c_num = load_wpp24()

    # Check rest-of-world values
    r_tot = {yr: w_tot[yr] - c_tot[yr] for yr in (2018, 2023)}
    print("=== TOTAL BIRTHS (thousands) ===")
    for yr in (2018, 2023):
        print(
            f"  {yr}: World(900)={w_tot[yr]:.3f} | China_WPP24={c_tot[yr]:.3f} | "
            f"China_NBS={nbs[yr]:.3f} (diff={nbs[yr]-c_tot[yr]:+.3f}) | RoW={r_tot[yr]:.3f}"
        )

    sens_rows = []
    decomp_rows = []

    for mname in METRICS:
        r_num = {yr: w_num[mname][yr] - c_num[mname][yr] for yr in (2018, 2023)}
        p_c = {yr: c_num[mname][yr] / c_tot[yr] for yr in (2018, 2023)}
        p_r = {yr: r_num[yr] / r_tot[yr] for yr in (2018, 2023)}

        def make_scenario(label: str, c_t18: float, c_n18: float, c_t23: float, c_n23: float, hybrid: str, note: str) -> None:
            wt18, wn18 = r_tot[2018] + c_t18, r_num[2018] + c_n18
            wt23, wn23 = r_tot[2023] + c_t23, r_num[2023] + c_n23
            gp18, gp23 = wn18 / wt18, wn23 / wt23
            dg = gp23 - gp18
            sens_rows.append(
                {
                    "metric": mname,
                    "scenario": label,
                    "hypothetical_hybrid": hybrid,
                    "china_2018_births_k": f"{c_t18:.3f}",
                    "china_2023_births_k": f"{c_t23:.3f}",
                    "china_2018_num_k": f"{c_n18:.3f}",
                    "china_2023_num_k": f"{c_n23:.3f}",
                    "world_2018_share": f"{gp18:.8f}",
                    "world_2023_share": f"{gp23:.8f}",
                    "delta_share": f"{dg:+.8f}",
                    "delta_pp": f"{dg * 100:+.4f}",
                    "direction": "up" if dg > 0 else ("down" if dg < 0 else "flat"),
                    "note": note,
                }
            )

        # Baseline
        make_scenario("baseline_wpp2024", c_tot[2018], c_num[mname][2018], c_tot[2023], c_num[mname][2023], "NO", "Pure WPP2024")
        # Fixed WPP2024 age shares, substitute China totals with NBS
        make_scenario("scale_both_nbs", nbs[2018], nbs[2018] * p_c[2018], nbs[2023], nbs[2023] * p_c[2023], "YES", "Both ends NBS total, WPP24 age share fixed")
        make_scenario("scale_2018_only_nbs", nbs[2018], nbs[2018] * p_c[2018], c_tot[2023], c_num[mname][2023], "YES", "Only 2018 NBS total, WPP24 age share fixed")
        make_scenario("scale_2023_only_nbs", c_tot[2018], c_num[mname][2018], nbs[2023], nbs[2023] * p_c[2023], "YES", "Only 2023 NBS total, WPP24 age share fixed")
        # Denominator-only: replace China total births (denom) with NBS, keep WPP2024 age-group birth counts (num) fixed
        make_scenario("denom_only_both_nbs", nbs[2018], c_num[mname][2018], nbs[2023], c_num[mname][2023], "YES", "Both ends NBS denom only, WPP24 num fixed")
        make_scenario("denom_only_2018_nbs", nbs[2018], c_num[mname][2018], c_tot[2023], c_num[mname][2023], "YES", "Only 2018 NBS denom only, WPP24 num fixed")
        make_scenario("denom_only_2023_nbs", c_tot[2018], c_num[mname][2018], nbs[2023], c_num[mname][2023], "YES", "Only 2023 NBS denom only, WPP24 num fixed")

        # Two-group symmetric Kitagawa decomposition (China 156 vs Rest of World 236 regions)
        s_c18 = c_tot[2018] / w_tot[2018]
        s_c23 = c_tot[2023] / w_tot[2023]
        s_r18 = 1.0 - s_c18
        s_r23 = 1.0 - s_c23
        gp18 = w_num[mname][2018] / w_tot[2018]
        gp23 = w_num[mname][2023] / w_tot[2023]
        dg = gp23 - gp18

        eff_c_within = 0.5 * (s_c18 + s_c23) * (p_c[2023] - p_c[2018])
        eff_r_within = 0.5 * (s_r18 + s_r23) * (p_r[2023] - p_r[2018])
        eff_weight = (0.5 * (p_c[2018] + p_c[2023]) - 0.5 * (p_r[2018] + p_r[2023])) * (s_c23 - s_c18)
        recon_err = (eff_c_within + eff_r_within + eff_weight) - dg
        assert abs(recon_err) < 1e-12

        # Check "only China weight shifts" relative to 2018 and 2023 proportions
        only_wt_at_18p = (p_c[2018] - p_r[2018]) * (s_c23 - s_c18)
        only_wt_at_23p = (p_c[2023] - p_r[2023]) * (s_c23 - s_c18)

        # Absolute birth-count changes
        dc_num = c_num[mname][2023] - c_num[mname][2018]
        dr_num = r_num[2023] - r_num[2018]
        dw_num = w_num[mname][2023] - w_num[mname][2018]

        decomp_rows.append(
            {
                "metric": mname,
                "china_w2018": f"{s_c18:.6f}",
                "china_w2023": f"{s_c23:.6f}",
                "delta_china_weight_pp": f"{(s_c23 - s_c18) * 100:+.4f}",
                "china_p2018": f"{p_c[2018]:.6f}",
                "china_p2023": f"{p_c[2023]:.6f}",
                "row_p2018": f"{p_r[2018]:.6f}",
                "row_p2023": f"{p_r[2023]:.6f}",
                "global_delta_pp": f"{dg * 100:+.4f}",
                "china_within_pp": f"{eff_c_within * 100:+.4f}",
                "row_within_pp": f"{eff_r_within * 100:+.4f}",
                "china_weight_shift_pp": f"{eff_weight * 100:+.4f}",
                "only_wt_at_2018p_pp": f"{only_wt_at_18p * 100:+.4f}",
                "only_wt_at_2023p_pp": f"{only_wt_at_23p * 100:+.4f}",
                "recon_err": f"{recon_err:.2e}",
                "delta_china_num_k": f"{dc_num:+.3f}",
                "delta_row_num_k": f"{dr_num:+.3f}",
                "delta_world_num_k": f"{dw_num:+.3f}",
                "delta_china_tot_k": f"{(c_tot[2023] - c_tot[2018]):+.3f}",
                "delta_row_tot_k": f"{(r_tot[2023] - r_tot[2018]):+.3f}",
                "delta_world_tot_k": f"{(w_tot[2023] - w_tot[2018]):+.3f}",
            }
        )

    write_csv(ROOT / "localtotals_sensitivity.csv", sens_rows)
    write_csv(ROOT / "localtotals_two_group_decomp.csv", decomp_rows)

    print("\n=== SCALE SENSITIVITY (HYPOTHETICAL HYBRID, NOT RE-ESTIMATION) ===")
    for r in sens_rows:
        print(f"  {r['metric']:9s} {r['scenario']:20s} | {r['world_2018_share']}->{r['world_2023_share']} | d={r['delta_pp']}pp ({r['direction']})")

    print("\n=== TWO-GROUP SYMMETRIC DECOMPOSITION (China 156 vs Rest of World) ===")
    for r in decomp_rows:
        print(
            f"  {r['metric']:9s} | d={r['global_delta_pp']}pp = C_within({r['china_within_pp']}) + RoW_within({r['row_within_pp']}) + Weight({r['china_weight_shift_pp']}) | err={r['recon_err']}"
        )
        print(
            f"            | C_wt: {r['china_w2018']}->{r['china_w2023']} ({r['delta_china_weight_pp']}pp) | onlyWt@18p={r['only_wt_at_2018p_pp']}pp onlyWt@23p={r['only_wt_at_2023p_pp']}pp"
        )
        print(
            f"            | Abs births (k): dNum W={r['delta_world_num_k']} (C={r['delta_china_num_k']}, RoW={r['delta_row_num_k']}) | dTot W={r['delta_world_tot_k']} (C={r['delta_china_tot_k']}, RoW={r['delta_row_tot_k']})"
        )


if __name__ == "__main__":
    main()
