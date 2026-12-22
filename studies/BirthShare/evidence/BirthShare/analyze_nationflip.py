"""Exact integer-arithmetic audit of single-region and two-region exclusions
on global maternal birth shares (2024 edition: fertility24.csv, 1950-2023).

Primary metric: 15-19 births / all-age births
Secondary metric: 10-19 births / all-age births

All direction comparisons use exact integer cross-multiplication:
  n1/d1 > n0/d0  <=>  n1*d0 - n0*d1 > 0
so zero floating-point rounding enters any flip classification.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from decimal import Decimal
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "fertility24.csv"
LOC_PATH = ROOT / "locations24.csv"

METRICS = {
    "age_15_19": {15},
    "age_10_19": {10, 15},
}
SPANS = [1, 3, 5, 10, 20]


def to_exact_int_unit(s: str, scale: int = 1000) -> int:
    s = s.strip()
    if s == "":
        return 0
    v = Decimal(s) * scale
    iv = int(v)
    if v != iv:
        raise ValueError(f"Non-exact scaling for {s!r} with scale={scale}")
    return iv


def load_locations() -> dict[int, str]:
    loc = {}
    with LOC_PATH.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            loc[int(r["id"])] = r["location"]
    return loc


def load_data() -> tuple[list[int], list[int], dict[tuple[int, int, int], int]]:
    births: dict[tuple[int, int, int], int] = defaultdict(int)
    ids: set[int] = set()
    years: set[int] = set()
    with DATA_PATH.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            yr = int(r["year"])
            if yr > 2023:
                continue
            lid = int(r["id"])
            age = int(r["age"])
            b = to_exact_int_unit(r["Births"], 1000)  # exact single births
            if b < 0:
                raise ValueError(f"Negative births: {r}")
            ids.add(lid)
            years.add(yr)
            births[(lid, yr, age)] += b
    return sorted(ids), sorted(years), births


def sign_exact(n0: int, d0: int, n1: int, d1: int) -> int:
    lhs = n1 * d0
    rhs = n0 * d1
    if lhs > rhs:
        return 1
    if lhs < rhs:
        return -1
    return 0


def compress_years(years: list[int]) -> str:
    if not years:
        return "NONE"
    ys = sorted(years)
    parts = []
    s = e = ys[0]
    for y in ys[1:]:
        if y == e + 1:
            e = y
        else:
            parts.append(f"{s}" if s == e else f"{s}-{e}")
            s = e = y
    parts.append(f"{s}" if s == e else f"{s}-{e}")
    return ", ".join(parts)


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    loc = load_locations()
    ids, years, births = load_data()
    regions = [i for i in ids if i < 900]
    assert [i for i in ids if i >= 900] == [900]
    assert len(regions) == 237
    assert years[0] == 1950 and years[-1] == 2023 and len(years) == 74

    # Exact integer all-age totals per (id, year)
    tot = {(lid, yr): sum(births[(lid, yr, a)] for a in range(10, 55, 5)) for lid in ids for yr in years}
    for yr in years:
        assert tot[(900, yr)] == sum(tot[(r, yr)] for r in regions), f"Mismatch in {yr}"

    span_summary_rows = []
    region_flip_rows = []
    end2023_rows = []
    pair_rows = []

    for mname, age_set in METRICS.items():
        num = {(lid, yr): sum(births[(lid, yr, a)] for a in age_set) for lid in ids for yr in years}
        for yr in years:
            assert num[(900, yr)] == sum(num[(r, yr)] for r in regions)

        # Counters per region: span_key -> [up_to_down, unique_up_to_down, down_to_up, unique_down_to_up]
        span_keys = [str(s) for s in SPANS] + ["all"]
        reg_counts = {
            sk: {r: [0, 0, 0, 0] for r in regions} for sk in span_keys
        }
        tot_intervals = {sk: [0, 0, 0, 0] for sk in span_keys}  # [n_total, n_up, n_down, n_flat]
        unique_156_end2023_up = []
        unique_156_end2023_dn = []

        for i_idx, t0 in enumerate(years):
            for t1 in years[i_idx + 1 :]:
                sp = t1 - t0
                matched_sks = ["all"] + ([str(sp)] if sp in SPANS else [])
                w_n0, w_d0 = num[(900, t0)], tot[(900, t0)]
                w_n1, w_d1 = num[(900, t1)], tot[(900, t1)]
                gs = sign_exact(w_n0, w_d0, w_n1, w_d1)
                for sk in matched_sks:
                    tot_intervals[sk][0] += 1
                    if gs == 1:
                        tot_intervals[sk][1] += 1
                    elif gs == -1:
                        tot_intervals[sk][2] += 1
                    else:
                        tot_intervals[sk][3] += 1

                if gs == 0:
                    continue

                flippers = []
                for r in regions:
                    rn0, rd0 = w_n0 - num[(r, t0)], w_d0 - tot[(r, t0)]
                    rn1, rd1 = w_n1 - num[(r, t1)], w_d1 - tot[(r, t1)]
                    rs = sign_exact(rn0, rd0, rn1, rd1)
                    if rs == -gs:
                        flippers.append(r)

                is_unique = len(flippers) == 1
                for r in flippers:
                    for sk in matched_sks:
                        if gs == 1:
                            reg_counts[sk][r][0] += 1
                            if is_unique:
                                reg_counts[sk][r][1] += 1
                        else:
                            reg_counts[sk][r][2] += 1
                            if is_unique:
                                reg_counts[sk][r][3] += 1

                if t1 == 2023:
                    rn0, rd0 = w_n0 - num[(156, t0)], w_d0 - tot[(156, t0)]
                    rn1, rd1 = w_n1 - num[(156, t1)], w_d1 - tot[(156, t1)]
                    w_p0, w_p1 = w_n0 / w_d0, w_n1 / w_d1
                    r_p0, r_p1 = rn0 / rd0, rn1 / rd1
                    s156 = sign_exact(rn0, rd0, rn1, rd1)
                    is_156_flip = s156 == -gs
                    is_156_uniq = is_156_flip and len(flippers) == 1 and flippers[0] == 156
                    if is_156_uniq and gs == 1:
                        unique_156_end2023_up.append(t0)
                    if is_156_uniq and gs == -1:
                        unique_156_end2023_dn.append(t0)
                    end2023_rows.append(
                        {
                            "metric": mname,
                            "start_year": t0,
                            "end_year": 2023,
                            "world_births_t0": w_d0,
                            "world_births_2023": w_d1,
                            "world_share_t0": f"{w_p0:.8f}",
                            "world_share_2023": f"{w_p1:.8f}",
                            "world_delta": f"{(w_p1 - w_p0):+.8f}",
                            "world_dir": "up" if gs == 1 else "down",
                            "ex156_share_t0": f"{r_p0:.8f}",
                            "ex156_share_2023": f"{r_p1:.8f}",
                            "ex156_delta": f"{(r_p1 - r_p0):+.8f}",
                            "ex156_dir": "up" if s156 == 1 else ("down" if s156 == -1 else "flat"),
                            "flip_156": "YES" if is_156_flip else "NO",
                            "unique_156": "YES" if is_156_uniq else "NO",
                            "all_flip_count": len(flippers),
                            "all_flip_ids": ";".join(str(x) for x in flippers),
                        }
                    )

        # Build span summary & top region flip rows
        for sk in span_keys:
            nt, nu, nd, nf = tot_intervals[sk]
            any_u2d = sum(1 for r in regions if reg_counts[sk][r][0] > 0)
            any_d2u = sum(1 for r in regions if reg_counts[sk][r][2] > 0)
            c156 = reg_counts[sk][156]
            span_summary_rows.append(
                {
                    "metric": mname,
                    "span": sk,
                    "total_intervals": nt,
                    "world_up": nu,
                    "world_down": nd,
                    "world_flat": nf,
                    "regions_with_u2d_flip": any_u2d,
                    "regions_with_d2u_flip": any_d2u,
                    "china156_u2d": c156[0],
                    "china156_u2d_unique": c156[1],
                    "china156_d2u": c156[2],
                    "china156_d2u_unique": c156[3],
                }
            )
            for r in regions:
                c = reg_counts[sk][r]
                if any(c):
                    region_flip_rows.append(
                        {
                            "metric": mname,
                            "span": sk,
                            "region_id": r,
                            "location": loc.get(r, str(r)),
                            "u2d_flips": c[0],
                            "u2d_unique": c[1],
                            "d2u_flips": c[2],
                            "d2u_unique": c[3],
                        }
                    )

        # Exhaustive 2-region exclusions for 2018-2023
        t0, t1 = 2018, 2023
        w_n0, w_d0 = num[(900, t0)], tot[(900, t0)]
        w_n1, w_d1 = num[(900, t1)], tot[(900, t1)]
        gs = sign_exact(w_n0, w_d0, w_n1, w_d1)
        assert gs == 1
        total_pairs = 0
        flip_pairs_all = 0
        flip_pairs_with_156 = 0
        flip_pairs_no_156 = []
        for a, b in combinations(regions, 2):
            total_pairs += 1
            rn0 = w_n0 - num[(a, t0)] - num[(b, t0)]
            rd0 = w_d0 - tot[(a, t0)] - tot[(b, t0)]
            rn1 = w_n1 - num[(a, t1)] - num[(b, t1)]
            rd1 = w_d1 - tot[(a, t1)] - tot[(b, t1)]
            ps = sign_exact(rn0, rd0, rn1, rd1)
            if ps == -1:
                flip_pairs_all += 1
                if a == 156 or b == 156:
                    flip_pairs_with_156 += 1
                else:
                    delta_p = (rn1 / rd1) - (rn0 / rd0)
                    flip_pairs_no_156.append((delta_p, a, b))
        flip_pairs_no_156.sort()
        for dp, a, b in flip_pairs_no_156:
            pair_rows.append(
                {
                    "metric": mname,
                    "start_year": 2018,
                    "end_year": 2023,
                    "id_a": a,
                    "loc_a": loc.get(a, str(a)),
                    "id_b": b,
                    "loc_b": loc.get(b, str(b)),
                    "ex_pair_delta": f"{dp:+.8f}",
                }
            )

        print(f"\n=== {mname} (EXACT INTEGER CHECK) ===")
        print(f"  2023-ending unique 156 up->down start years: {compress_years(unique_156_end2023_up)} (n={len(unique_156_end2023_up)})")
        print(f"  2023-ending unique 156 down->up start years: {compress_years(unique_156_end2023_dn)} (n={len(unique_156_end2023_dn)})")
        print(f"  Span summary:")
        for r in [x for x in span_summary_rows if x["metric"] == mname]:
            print(f"    span={r['span']:3s}: tot={r['total_intervals']:4d} (up={r['world_up']:4d} dn={r['world_down']:4d}) | u2d_regs={r['regions_with_u2d_flip']:3d} d2u_regs={r['regions_with_d2u_flip']:3d} | 156 u2d={r['china156_u2d']}(uniq={r['china156_u2d_unique']}) d2u={r['china156_d2u']}(uniq={r['china156_d2u_unique']})")
        print(f"  2018-2023 exhaustive pairs ({total_pairs}): flip_all={flip_pairs_all}, with_156={flip_pairs_with_156}, WITHOUT_156={len(flip_pairs_no_156)}")
        if flip_pairs_no_156:
            print("    Top 5 without-156 flips:", [(a, loc.get(a), b, loc.get(b), f"{dp:+.6f}") for dp, a, b in flip_pairs_no_156[:5]])

    write_csv(ROOT / "nationflip_summary_by_span.csv", span_summary_rows)
    write_csv(ROOT / "nationflip_region_flips.csv", region_flip_rows)
    write_csv(ROOT / "nationflip_end2023_156.csv", end2023_rows)
    write_csv(ROOT / "nationflip_2018_2023_pairs_no156.csv", pair_rows)


if __name__ == "__main__":
    main()
