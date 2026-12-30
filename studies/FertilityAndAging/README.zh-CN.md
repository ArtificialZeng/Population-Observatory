# 生育率新低、人口老龄化与家庭结构变迁

[English](README.md) · [简体中文](README.zh-CN.md) · [人口学](../../README.zh-CN.md) · [双语清单 CSV](records.csv)

> 这些记录由 Gemini（Carbon，High）依据公开资料整理，发布时未独立复算。部分记录使用同一批数据，或转述所引文献的研究结果。

- [290 · 2024 年欧洲生育率再探历史新低：为何北欧福利模式与中东欧催生补贴同步失灵，推迟生育还能否补回缺口？](#r290)
- [310 · 2025 年欧盟人口老龄化跨入加速段：中位年龄逼近 45 岁、20–64 岁口径老年抚养比升至 37.6%，哪些成员国跨过“二养一”临界线？](#r310)
- [345 · 全球 65 岁以上人口占比 2025 年升至 10.40% 揭示了怎样的南北结构大倒挂？218 个经济体台账拆解东亚相对增速两倍于欧洲、中等收入“未富先老”与外劳/外迁分母偏差？](#r345)
- [353 · 欧盟 2026 年初总人口微增至 4.52 亿背后藏着怎样的临界点？Eurostat `demo_gind` 27 国全表与 2026 年国家实测揭示活产跌破 346 万、过半欧盟人口步入净减国及净迁移退潮四成？](#r353)
- [374 · 欧盟初育逼近 29.9 岁、粗结婚率探底 3.9‰ 且 41.1% 新生儿生于婚外，是“单亲母亲危机”还是家庭法税重构？Eurostat 三表对账荷兰/匈牙利反转与 2025–2026 德法意税改博弈？](#r374)
- [540 · Eurostat `demo_fagec`（2024 全 27 国）显示欧盟活产骤降至 355.3 万、高龄产妇与非婚生剧烈分化，2025–2026 年欧洲出生是否跌破 350 万、各国催生政策实绩如何？](#r540)

<a id="r290"></a>

## 290 · 2024 年欧洲生育率再探历史新低：为何北欧福利模式与中东欧催生补贴同步失灵，推迟生育还能否补回缺口？

Gemini 报告，全量核对 Eurostat 2010–2024 年生育指标台账（demo_find）与分五岁龄组生育率（demo_frate）共 29 国（+挪威/瑞士）并交叉核实 Eurostat 2026-03/10 公报确认：2024 年 时期总和生育率（TFR）跌至 2001 年建账以来最低的 1.34（活产 355 万，同比 -3.3%；原表 SDMX 标 : @N 系待审定发布控制标记），29 国在 2019–2024 年间 100% 下跌，低于 1.30 极低生育国从 2010 年仅 1 国扩至 12 国，呈现“2010–2019 北欧福利高地率先失守（芬 -0.52、挪 -0.42、瑞 -0.27）+2019–2024 中东欧/波罗的海重金补贴国集体急跌（爱 -0.48、罗 -0.38、拉 -0.37、捷 -0.35、波 -0.30、匈回吐 2010–21 涨幅 57.9%）”两波异步下挫。首次在 2024 年完整分年龄台账上定量检验“大龄补生”机制发现：17 个代表经济体 35–44 岁生育率对 20–29 岁生育流失的总体补偿率，已从 2015–2019 年欧盟的 +66.15% 断崖坍塌至 2015–2024 年的 +1.69%，并在 2019–2024 年因 11 国 35–44 岁同步转跌（爱尔兰 -60.8%、德国 -52.5%、西班牙 -29.7%、匈 -28.1%、捷 -24.7%、瑞 -21.1%）而逆转为 -11.21%，证实下跌已超越单纯推迟生育的时期“进度效应（tempo effect）”边界并侵蚀队列生育数量（quantum）。同时交叉一孩占比（LBIRTHR1PC）揭露结构裂变：同等极低生育（1.18–1.27）下，南欧/卢森堡一孩占比高达 50.7%–54.6% 属“二三孩断层”，而芬兰（43.3%）、爱沙尼亚（41.2%）、拉脱维亚（39.9%）低一孩占比指向“初育无孩化门槛”。

### 证据与报道范围

时期 TFR 含约 0.11–0.15 进度效应下偏且缺反事实对照不可否定补贴缓冲作用； 2024 分年龄原表为 : @N，分解基于 17 国实测。未独立复算，待外部核验。

Eurostat SDMX/TSV 原表 [demo_find](https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/demo_find?format=TSV)（2010–2024）与 [demo_frate](https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/demo_frate?format=TSV)（2015–2024）；Eurostat ddn-20260306-1、ddn-20261027-1 及 ECB SSM（2026-11-20）。

---

<a id="r310"></a>

## 310 · 2025 年欧盟人口老龄化跨入加速段：中位年龄逼近 45 岁、20–64 岁口径老年抚养比升至 37.6%，哪些成员国跨过“二养一”临界线？

Gemini 报告，逐国审计 Eurostat 2025 年 1 月 1 日人口结构全表（demo_pjanind，2015–2025 年）并交叉欧盟委员会《2024 Ageing Report》发现：按严苛门槛核查，截至 2025 年初欧盟 27 国尚无任何国家跨过“20–64 岁口径老年抚养比 OLDDEP3 ≥ 50%（二养一）”红线（最高意大利 42.4%、保加利亚 42.1%、芬兰 42.0%，仅 5 国超 40%），同时纠偏题干对葡萄牙的旧版引用——最新原表计入外国移民重估后，葡萄牙中位年龄由 47.3 岁下修至 45.6 岁、OLDDEP3 为 38.7%（第 8）。剔除 15–19 岁在校生后， OLDDEP3（37.6% ep，十年 +6.0 pp）较传统 OLDDEP1（34.4% ep）额外抬高 3.2 pp（法国 +4.0 pp、芬兰 +3.9 pp）；中东欧出现极速追赶老化（波兰 +11.6 pp、斯洛伐克 +9.8 pp、斯洛文尼亚 +9.5 pp），但 80+ 高龄照护梯队集中在南欧与德法（意 7.8%、德 7.2%、希 7.1%）；25/27 国出现 65+ 超 0–14 岁少儿倒挂（仅爱尔兰、卢森堡例外），仅马耳他依托外籍劳工实现 OLDDEP3 净降（-0.8 pp），德国则呈中位年龄降 0.4 岁但抚养比续升 +4.2 pp 的背离。结合《2024 Ageing Report》，延迟退休与大龄就业扩容使 2022–2070 老龄化公共支出占 GDP 仅温和升 +1.2 pp（24.4%→25.6%），不可由纯人口学抚养比推断养老金短期破产。

### 证据与报道范围

Eurostat 2026-02 已报中位年龄主线，人口抚养比不等同经济有效抚养比，含 2021 普查修订与乌克兰难民短期缓冲（b/e/p 标记），缺逐年中间序列。未独立复算，待外部核验。

Eurostat [demo_pjanind](https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/demo_pjanind?format=TSV)（2015–2025）与 [DDN-20260213-2](https://ec.europa.eu/eurostat/web/products-eurostat-news/w/ddn-20260213-2)（2026-02-13）；European Commission [2024 Ageing Report](https://economy-finance.ec.europa.eu/publications/2024-ageing-report-economic-and-budgetary-projections-eu-member-states-2022-2070_en)（IP 279）与欧洲议会 [PE 784.022](https://www.europarl.europa.eu/RegData/etudes/STUD/2026/784022/ECTI_STU(2026)784022_EN.pdf)。

---

<a id="r345"></a>

## 345 · 全球 65 岁以上人口占比 2025 年升至 10.40% 揭示了怎样的南北结构大倒挂？218 个经济体台账拆解东亚相对增速两倍于欧洲、中等收入“未富先老”与外劳/外迁分母偏差？

Gemini 报告，审计世界银行 WDI / 联合国《世界人口展望 2024》（WPP 2024）中位方案覆盖 218 个经济体的常住人口台账（`SP.POP.65UP.TO.ZS`，2015–2025 年）并交叉 IMF《2025 年 4 月世界经济展望》第 2 章与 OECD《Pensions at a Glance 2025》发现：全球 65 岁及以上人口占比由 2015 年 8.26% 升至 2025 年 10.40%（+2.15 pp，FRED 原值 10.40243%），全库 38 个经济体跨入超老龄（≥20%）、累计 73 国达深度老龄（≥14%）、72 国仍低于 5%，高收入组（20.00%）恰触超老龄线，与低收入组（3.32%）剪刀差拉大至 16.69 pp（6.02 倍），撒哈拉以南非洲十年仅增 +0.25 pp 至 3.23%。区域速率拆解显示，东亚与太平洋（10.02%→13.92%，相对增幅 +38.92%）老龄化相对增速达欧洲与中亚（+19.25%）的 2.02 倍；剥离全库增幅前八中的 5 个加勒比/太平洋小岛属地（外迁分母收缩）与 2 个城市特区（香港 +8.28 pp、澳门 +6.48 pp）后，韩国（+7.38 pp 至 20.33%，十年连跨 14% 与 20% 两槛）为全球千万级以上主权国最快，泰国（16.02%，+5.69 pp）、中国（14.91%，+4.86 pp）与巴西/哥伦比亚/越南等凸显中等收入“未富先老”养老与长期护理承压（OECD 预测未来十年 LTC 用工需求增 +32%）。审计同时剥离三项关键边界：海湾产油国（阿联酋 1.79%、沙特 3.06%）与新加坡（14.21%）常住口径受外籍青壮年劳工分母稀释，东欧（保加利亚、克罗地亚、波兰）增幅混有青壮年外流；IMF 2025 年测算健康老龄化将在 2025–2050 年每年为全球增速贡献约 +0.4 pp 缓冲（部分对冲 -1.1 pp 人口拖累）；且据联合国 2026 年 1 月发布说明，WPP 2024 历史估算止于 2023 年，2024 与 2025 年两列实属 2024 年 7 月发布的中位模型预测。

### 证据与报道范围

底层 WPP 2024 估算止于 2023 年（2024–2025 为模型中位预测），缺其余 168 国明细、分国籍交叉表与同截面 PPP 收入原表。未独立复算，待外部核验。

World Bank / FRED [`SP.POP.65UP.TO.ZS`](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/SP.POP.65UP.TO.ZS) / [`SPPOP65UPTOZSWLD`](https://fred.stlouisfed.org/series/SPPOP65UPTOZSWLD)；UN DESA [WPP 2024 Summary](https://population.un.org/wpp/assets/Files/WPP2024_Summary-of-Results.pdf)（2024-07）与 [Release Note](https://population.un.org/wpp/assets/Files/WPP2024_Release-Note-rev1.pdf)（2026-01-19）；IMF [WEO Apr 2025 Ch.2](https://www.imf.org/-/media/files/publications/weo/2025/april/english/ch2.pdf)；OECD [Pensions at a Glance 2025](https://www.oecd.org/en/publications/pensions-at-a-glance-2025_e40274c1-en/full-report/recent-pension-reforms_146d2687.html)（2025-11-27）。

---

<a id="r353"></a>

## 353 · 欧盟 2026 年初总人口微增至 4.52 亿背后藏着怎样的临界点？Eurostat `demo_gind` 27 国全表与 2026 年国家实测揭示活产跌破 346 万、过半欧盟人口步入净减国及净迁移退潮四成？

Gemini 报告，直读 Eurostat 2015–2026 年 27 国人口变动全表（`demo_gind`，截至 2026 年 1 月 1 日）并交叉 Eurostat 2026 年 7 月与 12 月 22 日新闻稿、2026 年 6 月 12 日正式生效的《欧盟移民与庇护公约》及德法意波 2026 年实测简报发现：欧盟 27 国总人口虽于 2026 年 1 月 1 日创下 4.5199 亿名义新高（+70.58 万，+0.16%），但人口平衡已逼近零增长临界点——2025 年欧盟活产跌至有记录以来新低 346.0 万（较 2019 年降 17.0%），自然净减扩至 -135.3 万，成为 2012 年以来连续第十四年自然负增长；唯一缓冲垫“净迁移及统计调整”（`CNMIGRAT`）已较 2022 年乌克兰难民潮峰值（344.1 万）退潮 40.2% 至 205.8 万，净迁移对自然亏空的覆盖倍数由 2022 年的 2.38 倍骤缩至 1.52 倍。成员国结构出现剧烈极化：2025 年共有 11 个成员国总人口萎缩，覆盖全欧盟 52.12% 人口（2.356 亿人）——德国重返人口萎缩（-11.0 万）、波兰净减 16.47 万，爱沙尼亚与拉脱维亚滑入自然与迁移“双负”状态；法国 2025 年录得二战后首次自然人口负增长（-3,600 人，总和生育率跌至 1.56）；全欧盟净增长高度系于单一支柱——西班牙一国净增 46.18 万，独扛欧盟全部净增量的 65.4%（西、法两国合计达 98.0%）。审计同时排雷德国 2022 年人口普查（`Zensus 2022`）导致的约 140 万向下统计调整（解释表内 2022 年 `CNMIGRAT` 异常压低至 20.89 万，剔除调整后德国 2024→2025 年真实净迁入降幅实为 46.4%）；在乌克兰临时保护在册人数高位钝化（2026 年 10 月末 438 万）与《移民与庇护公约》收紧的叠加下，若全欧年度 `CNMIGRAT` 进一步回落至 145–160 万以下，欧盟总人口将在 2026–2028 年间触顶（约 4.523–4.530 亿）并转入长期收缩。

### 证据与报道范围

`CNMIGRAT` 含人口普查与登记调整残差（如德国 Zensus 2022 下修约 140 万），2025/2026 仍含 `ep`/`p` 暂定值。未独立复算，待外部核验。

Eurostat `demo_gind`（2015–2026-01-01）及新闻稿 [ddn-20260710-3](https://ec.europa.eu/eurostat/web/products-eurostat-news/w/ddn-20260710-3)、[ddn-20261222-3](https://ec.europa.eu/eurostat/web/products-eurostat-news/w/ddn-20261222-3)（TPD 438 万）；Destatis [Births & Deaths 2026](https://www.destatis.de/EN/Themes/Society-Environment/Population/Births/_node.html)；Istat [Indicatori demografici 2026](https://www.istat.it/wp-content/uploads/2026/03/Indicatori_demografici_ENG-1.pdf)；Service-Public / INSEE [2026 人口简报](https://www.service-public.gouv.fr/particuliers/actualites/A16298?lang=en)。

---

<a id="r374"></a>

## 374 · 欧盟初育逼近 29.9 岁、粗结婚率探底 3.9‰ 且 41.1% 新生儿生于婚外，是“单亲母亲危机”还是家庭法税重构？Eurostat 三表对账荷兰/匈牙利反转与 2025–2026 德法意税改博弈？

Gemini 报告，并表核验 Eurostat 2015–2024 年生育与婚配三表（`demo_find`、`demo_nind`、`demo_ndivind`）并交叉 Eurostat 2026 年 3 月/10 月生育公报（2024 年欧盟 TFR 跌至 1.34 历史新低）、OECD 家庭数据库（SF2.4）、荷兰 CBS 元数据及 2025–2026 年德、法、意家庭税改立法进程发现：首先纠正原线索四处关键误判：2024 年完整 22 国中严格超 50% 非婚生实为 6 国（保 61.9%、法 59.7%、葡 59.2%、瑞 57.1%、斯 55.5%、爱沙尼亚 50.7%；西 50.0% 系四舍五入未过线，而缺失 2024 数据的丹麦与比利时早已过半）；欧盟整体非婚生占比在 2019 年后已步入 41%–43% 平台期，22 国中竟有 9 国九年下降、2024 单年 13 国回落，真正狂飙补课的是传统天主教南欧（意大利九年暴涨 +14.9 pp 至 41.3% 反超欧盟均值与德国 32.4%）；报告更挖出两大惊人制度与口径案例——荷兰非婚生率由 2019 年 52.4% 暴跌 10.5 pp 至 41.9% 而粗结婚率持平 3.8‰，系荷兰统计局（CBS `37422ned`）在出生统计中将“登记伴侣关系”并入已婚母亲口径、却在结婚表中剔除所致；匈牙利九年暴跌 -24.3 pp（47.9%→23.6%）则源于欧尔班政府将无息育儿贷款（Babaváró）与购房补贴（CSOK）硬性绑定结婚证引发大规模领证套利。在社会结构与方法学层面，欧洲 85% 以上新生儿生于双亲同住伴侣家庭（非美国式单亲危机）；粗结婚率（3.9‰）与粗离婚率（1.6‰）双双下滑既受 65+ 人口升至 22% 的老龄化分母稀释，也因大量同居与 PACS 分手不计入离婚统计（且塞浦路斯 8.9‰ 粗结婚率系非居民婚礼旅游分母错配）；婚育解耦配合普惠托育对生育率起托底作用（TFR 前三保 1.72/法 1.61/斯 1.52 非婚生均超 55%），但意/西证明若缺乏住房就业支撑致初育推迟至 31.5–31.9 岁，单靠解耦仍难挽救超低生育率。2025–2026 年欧洲三大国税制博弈分化鲜明：德国社民党财长克林拜尔 2026 年 11 月重提改革惠及已婚夫妻、排斥同居父母的夫妻分劈制与 III/V 税级，再遭基民盟公开抵制搁浅；法国已借 PACS 实现婚契同税，2026 年 10 月议会更进一步热议配偶所得税完全个人化选择权；意大利梅洛尼政府虽口头推崇传统婚姻，但 2025/2026 预算法推出的“意式家庭系数（Quoziente familiare）”与育儿津贴却完全按子女数计档、赋予未婚同居双亲与已婚夫妻同等税惠。

### 证据与报道范围

欧盟 2024 婚育总值含多国前值估算（`e` 标志，5 国缺 2024 非婚生数据），各国对登记民事伴侣统计归类不统一，且时期 TFR 受进度效应影响。未独立复算，待外部核验。

Eurostat [`demo_find`](https://ec.europa.eu/eurostat/databrowser/product/view/demo_find)、[Marriage & Divorce Statistics](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Marriage_and_divorce_statistics) & 2026 生育公报 [ddn-20260306-1](https://ec.europa.eu/eurostat/web/products-eurostat-news/w/ddn-20260306-1) / [ddn-20261027-1](https://ec.europa.eu/eurostat/web/products-eurostat-news/w/ddn-20261027-1)；OECD [SF2.4 Share of Births Outside Marriage](https://webfs.oecd.org/Els-com/Family_Database/SF_2_4_Share_births_outside_marriage.pdf)（2025-10）；CBS Netherlands [`37422ned`](https://www.cbs.nl/nl-nl/cijfers/detail/37422ned?dl=15829)；Germany Tax Reform（[ZDFheute 2026-11-12](https://www.zdfheute.de/politik/deutschland/steuerklassen-3-5-ehe-klingbeil-plan-reform-100.html)）；France [QANR5L17QE18926](https://www.assemblee-nationale.fr/dyn/17/questions/QANR5L17QE18926)（2026-10）；Italy L. 199/2025。

---

<a id="r540"></a>

## 540 · Eurostat `demo_fagec`（2024 全 27 国）显示欧盟活产骤降至 355.3 万、高龄产妇与非婚生剧烈分化，2025–2026 年欧洲出生是否跌破 350 万、各国催生政策实绩如何？

Gemini 报告，全量复算 Eurostat `demo_fagec`（2024）并第一时间接入 **Eurostat 2026-03-06 生育率公报（`demo_find`）、2026-07-10/10-28 人口平衡库 `tps00204` 及法 INSEE / 德 Destatis / 意 ISTAT / 西 INE / 波 GUS / 匈 KSH / 芬 StatFin / 葡 INE / 爱 CSO 截至 2026 年 12 月最新月报** 发现：第一，**先纠偏两处标题以偏概全，再核出 2025 年“350 万防线失守”重磅实锤**：① 纠偏全欧 22 报送国加权非婚生率实为 **`42.9%`**（约 43%–44%，仅保 `61.9%`/法 `59.7%`/葡 `59.2%` 触及六成），全欧 `35+` 高龄产妇达 **`28.2%`**（爱尔兰 `40.0%` 第一）而 `40+` 超高龄全欧均值为 `6.2%`（仅希 `10.7%`/西 `10.4%` 破一成）；② **重磅新里程碑**：2024 年欧盟 TFR 探底 **`1.34`**（2001 有统一序列以来最低）后，Eurostat `tps00204`（10-28）证实 **2025 欧盟活产历史性跌破 350 万大关至 `3,459,677` 人（`-2.62%` YoY、十年缩水 `-20.1%`！）**，自然人口余额深陷 **`-135.27 万` 人**（仅 6 国出生超死亡），全欧人口微增至 `4.52 亿` 全靠 `+205 万` 净移民托底！第二，**锁定法国战后首次自然负增长与两大逆势反例**：① **法国 `INSEE` 证 2025 全法活产降至 `643,905` 人（TFR `1.56`，创 1942 二战德占期以来新低，且死亡 `65.1 万` 首次反超出生录得 `-6,000` 自然负增长，终结欧洲生育优等生神话！）**；德国 `654,241`（1946 来最低）、意大利 `355,772`（1861 建国来最低）、波兰 `238.3k`（TFR `1.07`，跌穿 2055 预测下限）、匈牙利 `72,000`（`-7.1%`）、拉脱维亚 `11,637`（百年新低）；② **反例一（西葡移民托举）**：西班牙 2025 止跌微弹 **`+1.2%`**（2026 前 10 月再增 `+1.5%`）、葡萄牙涨 **`+3.7%`**，主靠外籍出生母亲（占西 `34.4%`、葡 `35.3%`）拉动，但葡随移民放缓 2026-10 已转跌 `-3.1%`；③ **反例二（芬兰触底补偿）**：打破北欧一律探底假设——芬兰 2025 反弹 **`+4.8%`**（TFR `1.30`）、2026 年 1–8 月再涨 **`+5.8%`**，由高龄初产妇一孩补偿（`+6.9%`）领涨。第三，**解剖东欧重金催生失灵与“高龄+非婚”双轨机制**：① 匈牙利“婚姻绑定”购房贷买到了结婚证（非婚生压至 `23.6%`）却因补贴被房价资本化 + 提前生育透支致 2022–2025 出生跌 `-18.3%`；波兰 `800+` 现金补贴难敌大城市住房/0–2 岁托育荒、严苛堕胎法心理焦虑与 1990 年代“低谷队列”步入育龄（八年暴跌 `-40.7%`）；② 南欧 `40+` 产妇领跑系青年迟离家（西女初婚 `36.9` 岁）叠加最宽松供卵 IVF 法规（西至 `50` 岁、希至 `54` 岁）；法国 `59.7%` 依托 `PACS` 法律契约保障 vs 保加利亚 `61.9%` 属无伴侣法下的事实同居。同步排清 `NMAR ≠ 单亲妈妈`、5 国缺报规范、队列 vs 意愿对数分解，并精确算出 `` 纳入保加利亚机械拉高欧元区非婚生率 **`+0.35 pp`**（`44.34% → 44.69%`）同时加深自然人口赤字。

### 证据与报道范围

2025 欧盟总值与 2026 国别快报为初值存微修，2025 全盟统一 TFR 与婚姻年龄终值待 2027 年 3 月放表。未独立复算，待外部核验。

Eurostat [Fertility 2024 `1.34`](https://ec.europa.eu/eurostat/web/products-eurostat-news/w/ddn-20260306-1)（03-06）、[EU Population 2025](https://ec.europa.eu/eurostat/web/products-eurostat-news/w/ddn-20260710-1)（07-10）、[`tps00204`](https://ec.europa.eu/eurostat/databrowser/view/tps00204/default/table?lang=en)（10-28）& [Demography 2026](https://ec.europa.eu/eurostat/web/interactive-publications/demography-2026)；INSEE France [`Insee Première 2087`](https://www.insee.fr/fr/statistiques/8670198)（01-13）& [Sept 2026 Births](https://www.insee.fr/fr/statistiques/8677807)（10-29）；Destatis [PM 146](https://www.destatis.de/DE/Presse/Pressemitteilungen/2026/04/PD26_146_126.html)（04-28）& [Monthly Births](https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Bevoelkerung/Geburten/Tabellen/lebendgeborene-monate.html)（12-14）；ISTAT [Natalità 2025/2026](https://www.istat.it/comunicato-stampa/natalita-e-fecondita-della-popolazione-residente-anno-2025/)（10-21）；INE Spain [MNP 2025](https://www.ine.es/dyngs/Prensa/MNP2025.htm)（11-18）& [EMNP Oct 2026](https://www.ine.es/dyngs/Prensa/EMNP1026.htm)（12-23）；GUS Poland [Demografia 2025](https://stat.gov.pl/obszary-tematyczne/ludnosc/ludnosc/sytuacja-demograficzna-polski-do-2025-r-,40,5.html)（09-29）；KSH Hungary [2026-09](https://www.ksh.hu/gyorstajekoztatok/nep/nep2609.html)（10-30）；StatFin [Births 2025](https://stat.fi/en/publication/cm178t2d937e707w2z0z3x9f1) & CSO Ireland [Births 2024](https://www.cso.ie/en/releasesandpublications/ep/p-vsar/vitalstatisticsannualreport2024/)（10-30）。
