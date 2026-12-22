# Does a recent second click help rank two possible returns?

[T02](../current/shared-rhythm.md) · @vezmenov · [#464](https://github.com/DenisSergeevitch/whales2human/pull/464)
· [Plan and revisions](../../experiments/matched-returns-plan.md)
· [Replay](../../experiments/README.md#matched-returns)

**The 1.5× rule failed the frozen test. The test was underpowered.**
Suppose a tag wearer called five seconds ago. Does a companion's
recent second click make this moment stand out among other five-second
waits on the same recording? The boost increased prediction loss in
the early and May panels. On the other seven dates only two returns
had a different cue from any comparison. One helped and one hurt.
The plan required 20 such returns in each panel. The later panel is
inconclusive by that rule. These results cannot rule out a 1.5× effect.

[Overlap](https://github.com/DenisSergeevitch/whales2human/pull/457)
and [first clicks](https://github.com/DenisSergeevitch/whales2human/pull/398)
motivate this test. Following [#425](https://github.com/DenisSergeevitch/whales2human/pull/425)
I wait for a second click. Here I fix wearer, recording and elapsed
time within each comparison. Unlike [#458](https://github.com/DenisSergeevitch/whales2human/pull/458)
the other voice is marked on the recipient's tag. This increases
coverage but makes attribution weaker.

## One hit can have many comparisons

Call the wearer B. At each half second from 0.5 to 9.5 s after a
marked B onset, while no new B onset has appeared, give the next
half second a weight. Start at one.

- Double it when B's previous start interval puts the next onset
  within half a second of the bin center. Halve it if a B click
  occurred in the past quarter second.
- Multiply by 1.5 if any other call became available in the past
  two seconds. Availability starts 100 ms after its second click.
- The proposed rule multiplies again by 1.5 if availability began
  within the latest half second.

B onsets are assumed known. Use intervals with a subsequent marked
B start somewhere on the recording. Compare a bin containing that
next start (a hit) to each bin at the same age where the start lies
further ahead. Both are open on the left and closed on the right.
The probability assigned to the hit is its weight divided by the
sum of both weights. This is a relative prediction given one hit.
It says nothing about unmarked silence or absolute calling rates.
Each weight uses that interval's own history. Which pairs qualify
is determined after the fact.

Take negative log probability, average comparisons per hit, hits
per date, then dates equally. Positive gain means reduced loss.
The [frozen test](../../experiments/matched-returns-plan.md) needed
at least 20 hits with a cue contrast across at least two dates per
panel, ≥.005 nats saved in each panel, positive date omissions and
a win over timing and matching controls. No model was fitted.

| Panel | Comparable hits | Hits with a contrast | Pairs | Pairs helped / hurt | Base loss | Updated | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Early | 429 | 169 | 6,215 | 601 / 300 | .679104 | .681259 | −.002155 |
| Later | 43 | 2 | 99 | 1 / 1 | .735955 | .728985 | +.006970 |
| May | 144 | 61 | 1,266 | 169 / 102 | .699275 | .699572 | −.000297 |

| Date | Hits | Contrast | Gain | Date | Hits | Contrast | Gain |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| 2014-04-16 | 30 | 2 | +.003674 | 2015-04-01 | 3 | 0 | 0 |
| 2014-04-24 | 16 | 4 | −.008670 | 2015-04-07 | 1 | 0 | 0 |
| 2014-04-29 | 1 | 0 | 0 | 2015-04-10 | 13 | 1 | −.004036 |
| 2015-03-02 | 238 | 135 | −.003425 | 2016-04-12 | 12 | 0 | 0 |
| 2015-03-19 | 30 | 12 | −.014940 | 2016-04-24 | 4 | 0 | 0 |
| 2015-03-26 | 80 | 14 | −.000581 | 2016-05-12 | 6 | 0 | 0 |
| 2015-03-31 | 34 | 2 | +.008859 | 2016-05-13 | 4 | 1 | +.052827 |
| 2018-05-20 | 92 | 38 | −.003158 | 2018-05-23 | 52 | 23 | +.002565 |

At five seconds on sw140a sheet 3, rows 13 → 15 had the hit,
7 → 13 the later start. The latter got the boost. Probability for
the hit fell from .400 to .308. In contrast sw143a sheet 7 rows
49 → 51 benefited against nine of ten comparisons at 4.5 s. On
the later S19A dates, the whole positive result depends on rows
3911 → 3913 on May 13. Remove that date and gain is −.000673.

## What the comparison can detect

After [@siriusfreak's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/464#pullrequestreview-6435833425)
I withdrew the recommendation to retire the multiplier. The
[checker](../../experiments/matched_returns_check.py) now reports
three **post hoc** diagnostics using the same returns and controls.

| Panel | Cued hits among contrasts | Expected gain if 1.5× is correct | Whole-set gain | Equal-pair gain | Equal-pair gain after 30 s splits |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early | 30 / 169 | .001449 | −.003636 | +.001821 | −.001326 |
| Later | 1 / 2 | .000811 | +.006752 | −.000516 | −.000516 |
| May | 17 / 61 | .003184 | +.002997 | +.000220 | −.001112 |

**Expected gain.** Keep each observed hit and its controls together.
Suppose the updated weights including the 1.5× boost are exactly right.
Let each member take a turn as the hit, with probability proportional
to its updated weight. Score it against all other members and average
these possibilities with those probabilities. Keep the original hit
and date weights. Even then the early target of .005 nats is about
3.45 times the expected gain. No reassignment can turn two later
sets with a contrast into 20. This is a conditional calculation.
It assumes a calibrated activity baseline and fixes the observed
sets. It gives neither a population power estimate nor an estimate
of the true multiplier. The common two-second activity weight could
itself be wrong for older clicks.

**Whole sets.** For the observed hit, divide its weight by the sum of
all weights in its set. Score once per hit and retain the same date
weights. This changes May's sign. With the original pairwise score,
May's gain is negative both before and after splitting records at
gaps longer than 30 seconds.

**Equal pairs.** Give each pair the same weight across the panel.
All three signs reverse relative to the planned score on the corrected
sections. March 2 supplies 5,064 of 6,215 early pairs and 135 of
169 hits with a contrast. Hits and controls recur across pairs.
Even before separating the March 2 sections, the two early gains
had opposite signs, −.002342 with planned weights and +.002800
with equal pairs. Changing weights explains that reversal. With
the additional local split at gaps above 30 s the early and May
equal-pair gains both turn negative. None of these alternatives
was chosen in advance.

## Can timing or repeated comparisons explain the apparent successes?

Move the half-second availability window one bin earlier or one
bin forward. Keep both bins' base weights fixed. The forward
window can contain events after the hit. It is a diagnostic only.
Separately require identical pace, B activity and two-second A flags.

| Panel | Older gain | Future gain | Matched hits | Matched with contrast | Matched gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early | −.011458 | +.000267 | 361 | 44 | −.004407 |
| Later | +.002632 | −.009978 | 30 | 0 | 0 |
| May | −.005954 | +.005639 | 123 | 18 | +.005342 |

The May matched result is positive on both dates, but only 18
returns distinguish the cue. The future window beats the recent cue
in both early and May panels, although it can include a second click
released after B has already started. A shared exchange or the companion starting in
response to B could produce a local association.
Whole-date sign flips give upper tails 98/128, 64/128 and 3/4
for the original boost with corrected sections. Delete one date
at a time and the ranges are [−.003990, −.000024], [−.000673,
+.008805] and [−.003158, +.002565]. Removing the recording with
most comparable hits yields −.002728 (sw061b003), +.006970
(sw103a002_11740) and +.003411 (sw140b sheet 25).

**After scoring**, how much could any single boost of at least
one save? For a control to hit baseline weight ratio r and a hit
minus control exposure difference d, loss at log boost z is
`log(1 + r exp(−dz))`. It is convex in z. Check zero and locate
the derivative root if an increase can help. A direct search over
the multiplier confirms each bound. The early optimum is no boost.
May peaks at 1.201× and saves only .000693. The later optimum
21.02× saves .022425 but depends on the same two contrasts.
The bound is conditional on the specified bins, weights and sample.

## Where the cases came from

Exploratory reuse of [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings).
All three panels are sensitivity analyses on previously examined
dates. [#425](https://github.com/DenisSergeevitch/whales2human/pull/425)
already fitted timing features released at click two plus 100 ms
on overlapping data. Its fit did not supply the fixed 1.5 factor.
[#439](https://github.com/DenisSergeevitch/whales2human/pull/439),
[#448](https://github.com/DenisSergeevitch/whales2human/pull/448)
and [#458](https://github.com/DenisSergeevitch/whales2human/pull/458)
also used overlapping recordings. The date split here gives no
independent confirmation.

Choose the tag with most wearer labels per S19A date. Use the
27 launch sheets for May. Drop twelve lacking the two binary
roles (275 rows), then sw140b 27 and sw143a 8 (116 rows). The
other role can pool animals. No inter-animal distance or hearing
is established. Missing marks, reflections and retrospective
annotation can affect both roles.

Flag cross-tag equal-length calls matching every gap within 2 ms
if either has a wearer label. Flag both sides of any cross-role
click coincidence within 2 ms on the recording. Require positive
complete gaps. The first reader stopped at S19A row 396 before
scoring. Its 54 declared clicks exceed the stored columns. It
remains in order as a blocked start. These checks use full calls.

| Flow | Early | Later | May |
| --- | ---: | ---: | ---: |
| Recording keys retained | 103 | 52 | 13 |
| Other tag rows omitted | 530 | 332 | — |
| A / B rows | 1,507 / 955 | 381 / 228 | 171 / 196 |
| Flagged A / B | 138 / 206 | 61 / 75 | 0 / 1 |
| First B / last remaining B | 82 / 78 | 37 / 34 | 13 / 13 |
| Blocked previous, current or next B | 278 | 91 | 1 |
| Next B beyond 10 s | 42 | 4 | 21 |
| In range / lacking comparison | 475 / 46 | 62 / 19 | 148 / 4 |
| Eligible half-second bins | 4,885 | 648 | 1,713 |

Four early bins had a flagged A release and were excluded. None
had a hit. Beyond-ten-second returns can supply comparisons while
still at risk. There were no returns at or before 0.5 s among
eligible triples.

**Recording correction after scoring.** The first replay used
the literal S19A key `sw061b00`, yielding 430 hits, 194 with a
contrast, 9,952 pairs and −.002342 gain. As @Waland2 documented
in [#366](local-turn.md), this key joins different sections.
Matching starts within 0.1 ms to [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
assigns 74, 724 and 40 rows to sections 002, 003 and 004. The
tables use these sections. Splitting again at consecutive onset
gaps above 30 s leaves 421, 43 and 139 comparable hits with gains
−.002193, +.006970 and −.001906. A separate [checker](../../experiments/matched_returns_check.py)
shares input decoding and section keys, rebuilds flags, enumerates
from actual return times and matches every pair and loss summary.

A further test needs independent, continuously annotated wearer
records, with comparable recent activity on both sides and evidence
for the origin and arrival time of each companion call.
