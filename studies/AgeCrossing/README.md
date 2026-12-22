# Did annual deaths at ages 90+ overtake deaths under five?

[中文版](README.zh-CN.md) · [Interactive report](AgeCrossing.html) · [Yearly evidence](comparison.csv) · [237 geographic tests](locations_test.csv)

**Yes in the UN’s 2024 population estimates, with an important qualification.** Annual deaths worldwide at ages 90 and over first exceeded deaths before age five in 2021 in the 1950–2023 series. The gap stayed positive in 2022 and 2023. Switching just the child estimate to a different UN release reverses the sign in 2022.

These are exploratory calculations from published estimates. The comparison concerns absolute annual counts across unequal age ranges. It cannot establish an individual risk, an exact date for a demographic transition or a cause.

## How close are the estimates?

| Year | Ages 90+ | Under five | Difference | Under five, UN IGME | Difference with IGME |
|---|---:|---:|---:|---:|---:|
| 2019 | 4,491,104 | 5,466,807 | −975,703 | 5,434,923 | −943,819 |
| 2020 | 5,072,377 | 5,240,419 | −168,042 | 5,260,398 | −188,021 |
| 2021 | 5,290,298 | 5,106,789 | +183,509 | 5,229,575 | +60,723 |
| 2022 | 5,188,545 | 5,054,944 | +133,601 | 5,222,371 | −33,826 |
| 2023 | 5,193,088 | 4,825,286 | +367,802 | 4,985,215 | +207,873 |

The first two counts come from [World Population Prospects 2024](https://population.un.org/wpp/). We sum single ages 0–4 and 90–99 plus the open group 100+. The published world total, under-five and infant death counts in the separate indicators table agree exactly across 74 years. These tables belong to one statistical system.

[UN IGME](https://data.unicef.org/resources/dataset/under-five-mortality-data/) is the UN Inter-agency Group for Child Mortality Estimation. We compare [a UNICEF data snapshot](https://sdmx.data.unicef.org/ws/public/sdmxapi/rest/data/UNICEF,CME,1.0/WORLD.CME_TMY0T4._T?format=csv) through 2024 only where years overlap the historical WPP data. Its [90% uncertainty intervals](https://data.unicef.org/wp-content/uploads/2026/05/UNIGME-Child-Mortality-Report-2025.pdf) for under-five deaths include the WPP 90+ point estimate in all three years from 2021. These intervals describe one side of the comparison. Inputs can overlap. The mixed comparison is a sensitivity test.

## Four ways to challenge the headline

* **Age cut.** Exclude people aged 100 and over. The remaining 90–99 group first exceeds under-fives in 2023 by 124,442 in WPP, but falls 35,487 short with IGME. For two equal ten-year bands, 90–99 never surpasses 0–9. Ages 91+ never surpass under-fives. [Counts by sex and age](counts.csv) and [alternative age cutoffs](threshold.csv).
* **Sex.** The female comparison first turns positive in 2017. The male comparison stays negative through 2023. Independently rounded sex totals can differ slightly from the combined series.
* **Geography.** In 2023, 140 of 237 countries or areas have positive gaps and 94 have negative gaps. Three tie at published precision. Subtracting China alone leaves −710,727 worldwide. Subtracting Japan alone leaves −114,894, and subtracting the US alone leaves −97,167. No other single omission changes the sign. The area sums differ from the published world counts by +9 at 90+ and −35 under five. The [annual audit](balance.csv) keeps the World row separate.
* **Population.** From 2010 to 2023, deaths at ages 90+ grew from 2.96 million to 5.19 million. Midyear population at those ages grew faster, from 12.51 million to 23.30 million. Annual deaths per 1,000 midyear residents fell in each of 90–94, 95–99 and 100+. Each ratio rose when 2019 replaces 2010 as the start. [The ratios](rates.csv) are descriptive. [The decomposition](changes.csv) splits the change in each cell into population change times the average endpoint ratio, and ratio change times average endpoint population. Those contributions are added across cells. They do not establish causation.

## Reproduce without a network connection

Use the Python 3.10+ standard library in the extracted directory. The calculations regenerate all derived CSV files and the bilingual HTML. The report works in a modern browser.

```sh
python3 places.py
python3 series.py
python3 verify.py
python3 check_extra.py
python3 render.py
```

[Source links and original SHA-256 hashes](sources.csv) identify the frozen inputs. The WPP extract converts thousands to persons. Ages are completed years. No WPP projection years enter the analysis. Small-area zeros can reflect rounding. The [WPP methods](https://population.un.org/wpp/assets/Files/WPP2024_Methodology.pdf) describe how estimates are constructed. Published digits are retained for replication.

For optional checks against the full original downloads, place matching files under the names in the manifest. Run `python3 parse.py`, `python3 auxiliary.py`, `python3 iso.py`, `python3 places.py --full` and `python3 verify.py --raw` after the offline steps. A future revision may change the files at the same URLs. The country code file uses WPP labels and includes a separate World row with code 900. Original estimates are credited to UN DESA Population Division and UN IGME. All comparisons and graphics are independent work.

## Age at death

[Annual quartiles](medians.csv) are the earliest completed ages at which cumulative deaths reach one quarter, half and three quarters of that year’s total. In 2023, 31,127,184 of 61,651,608 deaths were at ages 70 or older, or 50.49%. The median group first reached 70 in this 1950–2023 series. The share was previously [reported elsewhere](https://higginsstrategy.com/charts/every-year-added-09-world-deaths-by-age-1950-2023/). This replication describes a distribution of deaths, not life expectancy. Run `python3 medians.py` to regenerate it.
