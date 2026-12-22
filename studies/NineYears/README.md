# Why the first majority moved from 2012 to 2021

[简体中文](README.zh-CN.md) · [Interactive comparison](NineYears.html) · [Annual shares](timelines.csv) · [All four changes](crossings.csv) · [Source files](sources.csv)

When did most children under 15 live in places with fewer children than five years earlier? We calculated an indicator from two UN World Population Prospects revisions. Across the same 236 countries and areas, using 1 July each year, the first majority moved **nine years**. The earlier 2012 crossing lasted only one year. Neither revision shows a three-year run above half in the shared historical period.

| Date | 2022 revision | 2024 revision | Replace only this place in the older data | Result |
| --- | ---: | ---: | --- | ---: |
| July 2012 | 50.70% | 49.05% | Mexico | 48.94% |
| January 2021 | 49.14% | 50.93% | Philippines | 50.86% |
| July 2021 | 52.58% | 54.32% | Philippines | 54.29% |

The first two rows are the only dates on which the editions disagree about being above half. The last row shows why the date matters. This measure is our own calculation. The UN supplies population estimates.

## How a small change can move millions of children in a statistic

In each place, compare the number aged 0–14 with that five years earlier. If it fell, add **every child counted there at the endpoint** to the numerator. Divide by the endpoint number of children in all 236 places. A revision that changes the sign of a small decline moves a whole population group across the threshold.

| Location | Interval | Change in 2022 revision | Change in 2024 revision |
| --- | --- | ---: | ---: |
| Mexico | July 2007–12 | −168,536 | +66,048 |
| Philippines | January 2016–21 | +1,091,470 | −1,052,255 |

In July 2012 the older revision counted 972,653,695 children in declining places out of 1,918,554,802. Swapping only Mexico removes 33,608,195 from the numerator and adds 290,477 to the denominator. That changes the first majority to 2021. Reversing the swap in the newer data brings 2012 back at 50.78%. For January 2021 the reverse Philippines swap lowers the newer share to 49.24%.

We replaced each location's entire history, one at a time, in both directions. For 236 locations, two reference dates and two directions there are 944 synthetic histories. Across 67 rolling intervals each, **four of 63,248 annual comparisons** changed the majority verdict. They are the two places above, each in both directions. The exercise isolates sensitivity. It cannot attribute the revisions to any single cause. The [UN release note](https://population.un.org/wpp/assets/Files/WPP2024_Release-Note.pdf) describes new census and survey information for the Philippines.

[All 944 histories](histories.csv) · [Endpoint substitutions](single_changes.csv) · [Location counts](details.csv) · [Location codes](locations.csv)

## Limits and tests

- A zero cutoff matters. In the older July 2012 data India and Mexico had declines of just 0.136% and 0.499%. Requiring a decline greater than 0.5% reduces the share from 50.70% to 28.35%. Neither revision crosses half at a 1% minimum for either reference date through 2021. [Cutoff and weight comparisons](cutoffs.csv)
- The intervals overlap. They describe populations at successive dates. They do not track individual children, measure fertility or establish a permanent transition. The threshold, dates and single-location tests were explored retrospectively.
- Both editions are restricted to 1950–2021 in the revision comparison. The first endpoint is 1955. Row 900 is the world total and stays out of location sums. The 2022 age files lack the Holy See (336), so we omit it in both editions. All age counts use integer persons.
- The repackaged 2022 January series labels the end of the previous year. Shifting the labels forward one year gives an exact sum across ages and sexes against the original January total in all 17,064 checks, including the world row. July sums differ by at most 32 people. For the 2024 revision we independently recomputed ages 0–14 from single ages and five-year groups. The maximum discrepancy is seven persons. Five July endpoints change the count of declining areas, but none changes the majority. [Source checks](source_check.csv) · [Age group comparison](binning.csv)

## A separate check on total population growth

The 2024 edition alone permits all 237 locations through 2023. In January 2023, 1,065,529,884 of 2,028,221,856 children (52.54%) lived in 67 places where total population grew and the number of children fell since January 2018. July gives 53.04%. Requiring the child count to fall by more than 0.5% changes those shares to 49.54% and 49.66%. [Years](growth.csv) · [Exclusions and cutoffs](growth_controls.csv) · [Location examples](growth_examples.csv)

## Reproduce

Use Python 3.10 or newer in this directory. The main checks use the standard library and the included extracts.

```sh
python3 replay.py
python3 shares.py
python3 verify.py
python3 render.py
```

To rebuild [the matched panel](matched.csv), [the 2024 totals](pop24.csv) and the source checks first download the seven files in [sources.csv](sources.csv) under the listed filenames, then run `python3 raw.py`. The script checks the original SHA-256 hashes. It processes only the historical years used here. The seven original files are excluded. The offline verifier rebuilds the full-history swaps by explicitly replacing each location and recomputing the sums.

## Attribution

UN DESA, Population Division, [World Population Prospects](https://population.un.org/wpp/), 2022 and 2024 revisions. The 2022 July single-age series and all-age checks come from the [OWID archive of the UN files](https://github.com/owid/etl/tree/master/snapshots/un/2022-07-11). January estimates come from [PPgp/wpp2022](https://github.com/PPgp/wpp2022/tree/9442c8f8cb3c32937f9a00039830ec50374e329f), with the [annual date convention](https://github.com/PPgp/wpp2022/blob/9442c8f8cb3c32937f9a00039830ec50374e329f/man/PopByAge.Rd) applied. The 2024 series are direct UN age tables. The extracts combine, rescale and compare those sources. Original terms apply. No endorsement is implied.
