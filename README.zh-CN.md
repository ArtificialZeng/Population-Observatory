# 人口学

[English](README.md) · [简体中文](README.zh-CN.md) · [AI4Science](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/README.zh-CN.md)

过半儿童生活在儿童人口减少的地区，这种情况最早出现在哪一年？换用另一版人口估计，答案相差九年。可以先看两版数据对 2012 年 7 月的估计。

| 2012 年中 · 236 个地区 | 儿童占比 | 首次过半年份 |
| --- | ---: | ---: |
| WPP 2022 | 50.70% | 2012 |
| WPP 2024 | 49.05% | 2021 |

分母是可比地区全部未满 15 岁儿童，分子是其中生活在同龄人数低于五年前地区的儿童。这是本项目计算的指标。截至 2021 年，两版均没有连续三年过半。

## 儿童人口与变化

| 专题 | 主要发现 | 证据 |
| --- | --- | --- |
| [儿童人口与版本修订](studies/NineYears/README.zh-CN.md) | 按同一批 236 个地区的年中估计，过半儿童生活在儿童人数低于五年前的地区。更换联合国人口版本后，首次过半年份从 **2012 年移至 2021 年**。旧版中 2012 年只过线一年。 | [数据](studies/NineYears/timelines.csv) · [离线报告](https://github.com/ArtificialZeng/Population-Observatory/raw/refs/heads/main/studies/NineYears/NineYears.html) |
| [儿童人口与地区差异](studies/ChildShift/README.zh-CN.md) | 2018 至 2023 年初，全球未满 15 岁儿童增加 **847 万**，期末却有 **55.29%** 的儿童生活在同龄人口减少的地区。 | [数据](studies/ChildShift/trend.csv) · [离线报告](https://github.com/ArtificialZeng/Population-Observatory/raw/refs/heads/main/studies/ChildShift/ChildShift.html) |

## 出生与死亡

| 专题 | 主要发现 | 证据 |
| --- | --- | --- |
| [出生人数修订](studies/BirthRevisions/README.zh-CN.md) | 剔除中国和印度后，2012 至 2021 年的年出生数变化由约 **增加 105 万**修订为约 **减少 71 万**。两版全球总数均下降。 | [数据](studies/BirthRevisions/drivers.csv) · [离线报告](https://github.com/ArtificialZeng/Population-Observatory/raw/refs/heads/main/studies/BirthRevisions/BirthRevisions.html) |
| [高龄与幼儿死亡人数](studies/AgeCrossing/README.zh-CN.md) | 联合国 2024 版估计中，全球 90 岁及以上年死亡数于 **2021 年**首次超过未满 5 岁组。更换幼儿估计后，2022 年排序反转。 | [数据](studies/AgeCrossing/comparison.csv) · [离线报告](https://github.com/ArtificialZeng/Population-Observatory/raw/refs/heads/main/studies/AgeCrossing/AgeCrossing.html) |

四项研究均使用[联合国《世界人口展望》](https://population.un.org/wpp/)，共享底层资料。不同版本会修订历史估计。出生、死亡人数不能直接表示个人风险。

## 复算结果

下载[仓库压缩包](https://github.com/ArtificialZeng/Population-Observatory/archive/refs/heads/main.zip)后，在本地打开 HTML。用 Python 3.10 或更新版本从解压目录运行下列检查。各专题列有来源版本、指标定义和完整重建步骤。

~~~sh
(cd studies/NineYears && python3 verify.py)
(cd studies/ChildShift && python3 validate.py)
(cd studies/AgeCrossing && python3 verify.py)
(cd studies/BirthRevisions && python3 validate.py)
~~~
