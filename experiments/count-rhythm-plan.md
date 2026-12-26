# Plan: do five-click and six-click codas of one encounter share a rhythm?

**Exploratory structure work, not a held-out test.** Every row of this table has been read by many earlier pages. The link asked about here had not been computed by us when this plan was committed · @yesetsissenov, prepared with Claude Code (Claude Opus 5.6) · [program](count_rhythm.py) · [output on shuffled data](count-rhythm-development.txt)

**Question.** Whales choose how many clicks a coda has and how the clicks are spaced. When the fives of an encounter lean toward a long last gap, do its sixes lean the same way, beyond what the clan explains? This is about how codas are built. It says nothing about meaning or listeners.

## What is known and what is new

- [Hersh et al. 2022](https://doi.org/10.1073/pnas.2201692119) report that most clans show "rhythmic 'motifs' in their identity codas". The nine identity codas of the Regular clan all have evenly spaced clicks. So a shared rhythm across click counts **between clans** is published. The paper sorts codas into types separately for each click count.
- [Sharma et al. 2024](https://doi.org/10.1038/s41467-024-47221-8) describe codas as combinations of rhythm, tempo, rubato and ornament. Their rhythm classes already contain the click count.
- We found no published test **inside clans**. The search covered abstracts and open texts only. Rendell and Whitehead 2003 and Weilgart and Whitehead 1997 were not read in full.
- Here: [T-1388](../theories/current/last-gap.md) links the last gap to the opening of the same coda. [T-1298](../theories/current/longer-faster.md) and [#1460](../theories/current/pacific-form-tempo.md) compare tempo, not rhythm, across counts. [T-867](../theories/current/six-deletions.md) and [T-873](../theories/current/shared-order.md) compare parts of sixes with fives. [T-269](../theories/current/tempo-following.md), [T-251](../theories/failed/count-direction.md) and [T-1034](../theories/current/ornament-change.md) concern replies. None asks whether encounters share a rhythm across counts.

## Data and unit

[S02](../SOURCES.md#s02-pacific-codas) version 2, row rules of T-1298, later exact copies on one date dropped: 22,068 codas of seven clans. Type labels are not used, because they were made with rhythm in mind.

The unit is an encounter: dates of one clan at most 2 days apart. It needs 10 or more fives and 10 or more sixes, in a clan with at least three such encounters. That leaves **62 encounters in six clans**, 6,022 fives and 2,618 sixes. S02 names no whales, so one whale may give most codas of an encounter. A link would then be a whale's style and not a group's.

## Measure

For each coda, the log of the last gap over the mean of its earlier gaps. This does not change with tempo and exists for every click count. Average it over the fives and over the sixes of an encounter. Take clan means off both. The link is the correlation of what remains.

**Chance:** 19,999 shuffles of encounters inside clans, two-sided.

## Controls, run before the score

- With no link the test passes in 4.6% of 1,000 worlds. A planted link of .40 is found in 67% and .50 in 91%. About **.45 is needed for 80%**. Smaller links can be missed.
- A missed or extra click moves a coda to the other count and carries its rhythm along. That alone makes a link. [#1554](https://github.com/DenisSergeevitch/whales2human/pull/1554) measured wrong counts below 5% off Dominica. At 5% the false link is +.04 to +.09, at 20% up to +.29.

## Reading, fixed now

"Shared rhythm beyond clan" needs a positive link and all of these. Otherwise the page names what failed.

1. p at most .05.
2. The same after leaving out any one encounter.
3. The same after leaving out any one clan.
4. The same when encounters are shuffled only inside clan and place (41 encounters).
5. The same when dates up to 30 days apart are joined, since one group may be met twice (45 encounters).
6. The same with the tempo of both counts taken off.
7. Above the 97.5th percentile of worlds with no link and 5% wrong counts, for each of four kinds of error. Rates of 10 and 20% are shown.

If p is above .05, "no link shown", with the 95% interval and whether it leaves room for .45. That is not a refutation.

**Strongest rival:** clan labels were made from whole repertoires. An encounter that mixes two clans, or a group with the wrong label, shifts fives and sixes together. Tests 3 and 4 limit this and cannot exclude it.

**Shown, no part in the reading:** first gap, unevenness, tempo, last gap of fives against first gap of sixes, and other pairs of counts.

## The second question, not tested here

Are boundaries between coda types real gaps, or cuts through a continuum? Clustering leaves gaps by itself. A fair test takes two neighbouring types inside one clan, plants one smooth cloud of the same size and spread, clusters it in the same way, and compares how empty the middle is. Encounters are redrawn, and each is left out once. Pooled clans would make false valleys.
