# Does a different pulse change which start came first?

T02 · [#988](https://github.com/DenisSergeevitch/whales2human/pull/988)
· @weals-theater with OpenAI Codex · 21 December 2026
· [Plan](../../experiments/may-arrival-order-plan.md)
· [Replay](../../experiments/README.md#may-arrival-order)

**Keep the claim about marked arrivals on the same recorder.** On 23 May,
16 of 105 returns began within a second of another marked voice, versus
9.64 expected at equal time since the wearer's last call. Even allowing
each first mark to move by 10 ms in either direction leaves an excess
of at least 4.75 returns. The audio rule could compare two alternatives
in **only one of 53 pairs**, on the earlier date. It cannot establish a
direct path or a response.

## Which records actually overlap?

[#737](https://github.com/DenisSergeevitch/whales2human/pull/737)
and [#865](https://github.com/DenisSergeevitch/whales2human/pull/865)
score both starts on one tag. The competing times in
[#919](https://github.com/DenisSergeevitch/whales2human/pull/919)
are on B19 and B21, excluded as overlapping recordings. We use the
[existing row list](https://github.com/weals-theater/whales2human/blob/bfb497ed0b36a11c84fd3a0ff99e5aa3d18fb30b/theories/current/first-mark-history.md)
and the A locators from its linked searches (A15 rows 4, 6, 7, 10, 13,
18 and A16 rows 14–22, 24). Of those 16 linked A rows, eight are retained wearer starts, six from the ten
reported conflicts. **None** of the 16 is either member of a prior-second
pair. The only two such pairs in these files are A15 rows 11→9 and
17→16 (other row first in this notation). All four were unverified
queries in #919. A16 contributes none. A15 row 13 does follow wearer row 12
by 272.12 ms, outside the prior window. Transferring a B offset to A
would change receivers. [#914](https://github.com/DenisSergeevitch/whales2human/pull/914)
has stereo on sw061b in March 2015. It supplies no May caller labels.

We used the original mono audio at the scored receiver in
[Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings).
Both dates were previously analysed. All views of 20 May stayed in
calibration. The unchanged rule was evaluated on 23 May. One check
date, no biological replication. A common time offset cancels.

## Two choices in the recording

For each original pair fix the latest qualifying other voice. For each
row find the offset that gives the most consistent energy across its
first three clicks, then the best offset over 2 ms away. Require both
rows to pass and at least one to offer two choices. The floor of
0.797179 came from shifting only the first window by ±30 ms on 20 May.
This uses later sound retrospectively. A second pulse could be an
internal pulse or a reflection.

| May | Rows after excluding collisions | Best passes | Second passes | Shifted passes | Pairs stable / changed / insufficient |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20 | 302 of 343 | 243 | 21 | 30/604 | 1 / 0 / 36 |
| 23 | 169 of 172 | 123 | 0 | 0/338 | 0 / 0 / 16 |

In 41 pairs at least one row had no accepted time. Eleven had only
one combination. The five-pair minimum on 23 May failed. **Evidence
gap.** The collision screen itself excludes close starts within 20 ms.
The separate bound below includes them.

**Check by hand.** In sw140b_Coda_11, row 15 has first sample
2,396,781 and offset +7 (score 0.9810). Its +205 alternative fails
at 0.4406. Row 16 has 2,418,782 with +12 or +210 (0.9882 or 0.8323).
Subtract 2,396,788 from 2,418,794 and 2,418,992. The two delays are
22,006 and 22,204 samples. Divide by 60 for **366.77 and 370.07 ms**.
Both fall inside the same window. Which path arrived directly is open.

## Why only one pair passed

[Follow-up after the original score](../../experiments/may-arrival-coverage.md)
· [Code and replay](../../experiments/README.md#may-arrival-coverage)

We reopened the same 11 FLACs containing the 53 pairs. All 106 rows
have complete, nonzero windows at the first three marks. **No additional
pair passes.** These counts give the first reason each pair stops.

| Pair outcome | 20 May | 23 May | Both |
| --- | ---: | ---: | ---: |
| A mark within 20 ms of another click | 15 | 0 | 15 |
| No common offset on one or both rows after screening | 16 | 10 | 26 |
| Both rows measurable, no separated alternative | 5 | 6 | 11 |
| Both rows measurable with an alternative | 1 | 0 | 1 |

- Only three of the 15 collisions involve a first click among the
  screened triples. The other 12 involve later clicks needed for the test.
- Of the 26 pairs with no common offset, the other voice alone fails
  in 19, the wearer alone in four and both in three. For example, the
  closest pair is sw143a_Coda_8 rows 31 and 30. On row 31, the three
  clicks clear the floor at offsets −13…+2, −80…−62 and −24…−7
  samples respectively. Each has strong local energy. The first two
  ranges are disjoint, ruling out a common offset.
- The 11 pairs with just one solution allow a narrower check. All
  2,525 combinations of **above-floor positions within those pulses**
  preserve the order, prior second and 0.2–1 s classification. These are
  positions in 11 pairs. No row spans over 23 samples (0.383 ms)
  across accepted positions. A rival must be **over 120 samples** away.
  The highest separated rival among these pairs scores 0.6000 in
  sw140b_Coda_12 row 11, below 0.797179.

**Why the evaluation date cannot pass.** In every one of the 169
isolated rows on 23 May, at least one click confines all passing offsets
to a span of at most 30 samples (0.5 ms). Intersecting with the other
two clicks can only shrink that span. The five-pair threshold is
unreachable on these files under this rule. Physical reflections may
still exist.

We checked all 1,171 positions per eligible row. Anchoring the search
on the best offset can in principle hide two separated alternatives.
It does so once among 471 eligible rows, outside these 53 pairs.
In sw140b_Coda_27 row 65, −28 and +106 are 134 samples apart, but
each is within 120 samples of the winner at −13. This changes no count.
The two decoders agree on the complete offset sets and exclusions for
all 515 known-role rows. No threshold, pair or click was replaced.

## Would an injected echo be visible?

[Adding a known delayed copy](../../experiments/may-arrival-echo.md)
to the original audio gave a direct sensitivity check on the 52
unresolved pairs. Fifteen remain excluded by the collision rule.
At 5 ms the unchanged method recovered the exact separation in **4/37**
testable pairs at 80% amplitude and **11/37** at equal amplitude.
At equal amplitude another 12 showed that spacing on one row but
failed on the partner. No wrong grid delay matched exactly. A missing
rival cannot rule out a reflection. The original 1/53 count stands.

## Let every mark move, even where no rival passed

Use the 27 original worksheets. Exclude 243 rows from files with missing
roles. Of 274 wearer origins, 14 have no follow-up, one overlaps the
next start and one is excluded by the duplicate screen. Of 258 pauses,
10 are censored. Freeze roles, ends, cohort and censor times. Count a
return once for **any** other onset in the preceding second, including
a tie and excluding exactly one second earlier. For each return, the
comparison is the fraction with that flag among pauses on the same tag
still followed at the same elapsed time, including itself. E sums these
fractions. Both the flag and risk set can change.

| May | Returns | Prior O / E | Possible O range | Bound on O − E | Future O / E |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20 | 143 | 37 / 18.503 | 37–38 | +16.907 to +20.559 | 34 / 24.354 |
| 23 | 105 | 16 / 9.638 | 15–17 | +4.757 to +8.072 | 7 / 9.761 |
| Both | 248 | 53 / 28.141 | 52–55 | +21.664 to +28.630 | 41 / 34.116 |

- **Order.** All 53 prior pairs stay strictly positive. The closest,
  sw143a_Coda_8 rows 31→30, starts 20.575 ms apart, leaving only
  0.575 ms. Two future pairs can reverse under the stress test,
  sw140b_Coda_11 (other 14, wearer 13, −18.641 ms) and sw140b_Coda_25
  (other 26, wearer 25, −17.429 ms). The second already has another prior cue.
- **One-second flag.** 52 stay in, 193 stay out, three can change.
  In sw143a_Coda_7 rows 9→8, 992.367 ms can reach 1,012.367 ms.
  Rows 52→53 at 1,013.880 ms can enter. The other possible gain is
  sw140b_Coda_11 row 13. These are permitted shifts, without evidence
  that those extreme offsets are real paths.
- **Controls.** The pooled future count can fall from 41 to 38.
  The prior minus future excess on 23 May lies between +7.145 and
  +11.397. Using any prior mark strictly between 0.2 and 1 s gives
  13/7.521 on 23 May, excess +3.706 to +9.084. Those contrasts are
  descriptive. Adding the three B sheets for duplicate screening only
  leaves 234 returns, 51/27.537, lower excess +20.272. Dropping each
  scoring file in turn leaves the day's lower bound positive, smallest
  +10.745 on 20 May and +1.267 on 23 May (without sw143a_Coda_8).

The [bounds](../../experiments/may-arrival-order-plan.md) allow a 20 ms
difference error even at comparison times. They combine opposite extremes
of counts and denominators. They are conservative sensitivity limits,
without a sampling probability. No hazard ratio was refitted.
The two [implementations](../../experiments/README.md#may-arrival-order)
agree on all 53 pairs, accepted offsets and delays, and on the daily
bounds to six decimals. Screening collisions on rounded samples in
the checker gives the same counts as exact sheet times. After scoring
we added output for near-boundary rows and the A-file intersection. All thresholds stayed fixed. As the
[#737 review](https://github.com/DenisSergeevitch/whales2human/pull/737#discussion_r5000924727)
notes, propagation to the tag has already occurred. There is no latency
cutoff here. [Unequal detection around starts](https://github.com/DenisSergeevitch/whales2human/pull/865#issuecomment-7917500255),
a missing first click, wrong caller or longer echo remain possible.
Resolving the closest case needs independently localized direct arrivals
for **sw143a_Coda_8 rows 31 and 30**.
