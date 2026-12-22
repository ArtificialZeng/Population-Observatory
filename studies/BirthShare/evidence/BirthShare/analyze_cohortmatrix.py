#!/usr/bin/env python3
"""Deterministic offline analysis for cohortmatrix.

Dataset: fertility24.csv + locations24.csv (2024 edition).
Age groups (9): 10, 15, 20, 25, 30, 35, 40, 45, 50 (10-14 through 50-54).
Primary window: 2018-2023.
Controls: 2015-2023 and recent 5-year windows (2014-2019, 2015-2020, 2016-2021, 2017-2022).
45 contiguous age bands: all (i, j) with 0 <= i <= j < 9 (Births summed; ASFR NOT summed!).
Leave-one-out over all 237 non-world regions: reports every region whose removal
strictly flips the sign of the global share change.
"""
import csv
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent
FERT_PATH = BASE / "fertility24.csv"
LOC_PATH = BASE / "locations24.csv"
AGES = ["10", "15", "20", "25", "30", "35", "40", "45", "50"]
AGE_LABELS = {a: f"{int(a)}-{int(a)+4}" for a in AGES}
WINDOWS = [
    (2018, 2023),
    (2015, 2023),
    (2014, 2019),
    (2015, 2020),
    (2016, 2021),
    (2017, 2022),
]
NEEDED_YEARS = {2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023}


def sign(x, eps=1e-12):
    if x > eps:
        return 1
    if x < -eps:
        return -1
    return 0


def load_locations():
    locs = {}
    with LOC_PATH.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            locs[row["id"]] = row["location"]
    return locs


def load_data():
    # births[id][year][age], asfr_world[year][age], tot[id][year]
    births = defaultdict(lambda: defaultdict(dict))
    tot = defaultdict(lambda: defaultdict(float))
    asfr_w = defaultdict(dict)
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
            births[lid][yr][age] = b
            tot[lid][yr] += b
            if lid == "900":
                asfr_w[yr][age] = float(row["ASFR"])
    return births, tot, asfr_w, dups


def band_share(births, tot, lid, yr, band_ages):
    return 100.0 * sum(births[lid][yr][a] for a in band_ages) / tot[lid][yr]


def band_share_excl(births, tot, ex_id, yr, band_ages):
    num = sum(births["900"][yr][a] - births[ex_id][yr][a] for a in band_ages)
    den = tot["900"][yr] - tot[ex_id][yr]
    return 100.0 * num / den


def main():
    locs = load_locations()
    births, tot, asfr_w, dups = load_data()
    other_ids = sorted(i for i in locs.keys() if i != "900")
    print(f"DUPLICATES={dups} N_NON_WORLD={len(other_ids)}")

    # Verify sum check at 2018 & 2023
    for y in [2018, 2023]:
        diff = sum(tot[i][y] for i in other_ids) - tot["900"][y]
        print(f"SUM_CHECK_{y}: diff={diff:.6f}")

    rows_9 = []
    rows_45 = []
    summary_rows = []

    for t0, t1 in WINDOWS:
        wlabel = f"{t0}-{t1}"
        print(f"\n=== WINDOW: {wlabel} ===")
        n_flip_9 = 0
        for a in AGES:
            b0, b1 = births["900"][t0][a], births["900"][t1][a]
            db = b1 - b0
            as0, as1 = asfr_w[t0][a], asfr_w[t1][a]
            das = as1 - as0
            s0 = 100.0 * b0 / tot["900"][t0]
            s1 = 100.0 * b1 / tot["900"][t1]
            ds = s1 - s0
            sgn_ds = sign(ds)
            ds_e156 = band_share_excl(births, tot, "156", t1, [a]) - band_share_excl(births, tot, "156", t0, [a])
            ds_e356 = band_share_excl(births, tot, "356", t1, [a]) - band_share_excl(births, tot, "356", t0, [a])

            flippers = []
            for oid in other_ids:
                ds_o = band_share_excl(births, tot, oid, t1, [a]) - band_share_excl(births, tot, oid, t0, [a])
                if sign(ds_o) * sgn_ds < 0:
                    flippers.append((oid, locs[oid], ds_o))
            if flippers:
                n_flip_9 += 1

            flip_str = ";".join(f"{oid}({loc}):{d:+.4f}" for oid, loc, d in flippers)
            rows_9.append({
                "window": wlabel,
                "age_band": AGE_LABELS[a],
                "delta_births": f"{db:.3f}",
                "delta_asfr": f"{das:.3f}",
                "share_t0_pct": f"{s0:.6f}",
                "share_t1_pct": f"{s1:.6f}",
                "delta_share_pp": f"{ds:.6f}",
                "opp_births_vs_share": "YES" if sign(db) * sgn_ds < 0 else "NO",
                "excl156_delta_pp": f"{ds_e156:.6f}",
                "excl356_delta_pp": f"{ds_e356:.6f}",
                "n_flippers": len(flippers),
                "flippers": flip_str,
            })
            if wlabel == "2018-2023" or flippers:
                print(
                    f"  {AGE_LABELS[a]:5s} dB={db:+10.1f} dASFR={das:+7.2f} "
                    f"dS={ds:+.4f}pp e156={ds_e156:+.4f} e356={ds_e356:+.4f} "
                    f"flips={len(flippers)} {flip_str}"
                )

        # 45 contiguous age bands (Births summed, ASFR NOT summed)
        n_opp_45 = 0
        n_flip_45 = 0
        n_flip_156_45 = 0
        n_flip_356_45 = 0
        for i in range(len(AGES)):
            for j in range(i, len(AGES)):
                band = AGES[i : j + 1]
                blabel = f"{int(band[0])}-{int(band[-1])+4}"
                b0 = sum(births["900"][t0][a] for a in band)
                b1 = sum(births["900"][t1][a] for a in band)
                db = b1 - b0
                s0 = 100.0 * b0 / tot["900"][t0]
                s1 = 100.0 * b1 / tot["900"][t1]
                ds = s1 - s0
                sgn_ds = sign(ds)
                opp = sign(db) * sgn_ds < 0
                if opp:
                    n_opp_45 += 1

                ds_e156 = band_share_excl(births, tot, "156", t1, band) - band_share_excl(births, tot, "156", t0, band)
                ds_e356 = band_share_excl(births, tot, "356", t1, band) - band_share_excl(births, tot, "356", t0, band)
                flippers = []
                for oid in other_ids:
                    ds_o = band_share_excl(births, tot, oid, t1, band) - band_share_excl(births, tot, oid, t0, band)
                    if sign(ds_o) * sgn_ds < 0:
                        flippers.append((oid, locs[oid], ds_o))
                if flippers:
                    n_flip_45 += 1
                    fids = {x[0] for x in flippers}
                    if "156" in fids:
                        n_flip_156_45 += 1
                    if "356" in fids:
                        n_flip_356_45 += 1

                if wlabel == "2018-2023":
                    rows_45.append({
                        "window": wlabel,
                        "age_band": blabel,
                        "n_groups": len(band),
                        "delta_births": f"{db:.3f}",
                        "share_t0_pct": f"{s0:.6f}",
                        "share_t1_pct": f"{s1:.6f}",
                        "delta_share_pp": f"{ds:.6f}",
                        "opp_births_vs_share": "YES" if opp else "NO",
                        "excl156_delta_pp": f"{ds_e156:.6f}",
                        "excl356_delta_pp": f"{ds_e356:.6f}",
                        "n_flippers": len(flippers),
                        "flippers": ";".join(f"{oid}({loc}):{d:+.4f}" for oid, loc, d in flippers),
                    })

        summary_rows.append({
            "window": wlabel,
            "n_9ages_flipped": n_flip_9,
            "n_45bands_opp_births_vs_share": n_opp_45,
            "n_45bands_flipped_any": n_flip_45,
            "n_45bands_flipped_by_156": n_flip_156_45,
            "n_45bands_flipped_by_356": n_flip_356_45,
        })
        print(
            f"  [45-BANDS] opp_B_vs_S={n_opp_45}/45 | flipped_any={n_flip_45}/45 "
            f"(by_156={n_flip_156_45}, by_356={n_flip_356_45})"
        )

    def write_csv(name, rows):
        path = BASE / name
        with path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(f"WROTE: {path} ({len(rows)} rows)")

    write_csv("cohortmatrix_9ages.csv", rows_9)
    write_csv("cohortmatrix_45bands.csv", rows_45)
    write_csv("cohortmatrix_summary.csv", summary_rows)


if __name__ == "__main__":
    main()
