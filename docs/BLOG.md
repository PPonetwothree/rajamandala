---
title: "Does China buy friends? What 25 years of data say"
author: "PPonetwothree"
date: "November 2026"
lang: en
---

China is the largest trading partner of most of the world, its state banks lend to dozens of governments, and a group of countries votes with Beijing at the United Nations year after year. It is often said that China is building a sphere of influence by buying it. I built an open index to check what the data can and cannot show. It is called **Rajamandala**, after the "circle of states" in Kautilya's *Arthashastra*: the ring of neighbours, allies and rivals around a central power.

**Explore it:** <https://pponetwothree.github.io/rajamandala/> · **Paper:** <https://pponetwothree.github.io/rajamandala/paper/> · **Code and data:** <https://github.com/PPonetwothree/rajamandala>

## What it measures

Every country gets a score from 0 to 100 for each year from 2000 to 2024, built from eight kinds of ties to China: trade, finance (loans, debt, investment), infrastructure, technology, security (arms), diplomacy (UN votes, recognition, visits), shared institutions (SCO, BRICS, AIIB, the China–Africa forum) and soft power (Confucius Institutes, students, media deals). A matching US score uses the same method on the six measures that exist for both powers, so the two can be compared fairly.

## Three findings

**1. Half the world leans to China, but the hard core is small.** In 2024, 50% of the 201 countries scored sit closer to China than to the United States. Sub-Saharan Africa leans to China and has for 25 years; East Asia and the Pacific crossed over after 2012. But the group that consistently votes with China at the UN has narrowed to about twenty states: Russia, Belarus, Iran, North Korea, Cuba, Nicaragua, Syria, Sudan, the Sahel military governments and a few Central Asian neighbours.

**2. Chinese loans do not buy UN votes.** Countries that borrow more from China do vote more like China. But that is not because the loans change their votes. When a given country's borrowing rises, its voting does not follow. A second test, which uses swings in China's own lending capacity, finds no effect either. China lends to friends; it does not turn borrowers into friends, at least as UN votes measure it.

**3. Recognition is rewarded, quickly.** When a country drops Taipei for Beijing, Chinese projects arrive almost at once: about 17 more over three years than in comparable countries, robust to leaving any one country out. Small states such as Kiribati, São Tomé and Príncipe and the Solomon Islands receive large sums relative to their economies, often as grants. Their UN voting, though, does not change. It was already close to China's before they switched.

## How sure is this?

- The ranking barely moves under different reasonable choices (rank correlations of 0.92 to 0.99 under different weights and methods), though a country with an uneven profile can move several places.
- It agrees with an independent index, the Pardee Center's FBIC (rank correlation 0.76 in 2024).
- Built without membership data, the 2015 index picked out the countries that later joined the SCO or BRICS.
- Checking it against well-known events found and fixed two flaws (a token arms sale and a trade pact misclassified as China-led).
- A fresh rebuild from raw data reproduced the published results exactly.

It has limits. Scores rank countries against each other rather than measure influence in absolute terms. Some measures are proxies, Chinese lending data stop in 2021, and UN votes are a broad, slow-moving measure of alignment.

## Use it

All scores are free to reuse with credit (CC BY 4.0): CSV downloads, a JSON file per country, and the full code (MIT). If you study a country and something looks wrong, open an issue on GitHub. That is how the index gets better.
