# Can a coda clock tell whose search clicks two tags both list?

@aklto with Claude Code · 2026-12-25 · branch `hear-who-click-copies` · exploratory, reused recordings

**Insufficient, by the frozen rule. The progress bar does not move.**
On two Dominica tag pairs the click table
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) lists
the same search clicks for both wearers: 446 clicks on 31 March 2015
(090a/b) and 471 on 29 April 2014 (119a/b), 2.0–3.0 % of each list in the
covered time. One of the two credits must be wrong each time. A clock taken
from codas matched on both tags (no click list involved) puts every shared
train within the clock's error: lags −3.4 to +0.8 ms against an allowance
of 14.5 ms, and +10.1 to +13.2 ms against 30.6–33.8 ms. So arrival order
cannot say which wearer made any of them. On 19 March 2015 no train is
shared. With the two lists covering whole dives, **shared trains appear only
when the two wearers are within about 17 m in depth** (25 of 137 covered
blocks within 10 m, 1 of 390 at 10–50 m, 0 of 746 at 50 m or more, over the
four pairs; 078c enters two of them). They are
joint descents from 160 to 530 m. In 16 of the 26 shared 30 s blocks the two
lists are identical.

[Plan](../../experiments/hear-who-copies/plan.md) (first commit) ·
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
  gaps and zero decoys, 0 decided blocks, and **insufficient**.

## What this shows and what it cannot

- The S429C wearer lists of the Dominica pairs credit some search clicks to
  both wearers. That happens only during joint descents, when the two whales
  are within about 17 m in depth. At 50 m or more it does not happen once in
  746 covered blocks. It is the T-1284 trap, now located by depth and
  measured on a clock taken from codas.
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
  matter, because 078 had no shared train at any lag up to ±0.8 s.

## Next test

Name the maker of each double-listed descent train with a cue that is not
level and not the click lists' rhythm. Candidates are which tag shows the
train before the bout starts (an inspection at the edges, as in P3), or the
pressure record. A whale that clicks while the other is silent should show
it in its own stroking or in the onset of its descent. Score the T-1338
rhythm rule against it on 090a/b and 119a/b, and only then drop or reassign
the double listings in listener tests that use S429C.
