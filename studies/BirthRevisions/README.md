# A reversal in estimates of annual births

[中文](README.zh-CN.md) · [Interactive comparison](BirthRevisions.html) · [237 countries and areas](drivers.csv) · [Starting-year tests](pairs.csv)

The two most recent years used below, 2021 and 2023, are the ends of the historical segments in the two UN World Population Prospects editions examined. No projection enters the analysis.

**Outside China and India, the 2012–21 change switched sign.** The 2022 edition implied roughly 1.05 million more births per year at the endpoint. The 2024 edition implied about 710,000 fewer. World births fell in both editions. Both put the global peak in 2012, the start selected for this exploratory comparison. These are annual birth counts, distinct from fertility rates and from cumulative births.

| World minus location codes 156 and 356 | 2012 | 2021 | Change |
|---|---:|---:|---:|
| WPP 2022 | 98,931,939 | 99,979,596 | +1,047,657 |
| WPP 2024 | 100,376,020 | 99,665,862 | −710,158 |

The direct sums of the other 235 locations give +1,047,658 and −710,144. Differences of 1 and 14 births are consistent with input rounding. Figures are kept to the unit for verification. They are estimates and do not have single-person accuracy.

* The direct change shifted by −1,757,802. Revisions to Nigeria (−823,142) and the Philippines (−790,205) account for 91.8% of that net shift. This is an arithmetic breakdown. It cannot identify the cause of an individual revision.
* Excluding both from the same 235 locations leaves +52,819 versus −91,636. Starting in 2015, the peak of the series outside China and India in both editions, both editions show declines through 2021. See [exclusion tests](exclusions.csv) and [annual levels](annual.csv).
* Using the 2024 edition alone, the combined China and India decline was 97.2% of the **net** world decline in annual births from 2012 to 2023. It was 64.3% of the sum of declines in the 156 places with fewer births. Rises in 79 places offset part of the drop. Two were unchanged. With five-year averages and a newly selected peak, the net share is 87.3%. See [alternative windows](sensitivity.csv).

## Replication

With Python 3.10+ and the standard library, run from a clean extraction.

```sh
shasum -a 256 -c SHA256SUMS
python3 shift.py
python3 validate.py
python3 render.py
```

[births.csv](births.csv) contains integer counts from the two historical series. The 2022 column ends in 2021. The [location labels](locations.csv) follow the 2024 file. Match areas by their numeric UN codes. Negative changes indicate declines. Use the World line minus two locations for the main comparison. A separate direct sum uses all other country and area records. No regional aggregate is counted alongside its constituents.

## Sources and checks

United Nations, Department of Economic and Social Affairs, Population Division, [World Population Prospects](https://population.un.org/wpp/), 2022 and 2024 editions. Extracted annual series from the medium files, multiplied the Births field in thousands by 1,000 and computed differences. The geographic classifications are those of the files.

* [WPP 2024 official CSV archive](https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/WPP2024_Demographic_Indicators_Medium.csv.gz) saved as un.csv.gz.
* [WPP 2022 archival copy](https://static.observableusercontent.com/files/19fc898795c8ba6f8b15e86043d7c0be99edff593b53f8a785542f3b71960bdcd7f118b4ff604a70f0d3e92da183d64098f64f4db6f3c99cbbb271953ec7a972) from the [Climate Lab notebook](https://observablehq.com/@climatelab/hotcold-scatter), saved as archive.csv without decompressing. This file is a third-party preservation of the older UN table. A separate [WPP 2022 R package extract](https://github.com/PPgp/wpp2022/blob/9442c8f8cb3c32937f9a00039830ec50374e329f/data-raw/births.txt) agreed on all 17,064 matching records. That extract excludes code 336, the Holy See. Both full files include it.

With the two original compressed files in this directory, run `python3 source.py` and `python3 validate.py --raw`. Both compare original values to the supplied extract after SHA-256 checks. All 34,748 historical rows across the two files passed. Both editions are estimates from the same organization. A revision is a change in estimates for past years.
