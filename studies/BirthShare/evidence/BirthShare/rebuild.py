"""Offline standard-library rebuild and verification script for BirthShare.

Reruns all analysis, certificate, verification, and HTML build scripts offline
using only the Python 3 standard library, verifies all generated tables and
key metrics, and writes checks.csv.
"""
from pathlib import Path
from hashlib import sha256
import csv
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

REQUIRED_INPUTS = [
    "fertility22.csv",
    "fertility24.csv",
    "locations22.csv",
    "locations24.csv",
    "checkpoints.csv",
    "sources.csv",
    "weightbounds_witness.csv",
    "historycert_witnesses.csv",
]

EXPECTED_OUTPUTS = [
    "regioncert_leaves.csv",
    "regioncert_summary.csv",
    "regioncert_witness_check.csv",
    "historycase_leaves_2016.csv",
    "historycase_leaves_2017.csv",
    "historycase_witness_check.csv",
    "historycase_3y_pooled.csv",
    "agevintages_annual_long.csv",
    "agevintages_summary.csv",
    "agevintages_windows.csv",
    "birthshare_summary.csv",
    "BirthShare.html",
    "cohortmatrix_45bands.csv",
    "cohortmatrix_9ages.csv",
    "cohortmatrix_summary.csv",
    "denombreak_regions_top.csv",
    "denombreak_summary.csv",
    "localtotals_sensitivity.csv",
    "localtotals_two_group_decomp.csv",
    "nationflip_end2023_156.csv",
    "nationflip_region_flips.csv",
    "nationflip_summary_by_span.csv",
    "peakshift_long.csv",
    "peakshift_summary.csv",
    "peakshift_windows.csv",
    "ratefall_annual.csv",
    "ratefall_summary.csv",
    "ratefall_windows.csv",
    "worldweight_region_counterfactuals.csv",
    "worldweight_summary.csv",
]


def file_sha256(path: Path) -> str:
    h = sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def count_csv_rows(path: Path) -> int:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header is None:
            return -1
        return sum(1 for _ in reader)


def run_script(script_path: Path) -> tuple[bool, str]:
    proc = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    ok = proc.returncode == 0
    if ok:
        last_line = (proc.stdout.strip().splitlines() or ["ok"])[-1]
        detail = "exit=0"
    else:
        err_line = (proc.stderr.strip().splitlines() or proc.stdout.strip().splitlines() or ["failed"])[-1]
        detail = f"exit={proc.returncode} err={err_line[:120]}"
    return ok, detail


def verify_key_values() -> list[tuple[str, str, str, str]]:
    checks = []

    # 1. checkpoints.csv
    cp = {}
    with (ROOT / "checkpoints.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            cp[r["year"]] = int(r["china_total_births"])
    cp_ok = cp.get("2018") == 15230000 and cp.get("2023") == 9020000
    checks.append(("value", "checkpoints.csv", "PASS" if cp_ok else "FAIL", f"2018={cp.get('2018')} 2023={cp.get('2023')} persons"))

    # 2. birthshare_summary.csv
    bs_rows = list(csv.DictReader((ROOT / "birthshare_summary.csv").open("r", encoding="utf-8-sig", newline="")))
    bs_map = {(r["vintage"], r["start_year"], r["end_year"], r["excluded_region"]): r for r in bs_rows}
    w24 = bs_map.get(("WPP2024", "2018", "2023", "NONE"), {})
    ex156 = bs_map.get(("WPP2024", "2018", "2023", "156"), {})
    c2015 = bs_map.get(("WPP2024", "2015", "2023", "NONE"), {})
    c2022 = bs_map.get(("WPP2024", "2022", "2023", "NONE"), {})
    bs_ok = (
        w24.get("d_share_15_19_pp") == "0.2442"
        and ex156.get("d_share_15_19_pp") == "-0.0924"
        and c2015.get("d_share_15_19_pp") == "-0.1737"
        and c2022.get("d_births_15_19_k") == "61.97"
    )
    checks.append((
        "value",
        "birthshare_summary.csv",
        "PASS" if bs_ok else "FAIL",
        f"2018-23={w24.get('d_share_15_19_pp')}pp ex156={ex156.get('d_share_15_19_pp')}pp 2015-23={c2015.get('d_share_15_19_pp')}pp 2022-23_births={c2022.get('d_births_15_19_k')}k",
    ))

    # 3. agevintages_summary.csv
    av_rows = {r["metric"]: r for r in csv.DictReader((ROOT / "agevintages_summary.csv").open("r", encoding="utf-8-sig", newline=""))}
    tot = av_rows.get("total_windows_1950_2021", {})
    av_ok = tot.get("wpp2022") == "2556" and tot.get("wpp2024") == "2556" and tot.get("both_agree") == "2556"
    checks.append(("value", "agevintages_summary.csv", "PASS" if av_ok else "FAIL", f"common_windows={tot.get('both_agree')}"))

    # 4. worldweight_summary.csv recon_err
    ww_rows = list(csv.DictReader((ROOT / "worldweight_summary.csv").open("r", encoding="utf-8-sig", newline="")))
    ww_ok = len(ww_rows) == 2 and all(abs(float(r["recon_err"])) < 1e-12 for r in ww_rows)
    checks.append(("value", "worldweight_summary.csv", "PASS" if ww_ok else "FAIL", f"rows={len(ww_rows)} max_abs_recon_err={max(abs(float(r['recon_err'])) for r in ww_rows):.2e}"))

    # 5. denombreak_summary.csv
    db_rows = list(csv.DictReader((ROOT / "denombreak_summary.csv").open("r", encoding="utf-8-sig", newline="")))
    db_1519_18 = next((r for r in db_rows if r["age_group"] == "age_15_19" and r["interval"] == "2018-2023"), {})
    db_ok = db_1519_18.get("r156_end_share_status") == "VALID" and db_1519_18.get("r156_start_share_status") == "VALID"
    checks.append(("value", "denombreak_summary.csv", "PASS" if db_ok else "FAIL", f"Tstar_end={db_1519_18.get('r156_end_share_Tstar')}k Tstar_start={db_1519_18.get('r156_start_share_Tstar')}k"))

    # 6. localtotals_sensitivity.csv (12 hybrid scenarios + 2 baselines)
    lt_rows = list(csv.DictReader((ROOT / "localtotals_sensitivity.csv").open("r", encoding="utf-8-sig", newline="")))
    n_hyb = sum(1 for r in lt_rows if r["hypothetical_hybrid"] == "YES")
    n_base = sum(1 for r in lt_rows if r["hypothetical_hybrid"] == "NO")
    lt_ok = len(lt_rows) == 14 and n_hyb == 12 and n_base == 2 and all(r["direction"] == "up" for r in lt_rows)
    checks.append(("value", "localtotals_sensitivity.csv", "PASS" if lt_ok else "FAIL", f"rows={len(lt_rows)} hybrids={n_hyb} baselines={n_base} all_up=True"))

    # 7. historycase_3y_pooled.csv
    hc_rows = list(csv.DictReader((ROOT / "historycase_3y_pooled.csv").open("r", encoding="utf-8-sig", newline="")))
    hc_ok = len(hc_rows) == 3 and all(r["n_flippers"] == "1" and r["flippers"].startswith("156(") for r in hc_rows)
    checks.append(("value", "historycase_3y_pooled.csv", "PASS" if hc_ok else "FAIL", f"rows={len(hc_rows)} only_156_flips={hc_ok}"))

    return checks


def main() -> int:
    rows: list[tuple[str, str, str, str]] = []

    # Check required inputs
    for name in REQUIRED_INPUTS:
        p = ROOT / name
        if p.is_file() and p.stat().st_size > 0:
            rows.append(("input", name, "PASS", f"bytes={p.stat().st_size} sha256={file_sha256(p)[:12]}"))
        else:
            rows.append(("input", name, "FAIL", "missing_or_empty"))

    if any(r[2] == "FAIL" for r in rows):
        write_checks(rows)
        print("Missing required input files. See checks.csv.")
        return 1

    # Snapshot pre-existing output hashes for reproducibility comparison
    before_hashes = {}
    for name in EXPECTED_OUTPUTS:
        p = ROOT / name
        if p.is_file():
            before_hashes[name] = file_sha256(p)

    # Run all analyze_*.py, build/test, and certificate scripts
    analyze_scripts = [ROOT / ('analyze_'+k+'.py') for k in 'agevintages cohortmatrix denombreak localtotals nationflip peakshift ratefall worldweight'.split()]
    scripts = analyze_scripts + [
        ROOT / "build_birthshare.py",
        ROOT / "test_birthshare.py",
        ROOT / "prove_regioncert.py",
        ROOT / "verify_regioncert.py",
        ROOT / "build_historycase.py",
        ROOT / "verify_historycase.py",
        ROOT / "verify.py",
    ]
    for sp in scripts:
        ok, detail = run_script(sp)
        rows.append(("script", sp.name, "PASS" if ok else "FAIL", detail))

    # Verify outputs exist, row counts, and hash stability vs pre-run copy
    for name in EXPECTED_OUTPUTS:
        p = ROOT / name
        if not p.is_file() or p.stat().st_size == 0:
            rows.append(("output", name, "FAIL", "missing_or_empty"))
            continue
        after_h = file_sha256(p)
        if name in before_hashes:
            match = "identical" if after_h == before_hashes[name] else "changed"
        else:
            match = "fresh"
        if p.suffix == ".csv":
            nrows = count_csv_rows(p)
            ok = nrows > 0
            detail = f"rows={nrows} bytes={p.stat().st_size} {match}"
        else:
            ok = p.stat().st_size > 0
            detail = f"bytes={p.stat().st_size} {match}"
        rows.append(("output", name, "PASS" if ok and match != "changed" else "FAIL", detail))

    # Verify key analytical values
    rows.extend(verify_key_values())

    write_checks(rows)
    n_pass = sum(1 for r in rows if r[2] == "PASS")
    n_fail = sum(1 for r in rows if r[2] == "FAIL")
    print(f"checks.csv written: {n_pass} PASS, {n_fail} FAIL")
    return 0 if n_fail == 0 else 1


def write_checks(rows: list[tuple[str, str, str, str]]) -> None:
    out = ROOT / "checks.csv"
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["category", "item", "status", "detail"])
        w.writerows(rows)


if __name__ == "__main__":
    raise SystemExit(main())
