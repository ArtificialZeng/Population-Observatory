# Population and demography

[English](README.md) · [简体中文](README.zh-CN.md) · [AI4Science](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/README.md)

## Public data notes

**4 studies · 21 records** · [Research index](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/research/README.md#field-population-observatory)

| Study | One reported finding | Records |
|---|---|---|
| [Birth counts and family formation](studies/BirthCohorts/README.md) | At age 30, the estimated share of women who had no children was higher in every birth year from 1972 to 1979 than in any year from 1961 to 1967. Age 40 was the first age when every one of those later birth years had a lower share than every earlier one. The gap persisted through 45. | [161](studies/BirthCohorts/README.md#r161) · [182](studies/BirthCohorts/README.md#r182) · [183](studies/BirthCohorts/README.md#r183) |
| [Migration flows and asylum decisions](studies/MigrationDecisions/README.md) | Permanent-type migration fell by 1.6% across the 37 OECD members with reported figures for 2024 and 2025. Removing the United States turns that decline into a 2.2% increase. Also removing Portugal brings the change back to a 1.7% decline. | [206](studies/MigrationDecisions/README.md#r206) · [207](studies/MigrationDecisions/README.md#r207) |
| [Fertility declines, aging populations and family formation](studies/FertilityAndAging/README.md) | Europe's TFR fell to a record 1.34 in 2024 (all 29 countries down over five years); age decomposition shows catch-up fertility at ages 35-44 plunged from +66.2% to -11.2% (falling in 11 states), separating Southern Europe's two-child gap from Nordic/Baltic childlessness. | [290](studies/FertilityAndAging/README.md#r290) · [310](studies/FertilityAndAging/README.md#r310) · [345](studies/FertilityAndAging/README.md#r345) · [353](studies/FertilityAndAging/README.md#r353) · [374](studies/FertilityAndAging/README.md#r374) · [540](studies/FertilityAndAging/README.md#r540) |
| [Residence permits, citizenship, emigration, asylum and migrant employment](studies/EuropeanMigration/README.md) | Eurostat's 2026-12-10 data overturn a uniform migrant-gap narrative: EU mobile workers (77.6%) top natives (77.2%), and non-EU men (78.1%) match or beat native men in 13 states. The real divide hits non-EU women (59.4%, a -13.7 pp gap, 4.42x men's), alongside 41.4% overqualification, a 34% OECD entry wage penalty, and Czech 66% vs. German Ukrainian TPD rates. | [328](studies/EuropeanMigration/README.md#r328) · [389](studies/EuropeanMigration/README.md#r389) · [440](studies/EuropeanMigration/README.md#r440) · [451](studies/EuropeanMigration/README.md#r451) · [461](studies/EuropeanMigration/README.md#r461) · [478](studies/EuropeanMigration/README.md#r478) · [492](studies/EuropeanMigration/README.md#r492) · [566](studies/EuropeanMigration/README.md#r566) · [576](studies/EuropeanMigration/README.md#r576) · [583](studies/EuropeanMigration/README.md#r583) |

Gemini (Carbon, High) analysed public sources for these notes. The figures have not been independently recalculated for publication. Some records revisit the same data or report results from the cited authors.

## Population geography and birth records

**8 earlier studies** · The first study uses gridded population estimates. The second compares live birth series within each country.

| Study | One finding | Records |
| --- | --- | --- |
| [How far apart can half the world live?](studies/HalfWorld/README.md) | On the GHS-POP grid, the smallest span containing half the population rose from 6,319–6,330 km in 2020 to 6,456–6,465 km in 2025. Both map series crossed 4,000 miles. | [3](studies/HalfWorld/README.md#r001) |
| [Did births reach a low in every G7 country?](studies/BirthRecords/README.md) | US births in 1973 and Canadian births in 2000 were below their 2025 counts. Germany and Italy reached lows in the selected series in 2025. | [1](studies/BirthRecords/README.md#r103) |

[Browse all 103 records by field](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/research/README.md) · Reported findings retain the limits in each study. This edition adds no independent recalculation.

## Maternal age and the share of births

Both studies use UN demographic estimates. The first changes the denominator, the second separates changes within and between locations.

| Study | Finding | Evidence |
| --- | --- | --- |
| [Fewer births, a larger share of the global total](studies/BirthShare/README.md) | From 2018 to 2023, births to mothers aged 15–19 fell, yet their share of all births rose from **8.95% to 9.20%** in UN estimates. | [CSV](studies/BirthShare/evidence/BirthShare/birthshare_summary.csv) · [Offline report](https://github.com/ArtificialZeng/Population-Observatory/raw/refs/heads/main/studies/BirthShare/evidence/BirthShare/BirthShare.html) · [Evidence ZIP](https://github.com/ArtificialZeng/Population-Observatory/raw/refs/heads/main/studies/BirthShare/BirthShare-evidence.zip) |
| [Why the global mean maternal age barely moved](studies/BirthTiming/README.md) | Between 1950 and 2023, estimated mean maternal age at birth rose only **0.15 years**. Changes within locations contributed +0.79 years and shifts in the geography of births contributed −0.64. | [CSV](studies/BirthTiming/evidence/birthtilt_decomp_summary.csv) · [Evidence ZIP](https://github.com/ArtificialZeng/Population-Observatory/raw/refs/heads/main/studies/BirthTiming/BirthTiming-evidence.zip) |

When did most children live in places where the child population was shrinking? The answer moves by nine years when we change the vintage of the population estimates. Start with the two July readings for 2012.

| July 2012 · 236 locations | Share of children | First year above half |
| --- | ---: | ---: |
| WPP 2022 | 50.70% | 2012 |
| WPP 2024 | 49.05% | 2021 |

The denominator is all children under 15 in the matched locations. The numerator counts those living where there were fewer under-15s than five years earlier. This is our calculation. Neither edition shows a three-year majority through 2021.

## Children and population change

| Study | Finding | Evidence |
| --- | --- | --- |
| [Population revisions](studies/NineYears/README.md) | The first July when most children lived in places with fewer under-15s than five years earlier moved from **2012 to 2021** between UN revisions. The 2012 crossing lasted one year. | [Data](studies/NineYears/timelines.csv) · [Offline report](https://github.com/ArtificialZeng/Population-Observatory/raw/refs/heads/main/studies/NineYears/NineYears.html) |
| [Children by location](studies/ChildShift/README.md) | The global under-15 population grew by **8.47 million** from January 2018 to January 2023. At the end, **55.29%** lived in places where the count fell. | [Data](studies/ChildShift/trend.csv) · [Offline report](https://github.com/ArtificialZeng/Population-Observatory/raw/refs/heads/main/studies/ChildShift/ChildShift.html) |

## Births and deaths

| Study | Finding | Evidence |
| --- | --- | --- |
| [Birth estimates](studies/BirthRevisions/README.md) | Excluding China and India, the estimated 2012–21 change in annual births went from **+1.05 million to −0.71 million**. The world total fell in both editions. | [Data](studies/BirthRevisions/drivers.csv) · [Offline report](https://github.com/ArtificialZeng/Population-Observatory/raw/refs/heads/main/studies/BirthRevisions/BirthRevisions.html) |
| [Annual deaths by age](studies/AgeCrossing/README.md) | In the UN’s 2024 estimates, annual deaths at ages 90+ first exceeded deaths under five in **2021**. Another child estimate changes the 2022 ordering. | [Data](studies/AgeCrossing/comparison.csv) · [Offline report](https://github.com/ArtificialZeng/Population-Observatory/raw/refs/heads/main/studies/AgeCrossing/AgeCrossing.html) |

All four studies use [UN World Population Prospects](https://population.un.org/wpp/). They share source data. A change of vintage can revise historical estimates. Birth and death counts do not measure an individual’s risk.

## Check the results

Download the [repository ZIP](https://github.com/ArtificialZeng/Population-Observatory/archive/refs/heads/main.zip) and open the HTML files locally. Run the checks below from the extracted root with Python 3.10 or later. Each linked study gives the data versions, definitions and optional rebuild steps.

~~~sh
(cd studies/NineYears && python3 verify.py)
(cd studies/ChildShift && python3 validate.py)
(cd studies/AgeCrossing && python3 verify.py)
(cd studies/BirthRevisions && python3 validate.py)
~~~
