# Expert review guide

Rajamandala scores every country's ties to China (and, like for like, to the United States)
from 2000 to 2024. Before the paper, we ask 3-5 people who know international relations,
Chinese foreign policy or composite indices to look at it critically. This guide is what to send them.

**Time needed:** about 45 minutes. **Live site:** https://pponetwothree.github.io/rajamandala/
**Code and results:** https://github.com/PPonetwothree/rajamandala

## What to read

1. The README sections "The 8 dimensions", "Results so far" and "Data decisions".
2. `docs/DATA_DICTIONARY.md`: every indicator, its source and coverage.
3. `analysis/results/11_validation.md` and `12_case_studies.md`: how the index compares with the
   Pardee FBIC index and with known events.
4. On the site: the ranking (2021) and the profile of one or two countries you know well.

## Questions

**Face validity**
1. Look at the 2021 top 20 and the 2024 China-versus-US map. Which placements surprise you? For the
   countries you know best, is the rank or the lean wrong, and why?
2. Is anything missing that you would expect to drive Chinese influence (e.g. elite networks,
   policing or surveillance cooperation, party-to-party ties, media ownership)?

**Construction**
3. The index averages 8 dimensions with equal weights after converting every indicator to a
   percentile rank within its year. Would you weight any dimension more or less? Is percentile
   ranking appropriate, given that it measures position among countries rather than absolute ties?
4. Several indicators are proxies: ports and technology come from Chinese-financed projects in
   AidData; soft power measures China's effort (visits, media deals, Confucius Institutes, students),
   not its success. Are these acceptable, and what better sources exist?
5. The China-versus-US comparison uses six matched indicators (trade both ways, FDI, arms share,
   UN vote agreement, memberships). Is this a fair like-for-like comparison? What would you add on
   the US side (we already know AUKUS and the Quad are missing)?

**Findings**
6. Result 7 (an instrumental-variable test) and result 4 (synthetic controls) conclude that Chinese
   loans follow alignment and recognition but do not move UN votes. Is the identification convincing?
   What would most change your mind?
7. Result 6 describes China's UN voting bloc narrowing to a hard core by 2024. Does that match your
   reading of UN voting?

**Anything else** you would want fixed before this is published.

## How to reply

Comments in any form. Mark each one *must fix*, *should fix* or *suggestion*; replies are logged in
`docs/REVIEW_LOG.md` with what was changed.
