#!/usr/bin/env python3
"""Pure Python stdlib verification suite for BirthShare.html & birthshare_summary.csv."""

import csv
import json
import re
from pathlib import Path


def main():
    html_path = Path("BirthShare.html")
    assert html_path.exists(), "BirthShare.html missing"
    html = html_path.read_text(encoding="utf-8")

    # 1. Check required offline markers, bilingual support, presets, URLs, accessibility, and revised copy
    for token in [
        'lang="en"',
        'location.hash === "#zh"',
        'btn-lang',
        'btn-v24',
        'btn-v22',
        'sel-start',
        'sel-end',
        'sel-excl',
        'pre-2015-2023',
        'pre-2018-2023',
        'pre-2018-2021',
        'btn-zoom',
        'btn-full',
        'btn-alert-2015',
        'svg-share',
        'svg-index',
        'role="img"',
        'tabindex="0"',
        'https://population.un.org/wpp/',
        'https://unstats.un.org/sdgs/metadata/files/Metadata-03-07-02.pdf',
        '15–19',
        '10–19',
        '母亲15–19岁',
        '413,513',
        '12,088,784',
        '12,150,750',
        '10.94%',
        '6.74%',
        'Intl.DisplayNames',
        'baseline-card',
        'k* = 8',
        'k* = 14',
        '2016–18 → 2019–21',
        '2018–20 → 2021–23',
        '2014–18 → 2019–23',
        '12 hypothetical hybrid scenarios',
        '12 个混合情景',
        'https://www.stats.gov.cn/sj/zxfb/202302/t20230203_1900202.html',
        'https://www.stats.gov.cn/english/PressRelease/202402/t20240228_1947918.html',
        'remove-step',
        'rows[8][1]="—"',
    ]:
        assert token in html, f"Missing required token in BirthShare.html: {token}"

    # Ensure NONE option is removed from region selector
    assert '<option value="NONE">' not in html, "NONE option should be removed from #sel-excl"

    # Ensure Chinese I18N section has no untranslated All-age or ASFR labels
    m_zh = re.search(r'\n  zh:\s*\{(.*?)\n  \}\n\};', html, re.S)
    assert m_zh, "Could not locate zh I18N block"
    zh_block = m_zh.group(1)
    assert "All-age" not in zh_block, "Untranslated 'All-age' found in zh block"
    assert "ASFR" not in zh_block, "Untranslated 'ASFR' found in zh block"

    # 2. Extract embedded JSON and cross-check key values
    m = re.search(r"const DATA = (\{.*?\});\nconst LORO_FLIPS_2018_2023 =", html, re.S)
    assert m, "Could not extract embedded DATA JSON"
    data = json.loads(m.group(1))
    assert data["v24"]["years"][0] == 1950 and data["v24"]["years"][-1] == 2023
    assert data["v22"]["years"][0] == 1950 and data["v22"]["years"][-1] == 2021
    assert "900" in data["v24"]["regions"] and "156" in data["v24"]["regions"]
    assert len(data["v24"]["regions"]) == 238
    assert len(data["v22"]["regions"]) == 237

    # 3. Verify WPP2024 2018->2023 exact integer person diff & leave-one-region-out: ONLY 156 flips <= 0
    v24 = data["v24"]
    w = v24["regions"]["900"]
    i18, i23 = 2018 - 1950, 2023 - 1950
    w_dsh = 100 * w["b15"][i23] / w["bt"][i23] - 100 * w["b15"][i18] / w["bt"][i18]
    assert w_dsh > 0, f"Expected World 2018->2023 share up, got {w_dsh}"
    db15_persons = round((w["b15"][i23] - w["b15"][i18]) * 1000)
    assert db15_persons == -413513, f"Expected -413513 persons, got {db15_persons}"

    flips = []
    for lid, r in v24["regions"].items():
        if lid == "900":
            continue
        dsh = (
            100 * (w["b15"][i23] - r["b15"][i23]) / (w["bt"][i23] - r["bt"][i23])
            - 100 * (w["b15"][i18] - r["b15"][i18]) / (w["bt"][i18] - r["bt"][i18])
        )
        if dsh <= 0:
            flips.append(lid)
    assert flips == ["156"], f"Expected only ['156'] to flip, got {flips}"

    # 4. Verify 2022->2023 rebound & 2015->2023 negative share
    i15, i22 = 2015 - 1950, 2022 - 1950
    assert w["b15"][i23] > w["b15"][i22], "Expected 2022->2023 15-19 births rebound"
    assert round((w["b15"][i23] - w["b15"][i22]) * 1000) == 61966
    dsh_15_23 = 100 * w["b15"][i23] / w["bt"][i23] - 100 * w["b15"][i15] / w["bt"][i15]
    assert dsh_15_23 < 0, f"Expected 2015->2023 World share down, got {dsh_15_23}"

    # 5. Verify no external <script src= or <link href= dependencies
    assert not re.search(r'<script[^>]+src=', html, re.I), "External script detected"
    assert not re.search(r'<link[^>]+href=', html, re.I), "External link detected"

    # 6. Verify birthshare_summary.csv exists & has 10 rows with expected schema
    with open("birthshare_summary.csv", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        srows = list(reader)
        cols = reader.fieldnames
    assert len(srows) == 10, f"Expected 10 summary rows, got {len(srows)}"
    assert cols[0] == "vintage" and cols[-1] == "loro_2018_2023_flip_regions"

    # 7. Ensure build_birthshare.py does not read parent dirs
    bcode = Path("build_birthshare.py").read_text(encoding="utf-8")
    assert "../" not in bcode, "Parent directory reference found in build_birthshare.py"

    print("ALL TESTS PASSED")
    print(f"  World 2018->2023 d_share = {w_dsh:+.4f} pp, d_births = {db15_persons:,} persons")
    print(f"  Only flipping region (237 checked): {flips}")
    print(f"  World 2015->2023 d_share = {dsh_15_23:+.4f} pp")
    print(f"  2022->2023 15-19 births: {round(w['b15'][i22]*1000):,} -> {round(w['b15'][i23]*1000):,} persons")


if __name__ == "__main__":
    main()
