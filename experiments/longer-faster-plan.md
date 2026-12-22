# Plan: are longer codas faster everywhere, or only in some dialects?

Prepared with Claude Code (Claude Opus 5.6) · exploratory · reused recordings · committed before click count was
compared with tempo in any group.

In human languages longer words tend to be built of shorter parts (Menzerath's law). Bond (2026,
[doi:10.64898/2026.03.11.711226](https://doi.org/10.64898/2026.03.11.711226)) reports it for sperm whales. Codas with
more clicks had shorter gaps, Spearman −.269 over 8,719 codas, called "a modest but robust" linguistic universal.
All of them come from Dominica. Days, units and two clans were pooled, and the preprint itself asks for a test that accounts for this.

The idea comes from Youngblood (2025, [doi:10.1126/sciadv.ads6014](https://doi.org/10.1126/sciadv.ads6014), read at
[Europe PMC](https://europepmc.org/article/PMC/PMC11797547)), who tested 16 whale species. Its sperm whale data include S02 and two Caribbean
tables, so our recordings overlap with both studies. Its main text does not discuss clans for this law and says that individual identity was not modelled.
The Mediterranean table is not among its sources.

| Explanation | What it predicts |
| --- | --- |
| A general rule of how codas are built | Within a day, longer codas are faster in nearly every clan and sea. |
| Dialect | Each clan has its own set of forms. Longer codas are faster in some clans and slower in others. |

**What we knew before.** The published −.269, the number of codas per clan, date and click count, and that some Pacific clans
were named after their rhythms (Rapid Increasing, Slow Increasing, Short, Four-Plus). We had not seen tempo by click count.
We searched this repository and the text of nearly all its pull requests for the law, its names and the idea in other words, and found no test.

## Data

| Source | Groups |
| --- | --- |
| [S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` | clans EC1, EC2 |
| [S02](../SOURCES.md#s02-pacific-codas) version 2 | clans REG, SH, FP, PALI, PO, RI, SI |
| [S28M](../SOURCES.md#s28m-mediterranean-dialects) raw codas | Balearic (BAL), Hellenic (HEL) |

Codas of 3 to 10 clicks, as the Mediterranean table has no others. The number of positive intervals must equal clicks minus one.
Rows without a clan or a full date are left out.

## Statistic

For each group and date, **b = slope of ln(mean gap) on ln(clicks − 1)**. b = 0 means the tempo does not depend on length.
b = −1 means every coda lasts equally long, however many clicks it has. A date counts with at least 20 codas, 5 of which differ
from its most common click count. A group needs 8 dates. Dates weigh the same. p is a two-sided sign-flip test over dates
(20,000 draws), Holm-adjusted over the groups.

## Decision

- **General rule supported:** b < 0 at adjusted p ≤ .05 in at least 80% of the testable groups and b > 0 at that level in none.
- **Dialect:** at least two groups with b < 0 and at least two with b > 0, all at adjusted p ≤ .05.
- **Unresolved:** anything else.

## Fixed secondary checks

- Repeat the published correlation first. Then the same pooled correlation for each group.
- **Clans were defined by their codas.** So we repeat the test for places instead of clans in S02 (places with 8 dates).
- Without five-click codas. Spearman within the date instead of the slope. Without the last gap of each coda, as a long final gap is its own form.
- Between dates of one group, what share of dates agrees with the group's sign.
- **Can the test see a law?** Shuffle tempo among the codas of each date, then plant b = 0, −.1 and −.2. 40 worlds. This runs before the real score.

**Result of that check:** b = 0 gave no false group in 40 worlds. b = −.1 gave "general rule" in 9 of 40, with 6.4 of 10 groups found.
b = −.2 gave it in 40 of 40. Ten groups are testable. EC2 has too few dates.

## Limits fixed in advance

Codas are not independent within a day. A coda type is a fixed form, so the law can only act between types. Recordings are
reused and the caller is unknown. Nothing here concerns meaning.
