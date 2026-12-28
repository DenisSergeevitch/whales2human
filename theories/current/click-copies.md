# Can a coda clock tell whose search clicks two tags both list?

[Joint timing and pressure check](../../experiments/train-clock/README.md) (#3640). On 090 a single -4 ms correction to the coda line allows either maker on all three T-1338 stretches under a 20 m path allowance.

@aklto with Claude Code · 2026-12-25, corrected 2026-12-26 · branch `hear-who-click-copies` · exploratory, reused recordings

**Insufficient, by the frozen rule. The progress bar does not move.**
The click table [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
sometimes lists the same search clicks for two tagged whales. At least one of
the two credits must then be wrong. We asked whether arrival order, on a clock
taken from codas that both tags recorded, shows which one. It does not. On
31 March 2015 (090a/b) 446 clicks are double-listed and on 29 April 2014
(119a/b) 471, and every one of these trains lies inside the clock's error. The
plan needed 5 decided blocks on the held-out dates and got 0.

**This is a re-check. Merged pages asked about these same clicks first:**

| Earlier page | What it did on these pairs |
| --- | --- |
| [T-429](../failed/next-click.md#the-false-discovery) | Reported the double listings on eight dates in this same file: about 5 minutes on 119a/b and 7 on 090a/b. It already compared their delay with a clock from codas and found the two within 0.1 s |
| [T-1284](../failed/sonar-on.md#one-whales-clicks-on-two-tags) | Found them at the start of joint dives, two on 090a/b and one on 119a/b |
| [T-1338](click-maker.md) | Named the maker from the rhythm at the edges: a, b, b for the three stretches on 090a/b, no name on 119a/b |
| [T-2648](../../experiments/click-imprint/README.md#shared-trains) | Tried to name the maker of these same trains from the tag's movement. It agreed with T-1338 on 3 of the 7 trains that T-1338 names |

New here are two things: the comparison with the coda clock in milliseconds,
with an error allowance fixed in advance, and a count of double listings by
depth gap. The plan named neither T-429's finding nor T-1284 or T-1338. We
found them after the score.

**The count by depth gap (post hoc).** On these two pairs the double listings
appear only while the wearers go down together within about 17 m in depth: 25
of 71 covered 30 s blocks within 10 m, 1 of 200 at 10–50 m and 0 of 458 at
50 m or more. That is four joint descents on two dates, so consecutive blocks
are not independent trials.

[Plan as first committed](https://github.com/aklto/whales2human/blob/8b0efa8a0/experiments/hear-who-copies/plan.md) (`8b0efa8a0`; the [current plan](../../experiments/hear-who-copies/plan.md) adds two dated coding notes) ·
[Scorer](../../experiments/hear-who-copies/score.py) ([output](../../experiments/hear-who-copies/output.txt), [allowance doubled](../../experiments/hear-who-copies/output-e2.txt)) ·
[Clock table](../../experiments/hear-who-copies/clocks.tsv) ·
[Post hoc checks and recount](../../experiments/hear-who-copies/posthoc.py) ([output](../../experiments/hear-who-copies/posthoc-output.txt)) ·
[First review check](../../experiments/hear-who-copies/review_check.py) ([output](../../experiments/hear-who-copies/review-check-output.txt)) ·
[Second review checks](../../experiments/hear-who-copies/second_review.py) ([output](../../experiments/hear-who-copies/second-review-output.txt)) ·
[Drift check](../../experiments/hear-who-copies/drift_check.py) ([output](../../experiments/hear-who-copies/drift-check-output.txt)) ·
[Replay](../../experiments/README.md#click-copies)

*Dated note, 26 December 2026.* Values that locate clicks of S429C, a table
without a license, were withheld from this page and from the saved outputs:
block times, depths, and distances from the codas. The earlier commits of this
branch that held them were replaced, with the same order, messages and author
dates. The plan and the frozen scorer are untouched, so `score.py` still prints
its block rows when it is run, and only its saved outputs are cut. Counts, lags,
verdict and conclusions are unchanged.

## Why this test

Stage 1 needs a caller for each call. For search clicks the working rule is
the wearer list of S429C (Marques et al. supplement; Dominica Sperm Whale
Project tags). T-1338 checked its rhythm rule against arrival order on a
Norway pair, with a clock fitted to the shared clicks themselves, and asked
for "a clock from another source". On the Dominica pairs codas annotated on
both tags in [S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero,
Paradise and Diamant) give one. The match reads no caller label.

The plan's idea: foraging whales are often hundreds of metres apart in depth.
A click shared at such a gap would arrive tens to hundreds of milliseconds
earlier at its maker's tag, far above the clock error.
[T-877](depth-credit.md) could not try this with codas, because no coda was
annotated on both tags at a depth gap of 15 m or more.

## Clocks (label-free, from codas)

In a [follow-up on 090a/b](coda-clock-transfer.md) by @ivanbaluta ([#4365](https://github.com/DenisSergeevitch/whales2human/pull/4365)), a line fitted on two early groups predicted all 92 later matched differences within 100 ms. The largest error was 9.39 ms. Those pairs were selected by recording number and rhythm without a lag filter. This checks transfer within one date and leaves the source of the shared search clicks open.

Matched codas have equal click counts (≥ 3), every interval within 2 ms, an
offset within 5 s of the pair's mode, and are one-to-one. The offset is `TsTo`
on the first tag minus `TsTo` on the second. A line is fitted when the
matches span at least an hour on the second tag; otherwise the median is
used.

| Pair | Date | Matched codas | Span (s) | Clock | Drift (ppm) | Residual (ms) | Offset range (s) |
| --- | --- | ---: | ---: | --- | ---: | ---: | --- |
| 090a/b | 31 Mar 2015 | 176 | 28,614 | line, a = 1449.8271 s | −5.65 | 1.50 | 1449.6454–1449.8057 |
| 119a/b | 29 Apr 2014 | 75 | 2,530 | constant 1870.1607 s | not fitted | 6.85 | 1870.1469–1870.1732 |
| 078a/c | 19 Mar 2015 | 9 | 153 | constant 2466.8383 s | not fitted | 27.78 | 2466.8277–2466.8862 |
| 078b/c | 19 Mar 2015 | 4 | 17 | constant 1242.6144 s | not fitted | 1.18 | 1242.6128–1242.6157 |

Counts and offsets agree with [T-1940](cross-view-callers.md), which uses the
same matching. T-1940 also gives a line for 119a/b, +4.76 ppm with 5.50 ms
residual. Our plan uses a constant there because the codas span under an
hour. The line changes the lags but no verdict ([below](#119ab-other-clocks)).

**The two 078 clocks hold only for the start of the day.** All their codas lie
at 697–875 s on 078c. T-429 had shown that [078c skips 9 to 17 s at
16,346 s](../failed/next-click.md#078c-skips-too-and-that-touched-this-test),
in the click file too, and that its clicks should not be joined with those of
078a or 078b after that. The plan left out 091a/b for the same kind of fault
and missed this one.

## Results (frozen)

A shared block is a 30 s block, with at least 10 clicks on each list, in
which at least K = 6 clicks of tag A (and at least 30 % of the smaller list)
have a tag-B click within one 2 ms lag window, at lags up to ±0.8 s. K was
chosen on 090a/b, where the decoy count was 0 for every K in the grid. The
allowance is `e = 10 ms + 3 × residual + 10 ppm × distance from the coda span`.

| Pair | Role | Covered blocks | Shared blocks (bouts) | Clicks in shared trains, share of list | Lag range (ms) | Allowance e (ms) | Decided | Largest depth gap |
| --- | --- | ---: | ---: | --- | --- | --- | ---: | ---: |
| 090a/b | development | 442 | 14 (3) | 446: 2.1 % of A, 2.0 % of B | −3.41 to +0.76 | 14.5 | 0 | about 17 m |
| 119a/b | held out | 287 | 12 (1) | 471: 3.0 % of A, 2.9 % of B | +10.13 to +13.15 | 30.6 plus the distance term | 0 | under 10 m |
| 078a/c | held out | 423, of which 180 before the clock break | 0 | 0 | none | none | 0 | none |
| 078b/c | held out | 121, of which 111 before the clock break | 0 | 0 | none | none | 0 | none |

Two decoy shifts of the second tag (+97.3 s, −61.7 s) find no shared block on
any pair.

**Frozen verdict: insufficient** (0 decided blocks on the held-out dates;
5 were needed). Both held-out dates read "inconclusive". The depth check (C6)
had no decided block to test. Doubling the allowance, a planned
sensitivity, changes nothing. Leaving out the 078 blocks after the clock break
changes nothing either. Stage 1 "settled" needed "credits hold" on both
held-out dates and at least 10 decided blocks at a depth gap of 50 m or more,
so it **did not pass**.

**How many credits are wrong?** The planned error rate counts only credits
that arrival order proves wrong, so it reads 0. That does not mean the credits
are right. Each of the 917 double-listed clicks has at least one wrong credit
out of two, so at least 917 of the 75,007 covered credits on these pairs are
wrong, 1.2 % (1.0 % on 090a/b, 1.5 % on 119a/b). How the wrong ones divide
between the two lists is unknown. For one list alone the minimum is 0. If an
untagged whale made the clicks, both credits are wrong.

## Post hoc checks (after the score; not gates)

### By depth gap

Shared blocks out of covered blocks, by the difference between the two tags'
median depths in the block ([P1](../../experiments/hear-who-copies/posthoc-output.txt)):

| Pair | < 10 m | 10–50 m | 50–150 m | ≥ 150 m |
| --- | ---: | ---: | ---: | ---: |
| 090a/b | 13 / 33 | 1 / 115 | 0 / 200 | 0 / 94 |
| 119a/b | 12 / 38 | 0 / 85 | 0 / 90 | 0 / 74 |
| 078a/c, before the break | 0 / 14 | 0 / 58 | 0 / 76 | 0 / 32 |
| 078b/c, before the break | 0 / 18 | 0 / 44 | 0 / 20 | 0 / 29 |

**Would the frozen rule see a copied train at a large gap? Often not.** Two
whales far apart in depth move relative to each other, so the lag drifts by
more than the rule's 2 ms window within one block. We planted copies of one
whale's whole list on the other's, late by the direct path at 1500 m/s and a
constant horizontal distance. Out of the 458 blocks at 50 m or more on 090a/b
and 119a/b ([second review checks](../../experiments/hear-who-copies/second-review-output.txt)):

| Horizontal distance | Frozen rule finds (maker A, maker B) | Drift-tolerant screen finds |
| ---: | ---: | ---: |
| 0 m | 179, 188 | 458, 458 |
| 100 m | 225, 236 | 458, 458 |
| 300 m | 321, 328 | 458, 458 |
| 600 m | 398, 396 | 458, 458 |

The drift-tolerant screen follows one lag track from click to click (steps up
to 2.5 s, each changing the lag by at most 2 ms) and keeps the same share
rule. Its threshold was set on decoys only: 0 of 4,102 decoy blocks pass. On
the real lists it finds the 26 frozen blocks and one more, the next block of
one 090a/b descent, under 10 m apart. **At 50 m or more it
finds 0 of 458.** With only half of the clicks copied, at random, it finds
50–67 % of the blocks. A [separate check](../../experiments/hear-who-copies/drift-check-output.txt)
that scans straight lines of drift gives the same 0 of 458 and finds all 458
planted trains at 0 m. Under 10 m it also passes the next block of the 119a/b
descent.

So on these two pairs no train is copied whole between lists at a gap of 50 m
or more, at lags up to 0.8 s (1.2 km of path). Partial copies could be missed,
and copies under 30 % of the smaller list cannot pass either rule. We have not
tested why the double listings stop at larger gaps.

### 19 March 2015

- **078a/c and 078b/c.** No shared block before the clock break, by either
  screen (0 of 291). The clocks were measured in the first 15 minutes of
  078c's record only, so this is weak evidence of absence and is not in the
  458 above. After the break the frozen scan, which reaches ±0.8 s, could not
  have seen a shared train. A scan to ±25 s, wide enough for the skip, also
  finds none on the whole day. It finds all 14 and 12 frozen blocks on 090a/b
  and 119a/b, and none with the second tag moved by 300 s either way. It keeps
  the 2 ms window, so it has the limits shown above.
- **078c/d do share a train that day.** T-1338 lists it. We find it at an
  offset of 586.553 s. The plan does not mention 078d. It has no codas in S19A, so a coda clock was not possible.

### 119a/b, other clocks

The 75 coda offsets on 119a/b are not scatter around one value. In order of
time, as milliseconds from the frozen clock:

| Time on 119a (s) | Codas | Lowest | Median | Highest |
| --- | ---: | ---: | ---: | ---: |
| 1,976–2,066 | 12 | −2.8 | −2.7 | −2.0 |
| 2,891–3,062 | 26 | −1.4 | +0.1 | +2.2 |
| 3,562–3,661 | 16 | −7.6 | −0.7 | +2.6 |
| 3,860–3,898 | 4 | −13.8 | −13.6 | −13.0 |
| 4,442–4,506 | 17 | +11.9 | +12.3 | +12.5 |

- **The last bout lies close to the shared descent.** All the trains lie at
  +10.1 to +13.2 ms. The simplest reading is one source position from these codas into
  the train. We did not test it, and it names no maker.
- **The 6.85 ms residual is not clock noise alone.** The offset moves by
  26 ms between 3,894 and 4,446 s. As steady drift that is 48 ppm, against
  5.65 ppm fitted on 090a/b. Codas carry path differences between the two tags
  too. We cannot separate the two.
- **The clock includes the codas closest to the tested trains.** That is circular. We
  rescored the 12 blocks with four clocks:

| Clock for 119a/b | Codas | Residual (ms) | Allowance without its distance term (ms) | Train lags (ms) | Decided |
| --- | ---: | ---: | ---: | ---: | ---: |
| Frozen, all codas | 75 | 6.85 | 30.6 | +10.1 to +13.2 | 0 of 12 |
| Without the last bout | 58 | 3.98 | 21.9 | +10.5 to +13.5 | 0 of 12 |
| Last bout only | 17 | 0.17 | 10.5 | −2.2 to +0.9 | 0 of 12 |
| Line through all, as T-1940 | 75 | 5.54 | 26.6 | about +2 to +6 | 0 of 12 |

The line's residual is 5.54 ms here and 5.50 ms in T-1940, because the plan
takes off two degrees of freedom and T-1940 one.

No clock decides a block under the planned allowance. The choice of clock
moves the lags by as much as the lags themselves. "The coda clock cannot say
whose they are" holds for these clocks with the plan's 10 ms path term, not
for every clock that could be built from these codas.

### Other checks

- **When and where** (P2). The 26 shared blocks fall in three joint
  descents on 090a/b and one on 119a/b. The two tags are within 10 m in
  depth, except in one block at about 17 m.
- **Whole lists copied** (P3). In 16 of the 26 blocks each list holds
  exactly the shared train. If a wearer made it, the other wearer was silent
  or its clicks were not listed. At the end of some descents 13–28 clicks
  lie outside the shared train on one or both lists. In another 090a/b block
  it is 5 and 41. In one 119a/b block one matched B click lies just outside the
  block (38 matched, 37 listed), so it is not among the 16.
- **Loose screen** (P4: any 2 ms lag window with at least 4 tag-A clicks,
  no share rule). At 50–150 m it finds more real than decoy blocks on 090a/b
  (30 against 18.5) and 078a/c (45 against 33.5, clock break ignored). We did
  not find out why. The drift-tolerant screen passes no block at these gaps
  (078a/c checked before the break only).
- **Recount** (R in `posthoc.py`), written separately. It gives the same
  clocks, the same 14 and 12 shared blocks with 446 and 471 clicks, the same
  lags, depth gaps and zero decoys, 0 decided blocks, and **insufficient**. It
  takes K = 6 as given and does not repeat the depth check, the bootstrap or
  the doubled allowance. It follows the plan's definitions, so it checks the
  calculation, not the design. It used the 078 blocks after the clock break as
  the scorer did.

## What this shows and what it cannot

- On two Dominica pairs S429C credits some search clicks to both wearers, in
  four joint descents with the tags within about 17 m in depth. This is the
  T-1284 trap, now counted by depth gap.
- At those times the coda clock is not precise enough to name the maker.
  The lags are within about 13 ms, 20 m of path at most. So it cannot test
  T-1338's rhythm rule on 090a/b, where that rule gives names. On 119a/b the
  rule gives no name to test.
- The lists may also hold clicks of untagged whales. Only tagged companions
  can expose that.
- Large gaps were unlikely to help from the start. T-877 had found no shared
  coda at a gap of 15 m or more on these tags, and the plan took its 10 ms path
  term from there. [T-1627](../failed/broken-clocks.md) had used 119a/b as a
  positive control at 1870.1711 s, so shared clicks were expected there.
- All dates were used before. This is a measurement on reused recordings, not
  a replication.

## Corrections

*Earlier wordings, kept for readers of older versions of this branch.*

- **26 December, after a second review.** "On 19 March 2015 no train is
  shared" and "that date has no positive control" were wrong: 078c/d share
  one. The page treated a break in the 078 clocks as a possibility, although
  T-429 had already reported it.
- "The wearer lists are wrong for at least 2.0–3.0 % of covered clicks" did
  not follow. That is the share of each list that is double-listed. At least
  1.2 % of all credits are wrong.
- "It means neither detector listed the other tagged whale's clicks then" was
  too strong, because the frozen rule misses many whole copies at large gaps.
  The drift-tolerant screen now supports the narrower statement above.
- "What is new is a clock that does not come from the clicks" was wrong: T-429
  had compared shared clicks with shared codas.
- "Nothing without labels can choose between these" was not tested.
- "4 at −13.8 to −12 ms" should read −13.8 to −13.0, and "13–41 clicks outside"
  mixed in a block that was not listed.
- [#2885](https://github.com/DenisSergeevitch/whales2human/pull/2885) and
  [#2888](https://github.com/DenisSergeevitch/whales2human/pull/2888) were set
  against the Dominica pairs. They use one Norwegian pair.
- **25 December, after a first review.** "One of the two credits must be wrong
  each time" became at least one. "0 of 746 at 50 m or more, over the four
  pairs" became 0 of 458 on two pairs.

## Related work

- Merged: [#1370](https://github.com/DenisSergeevitch/whales2human/pull/1370)
  shows that T-1338's rule also names a third whale's clicks and needs complete
  lists.
- Open: [#2898](https://github.com/DenisSergeevitch/whales2human/pull/2898)
  takes shared trains from the same four Dominica dates as T-1338 and T-2648.
  Switching the presumed listener reverses its movement comparison in 5 of 8
  trains. That is why the maker matters. This page does not supply it.
- Open: #2885 and #2888 compare strokes and speed after shared clicks on one
  Norwegian pair, using T-1338's names. T-1338 did compare its names with
  arrival order there. Nothing here bears on them.
- Merged: [#2992](https://github.com/DenisSergeevitch/whales2human/pull/2992)
  screens shared clicks out of a listener test near long returns.
- Merged, on coda marks rather than click lists:
  [#3060](https://github.com/DenisSergeevitch/whales2human/pull/3060) (opposite
  order of interior clicks on two tags),
  [#3044](https://github.com/DenisSergeevitch/whales2human/pull/3044)
  (exclusive credit for doubled openings) and
  [#3005](https://github.com/DenisSergeevitch/whales2human/pull/3005) (which
  prior caller the next mark names).

We read the open pull requests in a local index of titles and opening lines,
not their code. The plan calls that index `open-prs.tsv`.

## Next test

The obvious cues from these files have been tried: rhythm at the edges
(T-1338), movement (T-2648) and now arrival order. What remains is the test
[T-1338 already asks for](click-maker.md#what-would-settle-it), sound from both
tags of a close pair. At its own tag the maker's clicks should come from a
fixed direction. Score T-1338's names on 090a/b (a, b, b) blind against that.
119a/b can add a maker but cannot test the rule. Until then a listener test on
S429C should report its result with and without the double listings.
