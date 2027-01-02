# Plan: does T-1650, one rhythm for calls of five and six clicks, hold outside the Pacific?

@NikitaZhidkov, prepared with Claude Code (Claude Opus 5.6) · 24 December 2026 · written before any group's fives were compared with its sixes · [program](five_six.py) · [its trial on made-up worlds](control.txt)

## Question

Sperm whales call in short groups of clicks, codas. [T-1650](../../theories/current/count-rhythm.md) looked at 62 Pacific encounters. Where whales ended their five-click codas on a longer gap than is usual for their clan, they ended their six-click codas on a longer gap too: link **+.62** (+.40 to +.77). A clan is a set of whale families that share a dialect.

That result stands as "support, exploratory", rests on one table of one ocean, and its page says new encounters are needed. Does it hold in groups of whales recorded by other teams in two other seas?

**Closest results.** T-1650 itself. [T-1709](../../theories/current/accent.md) asked whether a group's speed and gaps carry over between *all* lengths from four to ten clicks. For the last gap it found +.64 between Pacific clans, but only +.11 for eight Dominica units and +.04 for nine Greek families, averaged over many pairs of lengths and halves of the data. It never scored fives against sixes alone. **No recording is shared** with T-1650. For nine Caribbean groups it gives +.14 for the last gap, clans left in. With T-1709 we share the tables, and up to 21 of our 30 groups.

## What was already seen

- The T-1709 numbers above. They lean against a strong link, so this is not a blind test for those 21 groups. Nine groups were not in it: `14`, `8`, `DD`, `7-18`, `20-Y`, `21`, `22`, `EE`, `H`.
- Counts of codas, dates and groups, the published clan of each group, and how widely group means spread, for fives and for sixes apart.
- **Not seen:** fives and sixes of the same group side by side. The trial runs deal the sixes out to other groups of the clan first. One dry run of the scoring code printed such dealt-out group means with their numbers of codas, from which a patient reader could piece real pairs together. We did not, and the rules below were fixed before it.

## Two explanations and what each predicts

| | Link expected here |
| --- | --- |
| Whales that call together share a manner that covers both lengths, as strongly as in the Pacific | about **+.55** |
| The Pacific link came from its few odd encounters, its places or luck | about **0** |

+.55 and not +.62, because our group means are noisier. From the spread of group means and the noise of sampling, 91% and 68% of the spread is real here, against 91% and 87% in the Pacific.

**A third way to a link** is a marking error. If a click is added to a five, it becomes a six that keeps the rhythm of the fives. Here fives outnumber sixes about nine to one, so this matters more than in the Pacific. Rule 4 deals with it.

## Data

| Table | Version | Used |
| --- | --- | --- |
| Caribbean, [S28V](../../SOURCES.md#s28v-caribbean-repertoires), Vachon and others 2022, CC BY 4.0, sheet `FULL` | SHA-256 `0fbb7f49…ff63c8` | 23 groups |
| Greece, [S782M](../../SOURCES.md#s782m-mediterranean-dialects), Hersh and others 2026, CC BY-SA 4.0, analyzed codas | SHA-256 `67148f6e…ebe2d71` | 7 families |

**Rows.** Codas of 4 to 7 clicks whose number of positive gaps is the click count minus one. A coda whose every gap is within 2 ms of an earlier coda of the same table, date and length is a second copy and is left out.

**Groups.** In the Caribbean the label in `FVUnit`. Units F and U merged, so F, U and F-U are one group. T, V and T-V are one, and 7, 18 and 7-18 are one. Other mixed labels, unknown groups and unit 12 (the only one of clan EC3) are left out. In Greece the named family (`socunit`) in rows of the fast dialect, without the labels that contain `UNK`.

**Clans.** Colours of figure 1 in [the paper](https://doi.org/10.1098/rsos.211737). EC1: 14, 7-18, 8, A, D, DD, F-U, J, N, R, T-V. EC2: 15, 16, 20-Y, 21, 22, 4, 5, EE, H, K, P, X. Greece is the third stratum.

**Who counts.** A group with 10 fives and 10 sixes or more, the bar of T-1650. That gives **30 groups: 11, 12 and 7**. One group is one point, however often it was met, because its days hold the same whales. T-1650 had no names and used encounters.

## Measure

As in T-1650. For each coda, the log of the last gap over the mean of its earlier gaps. This does not depend on speed. Average it over a group's fives and over its sixes, take off the clan means, and correlate the 30 pairs. Chance: 19,999 random deals of the sixes among groups of the same clan, two-sided. The 95% interval is Fisher's, with 30 − 3 − 2 = 25 in the root.

## Decision

1. **Link.** Positive with p ≤ .05.
2. **Same team.** Positive with p ≤ .10 when groups are dealt only inside clan *and* period: up to 2018 (mostly the Dominica project) or from 2019 (mostly the island surveys). Other people marked the clicks.
3. **No single group.** Without any one group at least half of the link stays.
4. **Beyond extra clicks.** Above the 95th percentile of worlds without a link in which 2.7% of calls carry an extra click. That is the share of calls whose click count differed between two tags off Dominica ([T-1554](../../theories/current/missed-click-slope.md)). The limit comes out near **+.45**.

| Reading | When |
| --- | --- |
| **HELD** | All four |
| **NOT HELD AT THE PACIFIC SIZE** | Rule 1 fails and the 95% interval ends below +.55 |
| **UNDECIDED** | Anything else |

## Can the rule tell the explanations apart?

600 made-up worlds each, built from the real group means with the sixes dealt out. All group sizes, clans and spreads are kept.

| World | HELD | UNDECIDED | NOT HELD at the Pacific size |
| --- | ---: | ---: | ---: |
| No link | 1.0% | 12.3% | 86.7% |
| Link .30 | 18.8% | 49.0% | 32.2% |
| Link .45 | 49.8% | 45.7% | 4.5% |
| **Link .55, the Pacific size** | **78.5%** | 20.8% | 0.7% |
| Link .65 | 98.5% | 1.5% | 0% |
| No link, 2.7% of calls with an extra click | 5.3% | 33.3% | 61.3% |
| No link, 5% of calls with an extra click | 7.8% | 44.0% | 48.2% |

False alarms stay near 1%, and near 5% with the planted marking error. Missed clicks make no false link (mean at most +.03).

## Shown without a vote

Each clan alone, without Greece, the nine groups T-1709 did not score against the rest, no clan means taken off, meetings (dates of one group at most two days apart) and meetings as T-1650 joined them (dates of one clan), sixes left out that could be an own five plus a click, fives and sixes from different dates of a group, other pairs of lengths (4 and 5, 6 and 7, 5 and 7), and every group's two means.

A test turned round in time has no meaning here, since neither length comes first.

## What it cannot show

- Whether one whale or the whole group sets the manner. Too few named whales have ten sixes.
- What the rhythm means or whether a listener notices it.
- Anything about the Pacific result itself. If it does not hold here, it may still be true there.
- Clans were named from whole repertoires, fives and sixes included.
- A real link of .30 would most likely end as undecided.

## How this question was chosen

We first looked for a broader count: how often first positive results of this project were tried on other recordings. From the questions of the [log](../../LOG.md) we found fewer than the 25 we had asked for, so we stopped. This is one positive result about calls that had not been repeated.
