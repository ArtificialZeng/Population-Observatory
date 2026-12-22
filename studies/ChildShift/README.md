# A growing global child population, a shrinking local one for most children

[中文版](README.zh-CN.md) · [Explore 32 comparisons](ChildShift.html) · [Annual series](trend.csv) · [Location key](locations.csv) · [2018–23 counts](regions.csv)

Between 1 January 2018 and 1 January 2023, the UN estimates that the number of people under 15 worldwide rose by 8.47 million. Yet **55.29% of children at the end of the interval** lived in one of 114 countries and areas where that age group had decreased. That is 1,121,349,459 of 2,028,221,856 across 237 locations. The five-year measure first exceeds half in 2021 in the 1955–2023 series, for both January and July comparisons.

## Where the difference comes from

The 114 locations combined lost 55,385,184 children. The rest added 63,853,723. The first figure counts the net reduction in the size of an age group across locations. These are repeated population estimates, with people entering and leaving the age range. They do not track individual children or establish causes. The absolute counts reflect the precision of the published estimates.

| Change one choice | Child-weighted share |
| --- | ---: |
| 1 January, five years, any decline | 55.29% |
| 1 July, five years, any decline | 57.02% |
| 1 January, ten years | 49.67% |
| 1 January, five years, decline greater than 1% | 51.79% |
| 1 January, five years, decline greater than 2% | 45.68% |
| Omit China from the January comparison | 49.28% |
| Omit India | 45.58% |
| Omit both | 36.41% |

Only these two individual exclusions reverse the January majority. Weighting by starting populations instead gives 58.26% for 2018–23. With those weights, an earlier five-year interval already crossed half in 2013. The majority depends on the time span, weighting, age range and decline cutoff. [Thresholds](thresholds.csv) · [All exclusions](exclusions.csv) · [32 scenarios](summary.csv)

## How to reproduce

Each location is marked when its group count at the end is strictly below the starting count. Divide the sum of end counts in marked locations by all end counts. Global row 900 supplies an independent total for reconciliation and stays out of the location sum. The July global change of 471,293 differs by 11 people from the sum of rounded location changes. An exact tie of 449 people in both January 1991 and 1996 in area 238 illustrates why the code converts thousands to integer persons before testing for decline.

Run Python 3.10 or newer in this folder. Only the standard library is needed.

```sh
python3 calculate.py
python3 validate.py
python3 render.py
```

To rebuild [the extract](cohorts.csv), first download the two archives listed in [sources.csv](sources.csv) under their indicated filenames, then run `python3 extract.py`. It checks their SHA-256 digests. Ages are the four five-year bands beginning at 0, 5, 10 and 15 years. Every January and July from 1950 through 2023 is included.

Source and attribution — United Nations, Department of Economic and Social Affairs, Population Division (2024). [World Population Prospects 2024](https://population.un.org/wpp/), standard population by five-year age group, 1 January and 1 July. Estimates only. This is an independent analysis using the 2024 revision. Later revisions may change historical values. Source terms apply.
