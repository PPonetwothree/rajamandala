---
title: "Rajamandala: Measuring China's Circle of Influence, 2000–2024"
subtitle: "A multilayer index of ties to China, compared like for like with the United States, with causal tests of whether Chinese money buys alignment"
author: "PPonetwothree"
date: "November 2026"
lang: en
---

# Abstract

How closely is each country tied to China, how has that changed since 2000, and does Chinese money buy political alignment? This paper introduces **Rajamandala**, an open index that scores up to 213 economies a year from 2000 to 2024 on eight dimensions of ties to China (economic, financial, infrastructure, technology, security, diplomatic, institutional and soft power), built from 18 indicators (16 with data) drawn from nine public sources. A matched US index uses the same method on the six indicators available for both powers, so the two can be compared like for like. In 2024, half of the 201 countries scored sit closer to China than to the United States. Sub-Saharan Africa leans most clearly to China and has done so throughout; East Asia and the Pacific crossed over toward China after 2012. The index agrees with the independent Pardee FBIC index (rank correlation 0.76 in 2024) and, built without membership data, picked out the countries that later joined the SCO or BRICS (AUC 0.80). Three designs test whether Chinese lending moves votes at the United Nations: country fixed effects, an instrumental-variable strategy using China's foreign-exchange reserves, and synthetic controls around switches of diplomatic recognition from Taipei to Beijing. All three point the same way. China lends to countries that already vote with it, and recognizing Beijing brings an immediate wave of Chinese-financed projects (about 17 more in three years than comparable countries), but lending does not measurably shift a country's voting. The data, code, an interactive dashboard and a JSON API are released openly.

# 1. Introduction

In Kautilya's *Arthashastra*, the *rajamandala* is the circle of states around a ruler: neighbours, allies, rivals and the states beyond them, each placed by its relation to the centre. The image fits a question that has organized much writing on international politics since the launch of the Belt and Road Initiative in 2013: how far, and how fast, has a circle of states formed around China?

Answers tend to come from one kind of evidence at a time. Trade data show China as the largest trading partner of most countries. Lending data show Chinese state banks as major creditors of low- and middle-income governments. UN voting data show a stable group of states that vote with Beijing. Arms-transfer data show a smaller set of militaries supplied by China. Each picture is partial, and the pictures do not always agree: Australia trades heavily with China but votes with the United States and buys American weapons; Pakistan does all three with China.

This paper combines these kinds of evidence into one measurement, and then asks three questions of it:

1. **Who is tied to China, and how has that changed?** The index places every country on eight dimensions and a composite score, every year from 2000 to 2024.
2. **Is China gaining on the United States?** A matched US index makes it possible to say whether a country sits closer to China or to the United States, using the same kinds of evidence for both.
3. **Does Chinese money buy alignment?** Lending is the most visible instrument of Chinese influence and the most contested. The paper tests whether lending changes how a country votes at the UN, using three designs with different assumptions.

The contribution is partly the measurement and partly the tests. On measurement, Rajamandala adds to existing indices (section 2) by combining finance, infrastructure, technology and soft power with the standard trade, security and diplomatic indicators; by publishing every intermediate step; and by reporting how much each country's rank depends on the choices behind it. On the tests, the main finding is negative and consistent: the strong cross-country correlation between Chinese lending and pro-China voting does not survive designs that separate cause from selection. Recognition of Beijing brings Chinese money; Chinese money does not bring votes.

Everything is open: the code builds the dataset from public sources with one command, a clean-room rebuild reproduced the published results byte for byte, and the scores are available as CSV files, a JSON API and an interactive dashboard at <https://pponetwothree.github.io/rajamandala/>.

# 2. Related work

**Measuring influence.** The closest existing measure is the Formal Bilateral Influence Capacity (FBIC) index from the Pardee Center at the University of Denver (Moyer et al. 2018), which scores every directed pair of states by combining *bandwidth*, the volume of economic, political and security interaction, with *dependence*, the asymmetry of that interaction. FBIC covers far more pairs than Rajamandala but fewer instruments of influence: it does not include development finance, infrastructure, technology projects or public diplomacy. The Lowy Institute's Asia Power Index measures the power of 27 Asia-Pacific states rather than China's ties to each country, so it answers a different question. Rajamandala uses FBIC as an external benchmark (section 8).

**Composite indicators.** The construction follows the standard steps of the OECD and JRC handbook (OECD 2008): select indicators by dimension, normalize, aggregate, and test sensitivity to weights and normalization. Two choices depart from common practice and are defended in section 4: percentile ranks rather than min-max scaling, and reporting ranks as intervals.

**Chinese development finance.** AidData's Global Chinese Development Finance dataset (AidData 2023) records Chinese official-sector projects from 2000 to 2021. Dreher et al. (2021) estimate the effect of Chinese finance on growth with an instrument that interacts year-to-year variation in China's lending capacity (in their main specification, its steel production) with a country's propensity to borrow from China; section 6.2 adapts that strategy.

**Aid and UN voting.** A long literature asks whether aid buys votes. Kuziemko and Werker (2006) found that US and UN aid rises when a country holds a seat on the Security Council; Dreher and Sturm (2012) found that IMF and World Bank programmes are associated with voting closer to the G7. UN General Assembly voting is the standard behavioural measure of foreign-policy alignment; Bailey, Strezhnev and Voeten (2017) provide the agreement scores and ideal points used here.

**Methods.** The paper uses synthetic controls (Abadie, Diamond and Hainmueller 2010), Louvain community detection (Blondel et al. 2008), classical link-prediction scores (Liben-Nowell and Kleinberg 2007) and split-conformal prediction intervals (Lei et al. 2018).

# 3. Data

The panel covers 216 economies (the World Bank's list, excluding China) from 2000 to 2024. Table 1 lists the sources.

| Source | Used for | Years |
| --- | --- | --- |
| UN General Assembly voting (Bailey, Strezhnev and Voeten 2017; Harvard Dataverse) | Vote agreement with China and with the US, for every pair of countries | 2000–2024 |
| AidData Global Chinese Development Finance 3.0 | 20,985 Chinese loans and grants; infrastructure, port and telecom projects | 2000–2021 |
| AidData China's Global Public Diplomacy 3.0 | Political visits, media content-sharing deals, students in China, Confucius Institutes | 2000–2024 (varies) |
| UN Comtrade | China's and the US's merchandise trade with every partner (mirror data) | 2000–2024 |
| SIPRI Arms Transfers Database | Major arms deliveries from China, the US and all suppliers | 2000–2024 |
| World Bank WDI and International Debt Statistics | GDP, imports, population; public external debt owed to China | 2000–2024 |
| IMF Direct Investment Positions | Inward FDI stock from China and from the US | 2009–2024 |
| Membership tables (built from Wikipedia, every row linked to its source) | SCO, BRICS, AIIB, FOCAC; NATO, US major non-NATO allies | 2000–2025 |
| Taiwan recognition table (built from Wikipedia) | Every spell of recognizing Taipei | 2000–2025 |

: Table 1. Data sources.

**Mirror data.** Trade and FDI are measured from the reporting of the power, not the partner, wherever possible: China's exports to a country stand for that country's imports from China. This measures every country the same way and avoids gaps in partner reporting. China's FDI mirror series begins in 2018; earlier years use host-country reports, and every value carries a flag saying which.

**Coverage.** Coverage varies by indicator (the data dictionary in the repository lists each one). Chinese lending ends in 2021, political visits cover 2010–2019 and student numbers 2010–2017. Each year's score uses the indicators available that year; comparisons over time use a trend version restricted to indicators available in every year (section 4).

**Not included.** Two planned indicators are empty in the published results: joint military exercises (the National Defense University's database blocks scripted downloads; a loader is ready for a manual download) and media tone from GDELT (rate-limited from the build environment). China's tiered partnership labels have no global country-year dataset.

# 4. Constructing the index

## 4.1 Indicators and dimensions

Table 2 lists the 18 indicators of the China index by dimension; 16 have data.

| Dimension | Indicators |
| --- | --- |
| Economic | Imports from China as a share of total imports; exports to China as a share of GDP |
| Financial | Chinese loans as % of GDP (5-year sum); China's share of public external debt; Chinese FDI stock as % of GDP |
| Infrastructure | Chinese-financed infrastructure projects (5-year count); port projects (5-year count) |
| Technology | Chinese-financed telecom and ICT projects (5-year count) |
| Security | Share of major arms imports from China (5-year sums); joint exercises with the PLA (empty) |
| Diplomatic | UN vote agreement with China; recognizes Beijing rather than Taipei; political visits (3-year sum) |
| Institutional | Memberships of the SCO, BRICS, AIIB and FOCAC |
| Soft power | Confucius Institutes per million people; students in China per million people; media content-sharing deals (5-year sum); media tone (empty) |

: Table 2. Indicators of the China Influence Index.

Several are proxies. Ports and technology come from AidData project records (transport-sector projects whose title names a port, with place names such as Port Vila excluded; communications-sector projects), not from registers of port operators or Huawei contracts. Soft power measures China's effort, not its success.

## 4.2 Normalization and aggregation

Each indicator is converted to a **percentile rank within its year**, with ties at the lowest rank so that countries with none of something (no Chinese loans, no arms from China) score exactly zero. Yes/no indicators (recognizing Beijing) enter as 0 or 1. Dimension scores are the mean of their indicators; the composite is the equal-weight mean of the dimensions, on a 0–100 scale. A country is scored only if at least four of the eight dimensions have data.

Percentile ranks were chosen over min-max scaling after the first build showed the Marshall Islands as the country most tied to China. Its "imports from China" and "loans" are ships registered under its flag, and a few extreme values compressed every other country into a narrow band. Ranks are robust to such outliers. The cost is that scores describe position among countries in a year, not absolute amounts, so a country's score can move because others moved. The three open ship registries (Marshall Islands, Liberia, Panama) are excluded from scores.

Two further decisions came out of the validation in section 8. **Token amounts** are treated as zero for arms shares: below 1% of a country's arms imports, a Chinese (or US) share would otherwise outrank every country with none. **RCEP** is recorded but not counted as a China-led membership: it is an ASEAN-centred agreement that also includes Japan, Australia and New Zealand.

## 4.3 The US comparison

A like-for-like comparison needs the same evidence for both powers. Six indicators exist for both: imports from the power as a share of imports, exports to the power as a share of GDP, FDI stock from the power as a share of GDP, the power's share of arms imports, UN vote agreement with the power, and membership of the power's institutions (SCO, BRICS, AIIB and FOCAC for China; NATO and major non-NATO ally status for the US). Both scores are built from these six indicators with the same method, and **relative** is the China score minus the US score (−100 to 100; above zero means closer to China). Because FDI data begin in 2009, a **trend** version without FDI is used whenever scores are compared across years.

# 5. Who is tied to China

## 5.1 The 2021 ranking

2021 is the latest year with every dimension (Chinese lending data end that year). Figure 1a maps the index; Figure 2 shows the 25 highest-scoring countries with the range of ranks each takes under 1,000 random weightings of the eight dimensions.

![China Influence Index, 2021. Darker red: closer ties. China in solid black; grey: no score.](figures/fig1a_map_index_2021.png){width=100%}

![The 25 countries most tied to China in 2021. Dots: published rank. Bands: the 5th to 95th percentile of rank across 1,000 random weightings that keep each dimension's weight near equal (Dirichlet with α = 5).](figures/fig2_ranking_2021.png){width=80%}

Pakistan ranks first, followed by Cambodia, Guinea, Tajikistan and Côte d'Ivoire. The top ten combine three kinds of relationship: neighbours tied by security and infrastructure (Pakistan, Tajikistan, Laos, Uzbekistan), resource exporters with heavy Chinese lending (Guinea, Mozambique), and West African states with broad ties across dimensions (Côte d'Ivoire, Senegal). Russia ranks 24th, India 76th, Iran 90th, Australia 92nd, the United Kingdom 145th and the United States 147th of 213.

The intervals matter. Pakistan's likely rank is 1st to 4th; Malaysia's spans 8th to 43rd, because its profile is uneven (high on trade and finance, low on technology projects) and its rank depends on how those dimensions are weighted.

## 5.2 China and the United States

Figure 1b maps the China-minus-US score for 2024. Half of the 201 countries scored (50%) sit closer to China. The countries furthest toward China are Uzbekistan, Mauritania, Ethiopia, Guinea, Russia and Laos; those furthest toward the US are Lithuania, Canada, the United Kingdom, North Macedonia, Belgium and Israel.

![China minus US score, 2024, on the six indicators both powers share. Red: closer to China; blue: closer to the US. China and the US are filled solid.](figures/fig1b_map_china_vs_us_2024.png){width=100%}

Figure 3 follows regional averages from 2000. Sub-Saharan Africa has leaned to China throughout (+29.5 in 2000, +33.5 in 2024). South Asia leans mildly to China. The Middle East and North Africa moved toward the US until about 2012 and back toward China since. East Asia and the Pacific crossed from the US side (−2.2 in 2000) to China's (+4.1 in 2024). Latin America, Europe and Central Asia, and North America stay on the US side.

![China minus US score (trend version: same indicators every year), average by region.](figures/fig3_regions.png){width=100%}

At the country level the largest shifts toward China since 2000 are Uzbekistan (+94 points), Russia (+71), Tajikistan (+58) and Bolivia (+56). The largest shifts toward the US are Kuwait (−68), Kenya (−58), Lithuania (−55) and Zambia (−52). These follow identifiable events: Central Asia's and Russia's growing trade, arms and institutional ties with China; NATO enlargement; and new US major non-NATO ally designations (Kuwait in 2004, Qatar in 2022, Kenya in 2024).

## 5.3 Voting blocs

UN voting is the one layer linking every pair of countries, so it is analysed as a network. Each year, every country is linked to its five closest voting partners and communities are found with the Louvain method. Because Louvain is randomized, it is run 20 times per year and a country counts as in China's bloc (or the US's) when it lands there in at least half the runs.

![Size of each power's UN voting bloc, 2000–2024 (consensus of 20 community-detection runs).](figures/fig7_blocs.png){width=85%}

China's bloc has narrowed to a hard core (Figure 4). In 2024 it holds 21 other states: Russia, Belarus, Iran, North Korea, Cuba, Nicaragua, Bolivia, Syria, Sudan, Eritrea, Zimbabwe, Burundi, Azerbaijan, Mali, Burkina Faso, Niger, Kyrgyzstan, Tajikistan, Uzbekistan, Sri Lanka and Tunisia. Cuba, Iran, North Korea, Syria and Zimbabwe have been in it most consistently since 2000; Bolivia, Eritrea, Mali and Nicaragua joined after 2017; Bahrain, Kuwait, Qatar, Morocco, Comoros and Malaysia left. The US bloc's size swings with one question: whether Western Europe and Japan vote as a bloc of their own or with the United States. Through the 2010s they often formed their own; since 2020 they vote with the US in every run. Agreement between the two blocs fell from 55% of votes in 2016 to 50% in 2024, the lowest of the four snapshot years (2000, 2008, 2016, 2024).

The layers of China's ties overlap unevenly. Across countries in 2021, the financial dimension correlates strongly with infrastructure (rank correlation 0.75) and technology (0.52), but weakly with the diplomatic dimension (0.21). The countries that borrow from China are not, for the most part, the countries that vote with it, which anticipates the causal results.

# 6. Does Chinese money buy alignment?

The cross-country association is clear: countries that borrow more from China vote more like China. A regression of next year's UN agreement with China on Chinese loans (log of 1 + loans as % of GDP, 5-year sum) with year fixed effects gives +0.021 per log point (95% CI +0.011 to +0.032). The question is whether lending causes the alignment, or whether China lends to countries already aligned with it. Three designs address it.

## 6.1 Within-country changes

Adding country fixed effects removes everything constant about a country (region, history, regime type, a long-standing friendship with Beijing). The estimate falls to −0.0003 (95% CI −0.0051 to +0.0046; 135 countries, 2001–2021). When a given country's Chinese borrowing rises, its voting does not follow. The same holds for agreement with the US and for the China-minus-US difference.

## 6.2 An instrument for lending

Fixed effects do not rule out time-varying confounders or reverse causality (China lending more to a country that is moving its way). Adapting the strategy of Dreher et al. (2021), the instrument is the log of China's foreign-exchange reserves two years earlier (their main specification uses China's steel production instead) multiplied by the share of years in which the country borrowed from China. China's reserves shift its lending capacity for reasons unrelated to any one borrower, and frequent borrowers are more exposed to those shifts. With country and year fixed effects, only the interaction identifies the effect. The first stage is strong (partial F = 26.7).

![Instrumented (2SLS) effect of Chinese lending in the previous year. Black: main specification; grey: with a separate linear trend for frequent and rare borrowers.](figures/fig4_iv.png){width=90%}

The instrumented effect on agreement with China is −0.045 per log point (95% CI −0.100 to +0.009; Figure 5). Moving a country from no Chinese loans to the 75th percentile among borrowers would, at the upper end of the interval, raise agreement by at most 0.009 on a 0–1 scale, against a typical year-to-year movement of 0.025. With a separate trend for frequent borrowers the estimate is +0.006 (−0.086 to +0.098).

The design can detect effects where they should exist: in the main specification, lending raises the share of imports from China (+0.125, p = 0.007), as expected when loans finance Chinese-built projects. That effect disappears with the borrower trend, so part of the main-specification variation reflects frequent borrowers trending differently. The vote results should be read with this in mind, but neither specification finds that lending raises agreement with China.

## 6.3 Switching recognition from Taipei to Beijing

Switches of diplomatic recognition are discrete, dated decisions that should change a country's relationship with China if anything does. Thirteen countries switched between 2005 and 2022 with enough data around the switch. For each, a synthetic look-alike is built from 121 countries that recognized Beijing throughout 2000–2024, matched on the outcome's path in the six years before the switch. Inference comes from placebos: every donor is treated as if it had switched in the same year.

![Gap between switching countries and their synthetic look-alikes, by years from the switch (11 switchers). AidData ends in 2021, so the last years after a switch cover only the earlier switchers.](figures/fig5_synthetic_control.png){width=100%}

Chinese money and projects arrive immediately after a switch (Figure 6). Switchers receive about 17.5 more Chinese-financed projects over three years than their look-alikes (median switcher +22.7; pooled placebo p < 0.001), and the result holds when any one switcher is left out (largest p = 0.001). Measured as a share of GDP, Chinese official finance (loans and grants) rises by 2.3 points (p < 0.001), but this average is driven by small states: the median switcher gains 0.5 points, and without Kiribati, where Chinese finance reached about 15% of GDP, the average is 1.0 point (p = 0.08). An earlier version of this test counted loans only and attributed a significant effect to recognition; that effect came almost entirely from Kiribati, while small states such as Grenada, São Tomé and Príncipe and the Solomon Islands received Chinese money mainly as grants. Imports from China rise by 2.5 points on average, but this cannot be distinguished from chance (p = 0.30). UN voting does not change (+0.007, p = 0.55): switchers already voted slightly more like China than other countries before switching.

## 6.4 Reading the three designs together

The three designs rest on different assumptions and agree. Chinese finance follows political alignment and recognition: projects arrive within the year a country recognizes Beijing, and lending goes disproportionately to countries that already vote with China. But additional lending does not measurably move a country's UN votes. The finding is about UN General Assembly votes, an aggregate measure dominated by long-standing positions; lending may buy narrower outcomes (silence on specific issues, support on a single resolution, commercial access) that this measure does not capture.

# 7. Forecasts and future ties

**Forecasting the lean.** Gradient-boosted trees predict each country's China-minus-US score three years ahead from its current indicators and their recent changes, evaluated strictly out of time (trained on targets up to 2018, tested on 2022–2024). The model is no clear improvement on assuming no change: its average error is 8.9 points against 9.0 in the test years and 9.4 against 8.6 in the validation years. A country's lean three years ahead is mostly its lean today. What the model adds is direction: where a country moved by more than two points, it predicted the direction correctly 65% of the time. Split-conformal 80% intervals of ±14.8 points covered 81% of test outcomes. Per-country forecasts for 2027 are published with their intervals.

**Predicting new voting partners.** A logistic model combining vote agreement, its recent change, shared neighbours (common neighbours and Adamic-Adar) and shared region predicts which pairs of countries become close voting partners within five years with an out-of-time AUC of 0.81 (vote agreement alone: 0.79). The likeliest new close partners for China are Somalia, Syria, Belarus, Nicaragua and Burundi; for the US, Hungary, Germany, Canada, France and Denmark. A graph neural network was considered but not used: with about 190 countries and a handful of signals it would mostly overfit.

# 8. Validation and robustness

**Sensitivity.** Every alternative choice keeps a rank correlation of at least 0.92 with the published 2021 ranking: data-driven (first principal component) weights 0.99; dropping any one dimension 0.98–0.99; min-max scaling instead of percentile ranks 0.92. Under 1,000 near-equal random weightings, every top-10 country stays in the top 20 in at least 90% of draws. Allowing any weighting at all (Dirichlet with α = 1, where one dimension can take most of the weight) widens the median rank interval from 30 to 64 places. Ranks are stable from year to year (rank correlation 0.95–0.99).

**Agreement with FBIC.** Across countries, the index's rank correlation with FBIC's measure of China's influence capacity is 0.58 in 2000, 0.71 in 2010 and 0.76 in 2024; for China minus the US, 0.84 in 2024 (Figure 7). Eleven of the 2021 top 20 are shared. The two disagree in explicable ways: FBIC counts the volume of interaction, so large economies with big absolute trade with China (Germany, the United Kingdom, Switzerland) and commodity exporters (Turkmenistan, Venezuela) rank higher there; Rajamandala uses shares and adds lending, infrastructure, technology, debt and soft power, which lifts smaller borrowers (Burkina Faso, Comoros, Malawi). They agree much less on *changes* (0.28 for 2010–2021), so trend results deserve more caution than levels.

![Rajamandala against FBIC, 2024, as percentiles across countries.](figures/fig6_fbic.png){width=55%}

**Predictive validity.** Rebuilt without membership data, the 2015 index picked out the seven countries that later joined the SCO or BRICS with an AUC of 0.80 (permutation p = 0.002); Indonesia, Pakistan and Ethiopia ranked 6th, 10th and 14th of 205. Rebuilt without recognition and UN votes, it anticipated switches from Taipei to Beijing within three years with an AUC of 0.62.

**Case studies.** Well-known events register in the data: the China–Pakistan Economic Corridor (Chinese loans rose from 3.3% to 7.7% of GDP over the five-year window), Kenya's standard-gauge railway (China's share of Kenya's public external debt rose from 9% to 19%) and Kenya's 2024 designation as a US major non-NATO ally (its China-minus-US score fell by 31 points). The case studies also exposed the two flaws corrected in section 4.2: a first build showed Australia swinging 27 points toward China in the year of AUKUS, caused by a token Chinese arms delivery and by counting RCEP as China-led. After the fixes, Australia stays firmly on the US side. Two gaps remain: AUKUS and the Quad are not yet counted as US-side memberships, and short diplomatic episodes barely move UN vote agreement.

**Reproducibility.** A clean-room rebuild (fresh clone, fresh environment, every source downloaded again) reproduced 23 of 24 published result files byte for byte; the 24th was a stale committed file, which the rebuild correctly regenerated.

# 9. Limitations

- **Relative, not absolute.** Percentile ranks place countries relative to each other in a year. A rising score can mean a country moved or that others moved away.
- **Proxies.** Ports, technology and soft power rely on project records and on China's diplomatic effort rather than direct measures of control or attitudes.
- **Coverage.** Chinese lending data end in 2021; visits and students cover shorter periods; two planned indicators (joint exercises, media tone) are empty. Later years rest on fewer indicators.
- **The US side is thinner.** Six indicators for the US against 18 for China; the like-for-like comparison uses only the shared six, which omits US development finance, technology and soft power.
- **UN votes as alignment.** General Assembly votes are a broad and slow-moving measure; null effects on votes do not rule out effects on narrower behaviour.
- **Causal assumptions.** The instrument assumes China's reserves affect voting only through lending; the synthetic controls assume no other shock coincides with a switch. Neither can be proven.
- **Agreement on trends.** The index agrees with FBIC on levels far more than on changes.

# 10. Conclusion

Measured across eight dimensions, China's circle in 2024 is wide but shallow at its edges and narrow at its core. Half the world's countries sit closer to China than to the United States on matched evidence, led by Sub-Saharan Africa and, increasingly, East Asia. Yet the group of states that consistently vote with China at the UN has shrunk to about twenty, many of them under sanctions or military rule. Chinese lending tracks political alignment closely, and recognition of Beijing is rewarded with money, but the evidence here does not support the view that loans purchase votes. China's financial reach and its political following overlap less than its critics and its supporters often assume.

Three extensions would strengthen the measurement: adding the Quad and AUKUS to the US side, a reliable source of event data for diplomatic episodes, and data on Chinese development finance after 2021.

# Data and code availability

Code: <https://github.com/PPonetwothree/rajamandala> (MIT licence). Scores, indicators and this paper: CC BY 4.0; underlying source data remain under their owners' terms. Dashboard, CSV downloads and JSON API: <https://pponetwothree.github.io/rajamandala/>. `python -m rajamandala.build` rebuilds the dataset from public sources; `tools/reproduce.sh` reruns everything in a fresh environment.

# References

AidData (2023). *Global Chinese Development Finance Dataset, Version 3.0.* Williamsburg, VA: AidData at William & Mary.

Abadie, A., Diamond, A., & Hainmueller, J. (2010). Synthetic control methods for comparative case studies: Estimating the effect of California's tobacco control program. *Journal of the American Statistical Association*, 105(490), 493–505.

Bailey, M. A., Strezhnev, A., & Voeten, E. (2017). Estimating dynamic state preferences from United Nations voting data. *Journal of Conflict Resolution*, 61(2), 430–456.

Blondel, V. D., Guillaume, J.-L., Lambiotte, R., & Lefebvre, E. (2008). Fast unfolding of communities in large networks. *Journal of Statistical Mechanics: Theory and Experiment*, P10008.

Dreher, A., Fuchs, A., Parks, B., Strange, A., & Tierney, M. J. (2021). Aid, China, and growth: Evidence from a new global development finance dataset. *American Economic Journal: Economic Policy*, 13(2), 135–174.

Dreher, A., & Sturm, J.-E. (2012). Do the IMF and the World Bank influence voting in the UN General Assembly? *Public Choice*, 151(1–2), 363–397.

Kuziemko, I., & Werker, E. (2006). How much is a seat on the Security Council worth? Foreign aid and bribery at the United Nations. *Journal of Political Economy*, 114(5), 905–930.

Lei, J., G'Sell, M., Rinaldo, A., Tibshirani, R. J., & Wasserman, L. (2018). Distribution-free predictive inference for regression. *Journal of the American Statistical Association*, 113(523), 1094–1111.

Liben-Nowell, D., & Kleinberg, J. (2007). The link-prediction problem for social networks. *Journal of the American Society for Information Science and Technology*, 58(7), 1019–1031.

Moyer, J. D., Sweijs, T., Burrows, M. J., & Van Manen, H. (2018). *Power and Influence in a Globalized World.* Washington, DC: Atlantic Council. FBIC data: Pardee Center, Harvard Dataverse, doi:10.7910/DVN/SLLEIR.

OECD (2008). *Handbook on Constructing Composite Indicators: Methodology and User Guide.* Paris: OECD Publishing.
