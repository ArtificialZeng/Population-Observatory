# BirthShare: Global Adolescent Birth Share Evidence Package

Read this guide in [简体中文](README.zh-CN.md).

This standalone offline package documents an arithmetic decomposition of global births to women aged 15–19 using preprocessed United Nations fertility series. Every script uses only the Python 3 standard library, runs fully offline without package installation, and makes no network requests unless optional upstream archive verification is explicitly invoked.

## Data Sources and Attribution

- **Primary demographic estimates**: **UN DESA Population Division, World Population Prospects 2024 & 2022** (Medium variant modeled historical estimates, `1950–2023` in WPP 2024 and `1950–2021` in WPP 2022). Official portal: [UN World Population Prospects](https://population.un.org/wpp/); indicator definition: [SDG 3.7.2 Metadata](https://unstats.un.org/sdgs/metadata/files/Metadata-03-07-02.pdf).
- **Supplementary sensitivity checkpoints**: National Bureau of Statistics of China (NBS) annual total birth releases used strictly for denominator-scale sensitivity checks on region `156` (China): [NBS 2018 annual release (15.23 million)](https://www.stats.gov.cn/sj/zxfb/202302/t20230203_1900202.html) and [NBS 2023 statistical communiqué (9.02 million)](https://www.stats.gov.cn/english/PressRelease/202402/t20240228_1947918.html).
- **Methodological boundary**: WPP historical series are modeled demographic estimates rather than raw civil-registration counts or forecasts. Every finding in this package is a descriptive arithmetic identity on aggregate estimates — never a causal claim, policy evaluation, or individual-level inference.

## Units and Conventions

Keep the five numeric scales distinct across tables:

- **Persons**: Exact headcounts in `checkpoints.csv` (`15230000` in 2018; `9020000` in 2023) and integer-scaled (`×1000`) exact cross-multiplication checks.
- **Thousands of births (`k` / `_k`)**: Native UN WPP birth unit in `fertility22.csv`, `fertility24.csv`, `birthshare_summary.csv`, `denombreak_summary.csv`, `localtotals_sensitivity.csv`, `localtotals_two_group_decomp.csv`, and `worldweight_summary.csv`.
- **Percent (`%`)**: Birth share on the `0–100` scale (`100 × age_group_births / all_age_births`). When an area has zero total births at an endpoint (such as Holy See `336` in most years), its local share is undefined and displayed as missing (`—`) in `BirthShare.html`.
- **Percentage points (`pp`)**: Arithmetic difference between two percentages.
- **Proportions (`0–1`)**: Raw unscaled shares in `worldweight_summary.csv` and `localtotals_sensitivity.csv`.
- **ASFR**: Births per `1,000` women in the same 5-year age band (never summed across multi-band intervals without population weights).

## Core Finding and Baseline Sensitivity

**Exploratory window note**: Selecting `2018–2023` is an **exploratory baseline choice** that illustrates how global denominator shifts can move a global share opposite to local rates and counts.

1. **Exploratory `2018–2023` window (WPP 2024, World `900`, mothers aged 15–19)**:
   - Global 15–19 ASFR fell from `41.974` to `39.005` per 1,000 women (`-2.969`).
   - Global 15–19 births fell from `12,564.26k` to `12,150.75k` (`-413,513` persons, `-3.29%`).
   - Global all-age births fell faster, from `140,332.66k` to `132,110.23k` (`-8,222,430` persons, `-5.86%`).
   - Consequently, the global 15–19 share of all births rose from `8.9532%` to `9.1974%` (`+0.2442 pp`).
   - In Kitagawa decomposition (`worldweight_summary.csv`), within-region rate/share changes pulled the global share down (`-0.3636 pp`), while cross-region birth-weight shifts pushed it up (`+0.6078 pp`, reconstruction error `< 1e-17`).
2. **Single-area & multi-area exclusion fragility (`regioncert` & `historycase` integration)**:
   - Removing each of the `237` non-World areas one at a time over `2018–2023`, **only China (`156`)** flips the global change negative (`9.7951%` to `9.7027%`, `-0.0924 pp`), as China's share of global births fell from `10.94%` to `6.74%` while its local 15–19 share (`2.10%` to `2.20%`) stayed well below the world average.
   - Keeping China (`156`), an exact 186-leaf adaptive integer certificate (`prove_regioncert.py`, verified by `verify_regioncert.py`) proves no subset of `13` or fewer areas can reverse the `2018–2023` rise, while an explicit `14`-area witness (`weightbounds_witness.csv`) barely crosses zero at **`-0.000502 pp`** (`k* = 14`).
   - **Start-year sensitivity (`historycase`)**: Keeping China (`156`), `2017–2023` (`+0.2924 pp` globally; `-0.1928 pp` ex-China) also requires at least **`k* = 14`** removals (122-leaf exact proof; witness `-0.004415 pp`), whereas `2016–2023` (`+0.2124 pp` globally; `-0.2596 pp` ex-China) drops to **`k* = 8`** removals (128-leaf exact proof; witness `-0.005538 pp`).
   - **Adjacent 3-year pooled sensitivity (`historycase_3y_pooled.csv`)**: Pooling adjacent 3-year blocks ending in `2021` (`2016–18 → 2019–21`, `+0.0697 pp`), `2022` (`2017–19 → 2020–22`, `+0.1471 pp`), and `2023` (`2018–20 → 2021–23`, `+0.1556 pp`) yields global increases in all three cases, yet **every one of them flips negative when removing China (`156`) alone** (`-0.1755 pp`, `-0.1327 pp`, `-0.0730 pp`), and no other single area flips any of the three.

## Counterexamples, Communiqué Correction, and Revision Limits

- **Single-year start counterexample (`2015–2023`)**: Starting in `2015` reverses the global 15–19 share change to **`-0.1737 pp`** (`9.3711%` to `9.1974%`).
- **Adjacent 5-year pooled counterexample (`2014–2018 → 2019–2023`)**: Pooling 5-year birth totals also reverses the direction to **`-0.1619 pp`** (`peakshift_windows.csv`).
- **Historical rank & 2022–2023 count uptick**: Across `1950–2023` (`74` years in WPP 2024), the global 15–19 share reached its historical low in `2017` (`8.9050%`); `2023` (`9.1974%`) is the **8th-lowest year on record** (higher than only `2016–2022`, lower than `66` historical years). Also, absolute 15–19 births ticked up from `12,088,784` in `2022` to `12,150,750` in `2023` (`+61,966` persons), so counts did not fall every single year.
- **Correction on NBS communiqué sensitivity counts**: Earlier draft notes referred loosely to "14 hybrid scenarios." In fact, `localtotals_sensitivity.csv` contains `14` rows total across two age definitions (`age_15_19` and `age_10_19`): **`2` pure WPP 2024 baselines** (`hypothetical_hybrid=NO`, 1 per age group) plus **`12` hypothetical NBS hybrid scenarios** (`hypothetical_hybrid=YES`, 6 per age group substituting NBS 2018 and/or 2023 totals with either scaled age shares or fixed WPP numerators). All `12` hybrid rows and `2` baselines remain positive (`+0.2278` to `+0.2380 pp` for `age_15_19`).
- **Vintage revision sensitivity (`WPP 2022` vs `WPP 2024`)**: Across all `2,556` common windows in `1950–2021` (`agevintages_summary.csv`), `82` windows show rate-down/births-down/share-up in WPP 2022 versus `97` in WPP 2024 (`68` in both). Small boundary margins (such as `-0.0005 pp` for the 14-area witness) are sensitive to future WPP revisions.

## File Inventory: Raw Inputs, Supplementary Tables, Scripts, and Derived Outputs

### 1. Preprocessed Raw Inputs & Supplementary Reference Tables (`8` files)
- `fertility24.csv`, `locations24.csv`: WPP 2024 Medium-variant 5-year age-group births (`k`) and ASFR (`1950–2023`, World `900` + `237` areas).
- `fertility22.csv`, `locations22.csv`: WPP 2022 Medium-variant 5-year age-group births (`k`) and ASFR (`1950–2021`, World `900` + `236` areas).
- `sources.csv`: Upstream UN WPP 2024 and OWID-archived WPP 2022 archive URLs and SHA-256 digests.
- `checkpoints.csv`: Supplementary NBS China total birth headcounts for `2018` (`15,230,000`) and `2023` (`9,020,000`) with official communiqué URLs.
- `weightbounds_witness.csv`: Supplementary `14`-area greedy witness order for `2018–2023` keeping China (`156`).
- `historycert_witnesses.csv`: Supplementary greedy witness sequences for `2016–2023` (`8` areas), `2017–2023` (`14` areas), `2019–2023` (`20` areas), and `2020–2023` (`14` areas) keeping China (`156`).

### 2. Executable Scripts (`17` Python 3 stdlib scripts)
- `rebuild.py`: Master offline runner executing all analysis, HTML build, test, certificate, and verification scripts, writing `checks.csv`.
- `build_birthshare.py`: Builds standalone bilingual `BirthShare.html` (English default, `#zh` / toggle for Simplified Chinese, 14-step removal slider, WPP 2022/2024 & region selectors, missing `—` for zero-birth endpoints) and `birthshare_summary.csv`.
- `test_birthshare.py`: Automated verification suite checking `BirthShare.html` offline integrity, bilingual strings, embedded JSON math, zero-birth handling, and `birthshare_summary.csv`.
- `prove_regioncert.py`, `verify_regioncert.py`: Generates and independently verifies the 186-leaf exact integer certificate proving `k* = 14` (`|S| <= 13` impossible) for `2018–2023` keeping `156`.
- `build_historycase.py`, `verify_historycase.py`: Generates and independently verifies the exact integer certificates for `2016–2023` (`k* = 8`, `128` leaves) and `2017–2023` (`k* = 14`, `122` leaves) keeping `156`, plus leave-one-out checks on adjacent 3-year pooled windows ending `2021`, `2022`, and `2023`.
- `analyze_worldweight.py`: Kitagawa within-region vs weight-shift decomposition and 237-area counterfactuals (`2018–2023`, ages 15–19 & 10–19).
- `analyze_localtotals.py`: Two-group (China vs Rest of World) decomposition and the `12` NBS hybrid scenarios + `2` WPP baselines.
- `analyze_denombreak.py`: Accounting break-even total birth thresholds `T*` for China (`156`) and top comparison areas across four intervals (`2015/2017/2018/2019–2023`).
- `analyze_nationflip.py`: Multi-span single-area and exhaustive pair exclusion audits ending in `2023`.
- `analyze_cohortmatrix.py`: All `9` five-year maternal age bands and `45` contiguous merged age bands (summing births without summing ASFR) across `2018–2023`, `2015–2023`, and rolling 5-year windows.
- `analyze_peakshift.py`: Full `1950–2023` historical ranks, troughs/peaks, all base-year comparisons, and 3-year/5-year pooled checks for World, ex-`156`, ex-`356`, and ex-both (`15–19`, `10–19`, `20–24`).
- `analyze_ratefall.py`: WPP 2024 historical scan across window lengths for rate-down, births-down, share-up occurrences.
- `analyze_agevintages.py`: Full `2,556`-window concordance audit between WPP 2022 and WPP 2024 (`1950–2021`).
- `verify.py`: Independent end-to-end big-integer and rational-arithmetic cross-check across published CSV tables and the `2018–2023` 186-leaf certificate.
- `source_check.py`: Optional online utility (`python3 source_check.py --fetch`, not run during offline builds) to verify upstream archives against `sources.csv`.

### 3. Derived Report, Tables, and Integrity Manifest
- `BirthShare.html`: Standalone offline bilingual interactive report.
- `28` derived CSV tables: `birthshare_summary.csv`, `regioncert_leaves.csv`, `regioncert_summary.csv`, `regioncert_witness_check.csv`, `historycase_leaves_2016.csv`, `historycase_leaves_2017.csv`, `historycase_witness_check.csv`, `historycase_3y_pooled.csv`, `worldweight_summary.csv`, `worldweight_region_counterfactuals.csv`, `localtotals_sensitivity.csv`, `localtotals_two_group_decomp.csv`, `denombreak_summary.csv`, `denombreak_regions_top.csv`, `nationflip_summary_by_span.csv`, `nationflip_region_flips.csv`, `nationflip_end2023_156.csv`, `cohortmatrix_summary.csv`, `cohortmatrix_9ages.csv`, `cohortmatrix_45bands.csv`, `peakshift_summary.csv`, `peakshift_windows.csv`, `peakshift_long.csv`, `ratefall_summary.csv`, `ratefall_windows.csv`, `ratefall_annual.csv`, `agevintages_summary.csv`, `agevintages_windows.csv`, `agevintages_annual_long.csv` (29 CSV outputs including `birthshare_summary.csv`), plus `checks.csv` generated by `rebuild.py`.
- `SHA256SUMS` (inside `BirthShare/` in `BirthShare-evidence.zip`): Exact SHA-256 digests of every packaged file.

## Offline Verification & Rebuild

Unpack `BirthShare-evidence.zip`, enter `BirthShare/`, and run:

```bash
shasum -a 256 -c SHA256SUMS
python3 rebuild.py
```

`python3 rebuild.py` executes the full offline pipeline using only the Python 3 standard library and confirms `60 PASS, 0 FAIL` in `checks.csv`.
