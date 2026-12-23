# Does an entrance buy the first caller another 10 ms?

[T02](../../theories/current/shared-rhythm.md) · @Dmitlaw with OpenAI Codex · 22 December 2026

[Entry half](../../theories/failed/entry-half.md) tested click **three**
on the same seven development dates, and [#448](../../theories/failed/interleaved-start.md)
used A1 **before** B1 on overlapping Dominica and May recordings.
Here B starts first. If A's **first** marked click interrupts B, adding
10 ms should predict B2 better than making the identical adjustment in
another opening still waiting at the same age without that entrance.
A long interval simply offers more room for entry. In particular, if B
is already late, an extra wait might help even at a fictitious entrance.

This is exploratory. I saw those reports, [#439](../../theories/failed/lone-arrival.md),
[#398](../../theories/current/first-beat.md) including its March 31 examples,
[#1532](../../theories/failed/gap-payback.md), the log, open PRs and input
inventories (headers, dates, roles, record and row counts). No new scores.
[#1701](https://github.com/DenisSergeevitch/whales2human/pull/1701)
uses paired views to look for missing marks. This test needs only one
recorder and scores the wait itself. No fitting, reserved data or claim
of new animals.

## Recordings

Check every file against [inputs.sha256](../inputs.sha256) before parsing.
Use Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment),
one view per date. Read each exact Tag and REC separately, starting at its
first listed onset. Keep every other tag, S01, S06 and reannotations or clips
with its field date and out of the forecast. Use the [register](../../tools/encounters.csv)
for dates, including alternate month spellings. Exclude unknown dates.

| Panel | Date and selected tag, in order |
| --- | --- |
| Primary | 2014-04-16 106a, 04-24 114b, 04-29 119a, 2015-03-02 061b, 03-19 078a, 03-26 085a, 03-31 090a |
| Later, already used elsewhere | 2015-04-07 097a, 04-10 100b, 2016-04-12 103a, 04-24 115b, 05-12 133a, 05-13 134a |
| May, separately | 2018-05-20 140a/b, 05-23 143a |

Primary views follow [#1344](../entry-half-plan.md). Later use the tag
with more focal rows where there are two. Following the three-day caution
in [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654),
omit both April 1 tags next to March 31. Group April 7/10, May 12/13 and
May 20/23 within their years. The two May 2018 dates count as **one**
group. The groups need not separate whales or units.

Use Gubnitsky et al. [S04](../../SOURCES.md#s04-may-recordings), the 27
[launch](../launch-files.txt) sheets, excluding the overlapping 140b 19,
21 and 26 by construction. As in [#439](../lone-arrival-plan.md) omit
140b 27 and 143a 8 for doubtful attribution and 140b 7, 8, 28, 30, 31, 33,
36 and 38 for absent roles. Each remaining Sheet1 stands alone. Take
nonempty arrival times from column five on. In S19A take TsTo and accumulate
the first nClicks−1 positive ICI1…40 in column order. Use integer ns,
rounding each seconds field to nearest (ties to even), with zero clock
offset. Count single marks as starts. Never infer a missing click.

## Prediction at the first new start

1. B means Focal 1 and A any Focal 0. These are retrospective mark labels.
   Pool A starts, never pool record clocks. For each B1 at time t require
   a previous B start in [t−30 s,t). Take the latest up to three in that
   window, breaking time ties by ascending source line (header 1). Require
   all their second marks strictly before t. Let m be their median opening
   gap (average the middle two). Count A and B starts separately in
   [t−5 s,t) for recent activity. Veto a mark of any other row within
   ±2 ms of t, a tie for B1 or another B start through the decision.
2. Take the first A start strictly after t. Require exactly one at that
   time, age e in **[25,500] ms**, and no B2 yet at t+e. Abstain on earlier
   entries, ties or an elapsed B2. Issue immediately at t+e. Those limits
   separate near-simultaneous starts and restrict the question to the
   opening half second. Do not require A2, a final length, or more marks.
   The target is time to the next listed click in this B row, with no
   later cutoff. Report absent B2 as missing follow-up after assignment.
3. Forecast B2 at max(m,e) ms from t (history) or 10 ms later (delay).
   This is a fixed, audible-clock scale comparison, about the 3% step of
   [#439](../lone-arrival-plan.md) for a 333 ms opening. It assumes no
   particular reaction time. At each real entry find another B1 in the
   same record within 60 s either way, satisfying step 1 and still waiting
   for B2 at exactly e, **without** any A start in (0,e] from that B1.
   Allow later A starts. Require the larger m ≤1.2 times the smaller.
   Minimize, in order, the sum of absolute differences in the two recent
   counts, absolute m difference, absolute start distance and source line.
   Match before reading future marks. Reuse allowed, one pair per entrance.
   Unmatched entries get a separate count. This is a retrospective
   comparison. Each forecast uses only its own prefix.

## Decision and challenges

Loss is absolute error in ms. Gain = history loss minus delayed loss.
Primary score = mean gain at real entries minus mean gain at their
matched fictitious entries, averaging complete pairs within each group
then groups equally. Display individual misses, ties and wins, each
date, group omissions, and an exact one-sided sign-flip tail over all
group contrasts (include ties). This is a symmetry check, not a random
assignment. Show the real gain and contrast separately in the later and
May panels without any changes.

Require ≥20 complete pairs on ≥4 primary dates or call it inconclusive.
With that support retire the 10 ms prediction if real gain or contrast
is ≤0. To keep it as a candidate require both ≥1 ms (a tenth of the
step), sign tail ≤.05, positive contrasts on every primary group deletion
and in both challenges below, and positive real gain and contrast in
each later panel on ≥5 pairs apiece. All other outcomes are inconclusive.
A miss cannot exclude a smaller or differently timed response.

- Remove pairs where either median deadline has already passed or is due
  at e. Separately show these overdue cases and the contrast on the rest.
- Without rematching, remove pairs with any other row's mark within 2 ms
  of either B2 or of the real A1, B openings on different tags of the
  same day with equal count ≥4 and all gaps within 2 ms (compare both B
  targets with all focal rows on other views in the input, ignoring
  excluded sheets), or real A and B first gaps within 2 ms. Also show
  the two checks combined and remove repeat B targets greedily in record
  name, real t, line order. These full-row screens are audits only.

Check for a difference before entry using m and recent activity. Mask
all arrivals after issue to verify unchanged decisions. Recount matches
and gains independently. A clock on one recorder cannot settle direct
paths, echoes, attachment or who heard a sound. No mark means no listed
start, never silence. This test concerns annotated timing only.

Run with Python 3.11+ and xlrd 2.0.2, D holding S19A and S04 as in the
manifest. `python3 -IB experiments/second-click-delay/score.py "$D"`
will report the flow and errors including line locators.

## Implementation notes, 22 December 2026, still before scoring

[T02 · #1703](https://github.com/DenisSergeevitch/whales2human/pull/1703).
Use decimal seconds as read (shortest round-trip text for numeric
worksheet cells). If a gap vector runs short, use the recovered prefix.
Treat any nonincreasing worksheet times as an input error. A start by a
second B row in [t,t+e] vetoes that opportunity. Absence of the first
later A by 500 ms, including no later A at all, is one abstention
category for real entries. It does not prevent use as a comparison.
Do not drop an opening based on marks after its own decision when
building a control pool. Verify the full choice by redoing each match
from prefixes cut at the appropriate age for each potential B row.

In the duplicate screen, compare reconstructed gap vectors, using
inclusive limits throughout. Skip blank Focal values. Run the disjoint
target check separately on complete pairs, declining a pair if either B
row has already been used, regardless of side. Report precursor
differences as the signed real minus control differences in m and both
counts. "Positive in both challenges" refers to the on-time and
mark-screened subsets separately. An empty subset cannot pass.

## Temporal check, 22 December 2026, before the first data run

A synthetic example exposed a dependency. A short real opening could
lower a later control's median enough to lose the match. The real
forecast cannot see B2, but retrospective inclusion could depend on it.
Keep the original analysis. As a sensitivity only, rematch using B starts
strictly **earlier** than the real B start, with all other rules unchanged.
Also show the pairs in that check with control B2 strictly before real B1.
That last filter is a follow-up audit. Neither check can rescue a failure.
