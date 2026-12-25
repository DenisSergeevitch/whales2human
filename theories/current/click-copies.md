# Can a coda clock tell whose search clicks two tags both list?

@aklto with Claude Code · 2026-12-25 · branch `hear-who-click-copies` · exploratory, reused recordings

**Insufficient, by the frozen rule. The progress bar does not move.**
On two Dominica tag pairs the click table
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) lists
the same search clicks for both wearers: 446 clicks on 31 March 2015
(090a/b) and 471 on 29 April 2014 (119a/b), 2.0–3.0 % of each list in the
covered time. At least one of the two credits must be wrong each time, and
both are wrong if an untagged whale made the clicks. *(Replaced after review:
"One of the two credits must be wrong each time.")* A clock taken
from codas matched on both tags (no click list involved) puts every shared
train within the clock's error: lags −3.4 to +0.8 ms against an allowance
of 14.5 ms, and +10.1 to +13.2 ms against 30.6–33.8 ms. So arrival order,
with the clock as planned, cannot say which wearer made any of them. On
119a/b the coda offsets themselves split into clusters as far apart as the
signal ([after review](#added-after-independent-review-post-hoc)). On 19 March
2015 no train is shared. With the two lists covering whole dives, **on 090a/b
and 119a/b shared trains appear only when the two wearers are within about
17 m in depth** (25 of 71 covered blocks within 10 m, 1 of 200 at 10–50 m,
0 of 458 at 50 m or more; consecutive blocks are not independent, and the
frozen rule does not exclude small fragments). *(Replaced after review:
"(25 of 137 … 0 of 746 at 50 m or more, over the four pairs …)". The 078
blocks have no positive control.)* They are
joint descents from 160 to 530 m. In 16 of the 26 shared 30 s blocks the two
lists are identical.

[Plan as first committed](https://github.com/aklto/whales2human/blob/8b0efa8a0/experiments/hear-who-copies/plan.md) (`8b0efa8a0`; the [current plan](../../experiments/hear-who-copies/plan.md) adds two dated coding notes) ·
[Review check](../../experiments/hear-who-copies/review_check.py) ([output](../../experiments/hear-who-copies/review-check-output.txt)) ·
[Scorer](../../experiments/hear-who-copies/score.py) ([output](../../experiments/hear-who-copies/output.txt), [allowance doubled](../../experiments/hear-who-copies/output-e2.txt)) ·
[Clock table](../../experiments/hear-who-copies/clocks.tsv) ·
[Post hoc checks and independent recount](../../experiments/hear-who-copies/posthoc.py) ([output](../../experiments/hear-who-copies/posthoc-output.txt)) ·
[Replay](../../experiments/README.md#click-copies)

## Why this test

Stage 1 needs a caller for each call. For usual (search) clicks the
working rule is the wearer list of S429C (Marques et al. supplement; Dominica
Sperm Whale Project tags). [T-1284](../failed/sonar-on.md) found that this
table sometimes lists one whale's clicks on two tags, and
[T-1338](click-maker.md) named the maker from the rhythm of the two lists.
On a Norway pair it checked the rhythm rule against arrival order, but with
a clock fitted to the shared clicks themselves, and it asked for "a clock
from another source". On the Dominica pairs such a clock exists: codas
annotated on both tags in [S19A](../../SOURCES.md#s19a-retagged-deployment)
(Assayag, Gero, Paradise and Diamant) match within 2 ms on every interval.
The match reads no label. The plan's idea was that foraging whales are often
hundreds of metres apart in depth, so a click shared at such a gap would
arrive tens to hundreds of milliseconds earlier at its maker's tag. That is
far above the clock error. [T-877](depth-credit.md) could not try this with
codas, because no coda was annotated on both tags at a depth gap of 15 m or
more. The click lists cover whole dives on both tags, so here coverage is
not the limit.

*Post hoc:* the plan's list of related work named neither T-1284 nor
T-1338. Both were found while writing up, after the score. This study
measures the same double listings. What is new is a clock that does not come
from the clicks, and the count by depth gap with full coverage.

## Clocks (label-free, from codas)

Matched codas have equal click counts (≥ 3), every interval within 2 ms, an
offset within 5 s of the pair's mode, and are one-to-one. The offset is `TsTo`
on the first tag minus `TsTo` on the second. A line is fitted when the
matches span at least an hour on the second tag; otherwise the median is
used.

| Pair | Date | Matched codas | Span (s) | Clock | Drift (ppm) | Residual (ms) | Offset range (s) |
| --- | --- | ---: | ---: | --- | ---: | ---: | --- |
| 090a/b | 31 Mar 2015 | 176 | 28,614 | line, a = 1449.8271 s | −5.65 | 1.50 | 1449.6454–1449.8057 |
| 119a/b | 29 Apr 2014 | 75 | 2,530 | constant 1870.1607 s | — | 6.85 | 1870.1469–1870.1732 |
| 078a/c | 19 Mar 2015 | 9 | 153 | constant 2466.8383 s | — | 27.78 | 2466.8277–2466.8862 |
| 078b/c | 19 Mar 2015 | 4 | 17 | constant 1242.6144 s | — | 1.18 | 1242.6128–1242.6157 |

These counts and offsets agree with [T-1940](cross-view-callers.md), which
uses the same matching. The S429C times are on the same tag clocks. Shared
trains sit within 13 ms of the coda clock, and two decoy shifts of the
second tag (+97.3 s, −61.7 s) find no shared block on any pair.

## Results (frozen)

A shared block is a 30 s block, with at least 10 clicks on each list, in
which at least K = 6 clicks of tag A (and at least 30 % of the smaller list)
have a tag-B click within one 2 ms lag window, at lags up to ±0.8 s. K was
chosen on 090a/b, where the decoy count was 0 for every K in the grid. The
allowance is `e = 10 ms + 3 × residual + 10 ppm × distance from the coda span`.

| Pair | Role | Covered blocks | Shared blocks (bouts) | Clicks in shared trains, share of list | Lag range (ms) | Allowance e (ms) | Decided | Largest depth gap |
| --- | --- | ---: | ---: | --- | --- | --- | ---: | ---: |
| 090a/b | development | 442 | 14 (3) | 446: 2.1 % of A, 2.0 % of B | −3.41 to +0.76 | 14.5 | 0 | 16.7 m |
| 119a/b | held out | 287 | 12 (1) | 471: 3.0 % of A, 2.9 % of B | +10.13 to +13.15 | 30.6–33.8 | 0 | 6.9 m |
| 078a/c | held out | 423 | 0 | 0 | — | — | 0 | — |
| 078b/c | held out | 121 | 0 | 0 | — | — | 0 | — |

**Frozen verdict: insufficient** (0 decided blocks on the held-out dates;
5 were needed). Both held-out dates read "inconclusive". The depth check (C6)
had no decided block to test. Doubling the allowance, a planned
sensitivity, changes nothing. Stage 1 "settled" needed "credits hold" on both
held-out dates and at least 10 decided blocks at a depth gap of 50 m or more,
so it **did not pass**.

The planned error-rate measure counts only credits that arrival order proves
wrong, so it reads 0. That does not mean the credits are right. Each of the
917 double-listed clicks carries one wrong credit, so the wearer lists are
wrong for at least 2.0–3.0 % of covered clicks on these two pairs. Which
list holds the wrong credit is unknown.

## Post hoc checks (after the score; not gates)

- **Depth gap and co-listing** ([P1](../../experiments/hear-who-copies/posthoc-output.txt)).
  Shared blocks out of covered blocks, by depth gap at the block:

  | Pair | < 10 m | 10–50 m | 50–150 m | ≥ 150 m |
  | --- | ---: | ---: | ---: | ---: |
  | 090a/b | 13 / 33 | 1 / 115 | 0 / 200 | 0 / 94 |
  | 119a/b | 12 / 38 | 0 / 85 | 0 / 90 | 0 / 74 |
  | 078a/c | 0 / 44 | 0 / 140 | 0 / 148 | 0 / 91 |
  | 078b/c | 0 / 22 | 0 / 50 | 0 / 20 | 0 / 29 |

  Both lists have at least 10 clicks in every covered block, so a missing
  share at a large gap is not a gap in coverage. It means neither detector
  listed the other tagged whale's clicks then. That fits wearer lists that
  reject distant clicks. It cannot say whether the lists reject a loud
  companion close by, which is when the double listings happen.
- **When and where** (P2). All 26 shared blocks fall in three joint
  descents on 090a/b (216→466 m) and one on 119a/b (161→529 m). The two tags
  are within 0.1–8.7 m in depth, except one block at 16.7 m.
- **Whole lists copied** (P3). In 16 of the 26 blocks each list holds
  exactly the shared train. The other whale's own clicks are on neither list,
  so one wearer was silent, or its clicks were not detected. At the edges of
  some bouts (090a/b at 6,060 s, 21,690 s and 30,000 s; 119a/b at 4,830 s) the
  lists part, with 13–41 clicks outside the shared train on one or both.
  That is where the rhythm rule of T-1338 would look.
- **Loose screen** (P4: any 2 ms lag window with at least 4 tag-A clicks,
  no share rule). At gaps of 50 m or more, real and decoy counts are
  similar: 30 against 18.5 and 9 against 8.5 on 090a/b, 23 against 21 and
  5 against 9.5 on 119a/b, 45 against 33.5 and 19 against 15 on 078a/c,
  3 against 2.5 and 6 against 4 on 078b/c. The small excess on 090a/b and
  078a/c at 50–150 m was not examined further. No block at those gaps meets
  the frozen rule.
- **Independent recount** (R in `posthoc.py`). It was written separately:
  a dictionary coda matcher, least squares for the clock, and lag bins at four
  phases instead of a sliding window. It gives the same clocks, the same 14
  and 12 shared blocks with 446 and 471 clicks, the same lag ranges, depth
  gaps and zero decoys, 0 decided blocks, and **insufficient**. *Scope, added
  after review:* it takes K = 6 as given and does not repeat the K choice. It
  does not recompute the depth check, the bootstrap, the doubled allowance or
  the covered-click denominators behind the 2.0–3.0 %. It does not require the
  same `Date` for coda matches, but each pair is one tagging day. It
  reimplements the plan's definitions, so it checks the calculation, not the
  design.

## Added after independent review (post hoc)

- **The 119a/b clock is ambiguous by as much as the signal**
  ([review check](../../experiments/hear-who-copies/review-check-output.txt),
  label-free). The 75 matched codas lie at 1,976–4,506 s on 119a, ending
  where the shared descent begins (4,500 s). Against the constant clock their
  offsets have quartiles of −2.1, 0.0 and +2.2 ms. But 17 of the 75 sit at
  +10.1 to +12.5 ms, and 4 at −13.8 to −12 ms. The shared trains' lags,
  +10.1 to +13.2 ms, match that upper cluster. If the main cluster marked the
  true clock zero, the trains would reach 119b about 12 ms (about 18 m of
  path) before 119a, and 119a's credits would be the wrong ones. If the upper
  cluster came from the same source position as the trains, the lag says
  nothing. Codas carry path differences too, so nothing without labels
  can choose between these. With the plan's allowance (10 ms path term plus
  3σ), the 119a/b blocks stay undecided even at the 090a/b σ of 1.5 ms
  (14.5 ms against 13.2 ms at most). Only an allowance without the path term
  would decide them. So "the coda clock cannot say whose they are" holds for
  the clock as planned, not for every clock that could be built from these
  codas.
- **Absence at large depth gaps, stated per pair.** Consecutive 30 s blocks
  are not independent trials. The 0 of 746 counts 294 blocks on 090a/b
  (3 shared bouts elsewhere on the day), 164 on 119a/b (1 shared bout) and
  288 on 078. The 078 blocks have no positive control, because no train is
  shared on 19 March at any depth gap. Their clocks rest on 9 and 4 codas
  from single bouts, and 078c enters both 078 pairs. A clock break like the
  11.23 s skip on 091a would hide shared trains on 078, because the scan
  reaches only ±0.8 s. So the absence is supported on 090a/b and 119a/b only:
  0 of 458 blocks at gaps of 50 m or more, in a day with 26 shared blocks
  elsewhere. The 119a/b clock is fitted on 1,976–4,506 s and extrapolated
  over the day; the scan's ±0.8 s window covers a drift of 10 ppm over about
  22 h.
- **The loose screen limits the claim.** P4 shows more real than decoy
  blocks at 50–150 m on 090a/b (30 against 18.5) and 078a/c (45 against
  33.5). Read "no shared train at gaps of 50 m or more" as "none that meets
  the frozen rule (K ≥ 6 and 30 % of the smaller list)". Small shared
  fragments at large gaps are not excluded.
- **Block 119a/b at 4,620 s** has n* = 38 with 37 tag-B clicks in the
  block: one B click just outside the block was matched. It is not counted
  among the 16 identical blocks.
- **What the plan knew.** Before the plan, T-1627 had used 119a/b as a
  positive control at 1870.1711 s, so shared clicks there were expected. The
  10 ms path term in the allowance comes from T-877's coda depth gaps on these
  same tags. T-877 had also found no shared coda at gaps of 15 m or more. That
  made decided blocks at large gaps less likely from the start than the plan
  assumed.

## What this shows and what it cannot

- The S429C wearer lists of the Dominica pairs credit some search clicks to
  both wearers. That happens only during joint descents, when the two whales
  are within about 17 m in depth. At 50 m or more no block meets the shared
  rule on 090a/b or 119a/b (0 of 458 blocks, which are not independent
  trials). The 288 blocks on 078 cannot show absence, because that date has
  no positive control. *(Replaced after review: "At 50 m or more it does not
  happen once in 746 covered blocks.")* It is the T-1284 trap, now located by
  depth and measured on a clock taken from codas.
- At those times the coda clock is not precise enough to name the maker.
  The lags are all within 13 ms of the clock, which is about 20 m of path
  difference at most. That fits two whales close together, with the clock's
  own error as large as the signal. So the independent clock that T-1338
  asked for cannot test its rhythm rule on these pairs either.
- The lists may also hold clicks of untagged whales. Only tagged
  companions can expose that.
- All three dates were used before. This is a measurement on reused
  recordings, not a replication.
- The 078 clocks rest on one bout each (9 and 4 codas). That did not
  matter for the verdict, because no 078 block met the shared rule at any lag
  up to ±0.8 s. It does weaken the 078 absences (see the review section).
  *(Replaced after review: "That did not matter, because 078 had no shared
  train at any lag up to ±0.8 s.")*

## Related open pull requests (added after review)

- [#1370](https://github.com/DenisSergeevitch/whales2human/pull/1370)
  (T-1338 follow-up): the rhythm rule for shared clicks also names a third
  whale's clicks and needs complete lists. That bears on the next test here.
  This page does not apply the rule.
- [#3060](https://github.com/DenisSergeevitch/whales2human/pull/3060): do two
  tags hear the same interior coda clicks in opposite order? It uses coda
  marks, where this page uses search-click lists and depth gaps.
- [#3044](https://github.com/DenisSergeevitch/whales2human/pull/3044):
  exclusive credit for doubled coda openings, an audit of onset order.
- [#2885](https://github.com/DenisSergeevitch/whales2human/pull/2885),
  [#2888](https://github.com/DenisSergeevitch/whales2human/pull/2888) and
  [#2992](https://github.com/DenisSergeevitch/whales2human/pull/2992): screen
  or use shared clicks in listener tests (strokes, speed, long returns).
  They take T-1338's assignments as given. This page says those
  assignments cannot yet be checked by arrival order on the Dominica pairs.
- [#3005](https://github.com/DenisSergeevitch/whales2human/pull/3005):
  which prior caller the next mark names across two tags. It audits
  coverage, not physical arrival order.

## Next test

Name the maker of each double-listed descent train with a cue that is not
level and not the click lists' rhythm. Candidates are which tag shows the
train before the bout starts (an inspection at the edges, as in P3), or the
pressure record. A whale that clicks while the other is silent should show
it in its own stroking or in the onset of its descent. Score the T-1338
rhythm rule against it on 090a/b and 119a/b, and only then drop or reassign
the double listings in listener tests that use S429C.
