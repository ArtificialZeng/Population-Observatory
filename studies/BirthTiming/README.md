# Why the global mean maternal age barely moved

[English](README.md) · [简体中文](README.zh-CN.md) · [All studies in this field](../../README.md) · [AI4Science](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/README.md)

Between 1950 and 2023, estimated mean maternal age at birth rose only **0.15 years**. Changes within locations contributed +0.79 years and shifts in the geography of births contributed −0.64.

The decomposition uses five-year age bands and weights their midpoints by births. The weights of locations change when their shares of world births change. The two contributions largely offset over this particular period.

**Limits**　These are grouped demographic estimates across all births. They cannot track individual mothers or establish changes in the age at first birth. Other starting years give different contributions.

## Data and methods

[birthtilt_decomp_summary.csv](evidence/birthtilt_decomp_summary.csv) · [birthtilt_annual_global.csv](evidence/birthtilt_annual_global.csv) · [birthtilt_counterexamples.csv](evidence/birthtilt_counterexamples.csv) · [age_groups_global.csv](evidence/age_groups_global.csv)

[Evidence ZIP](https://github.com/ArtificialZeng/Population-Observatory/raw/refs/heads/main/studies/BirthTiming/BirthTiming-evidence.zip) · [Browse files](evidence/)

Data are adapted from UN DESA, Population Division, [World Population Prospects 2024](https://population.un.org/wpp/), historical estimates for 1950–2023. The main extract uses the fertility table by five-year age band. The [annual series](evidence/birthtilt_annual_global.csv) and [sensitivity checks](evidence/birthtilt_stress_tests.csv) use all locations with births.

A separate [age-group check](evidence/age_groups_global.csv) uses January population estimates. In the world series, the group aged 0–4 was never strictly smaller than all three adjacent five-year groups aged 5–19 in any year observed. This comparison uses population counts, not births.

Run from the extracted study folder or the evidence directory with Python 3.

~~~sh
python3 analyze_birthtilt.py
python3 compare_age_groups.py
~~~
