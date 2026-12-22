# 为什么全球平均生育年龄变化很小？

[English](README.md) · [简体中文](README.zh-CN.md) · [本科目全部研究](../../README.zh-CN.md) · [AI4Science](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/README.zh-CN.md)

1950 至 2023 年，按出生数加权的母亲平均年龄估计只增加 **0.15 岁**。各地内部变化贡献约 +0.79 岁，出生地构成变化贡献约 −0.64 岁。

以五岁年龄组的中点代表母亲年龄，再按出生数加权。各地出生数占全球的比例变化时，地区权重也改变。这个区间里的两项贡献大幅抵消。

**结论边界**　估计涵盖全部出生，无法跟踪同一位母亲，也不能直接解释初育年龄。改变起始年份，两项贡献的大小也会改变。

## 数据与方法

[birthtilt_decomp_summary.csv](evidence/birthtilt_decomp_summary.csv) · [birthtilt_annual_global.csv](evidence/birthtilt_annual_global.csv) · [birthtilt_counterexamples.csv](evidence/birthtilt_counterexamples.csv) · [age_groups_global.csv](evidence/age_groups_global.csv)

[证据包 ZIP](https://github.com/ArtificialZeng/Population-Observatory/raw/refs/heads/main/studies/BirthTiming/BirthTiming-evidence.zip) · [浏览全部文件](evidence/)

数据改编自联合国经社部人口司[《世界人口展望》2024 年版](https://population.un.org/wpp/)中 1950 至 2023 年的历史估计。主表按五岁年龄组提取生育数据。[逐年表](evidence/birthtilt_annual_global.csv)与[敏感性检验](evidence/birthtilt_stress_tests.csv)涵盖有出生记录的地区。

另附[年龄组对比](evidence/age_groups_global.csv)，使用年初人口估计。观察期内，全球 0 至 4 岁组的人数没有一年严格低于 5 至 19 岁的三个相邻五岁组中的每一组。这里比较的是人口存量。

用 Python 3 在解压后的专题目录或 evidence 目录中执行。

~~~sh
python3 analyze_birthtilt.py
python3 compare_age_groups.py
~~~
