# How far apart must the receivers have been?

T-297 · Exploratory measurement audit · 2026-12-21 · @weals-theater · [#489](https://github.com/DenisSergeevitch/whales2human/pull/489)
· [Plan](../../experiments/receiver-bound-plan.md)
· [Additional checks](../../experiments/receiver-bound-check.md)
· [Reproduce](../../experiments/README.md#receiver-separation)

**Neither target date required more than 3 m after allowing one suspect
match and a clock whose rate can change.** On March 31 the minimum
required peak path difference fell from 1.629 to 0.146 m on dropping
one call. **April 29 (119) is model-dependent.** It fell from
3.389 to 2.156 m only with a flexible clock and a particularly
influential omission. In 72 of 74 single deletions it stayed above
3 m. The original two-date prediction fails. A low bound cannot
distinguish nearby receivers from delays dominated by one source
even when the animals are far apart.

[Independent review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/489#pullrequestreview-6436787948)
reproduced the original scores and prompted the [clock comparison](#how-much-rate-variation-is-needed).
The [first public plan](https://github.com/weals-theater/whales2human/commit/891e43bf1794e36df5e4cd43460a9405b7e44a28)
preserves our local plan. It was published after local scoring,
18 seconds before the [first public scoring code](https://github.com/weals-theater/whales2human/commit/9a354b37c7bda7c687f37809efa9658ba7468fd2).
The public history cannot independently verify the original freeze.

[Pair distance](../current/pair-range.md) reported third-voice residuals
equivalent to at least 6.3 and 9.1 m **if those residuals are travel
times**. That fit uses calls credited to the wearers to estimate the
clock. [#479](https://github.com/DenisSergeevitch/whales2human/pull/479)
tests the credits using pulses. Here we drop caller information entirely
and ask what any direct arrivals require, allowing the clock to explain
as much of the delay as possible. This neither refits the 12 bouts nor
revises their inconclusive approach result.

## What one can infer without assigning a voice

We used the start times and gaps of Sharma et al., Project CETI and the
Dominica Sperm Whale Project, [S01](../../SOURCES.md#s01-dominica-dialogues).
All dates have been examined before, including the spent April 2015 and
May 2016 dates. We used [#297's](../current/pair-range.md) date mapping.
No fitting across dates, behavioral target or independent replication.

Let t be the A mark and d the B mark minus t. In B-clock seconds, let
b(t) be B minus A clock offset at the A arrival. A fixed offset makes
any variation in d look like travel or mark error. Instead allow b to
change by at most r times elapsed A time, with r = 50 parts per million
(ppm). This sensitivity scale exceeds the largest apparent bout drift
in #297. There is no hardware calibration here. We allow an additional
1 ms of total error on **each B minus A lag**, including evaluation
at the marked time. Thus a contrast between two lags allows 2 ms
of marking error. The plan's word “difference” refers to B minus A.
If the 1 ms covered the whole contrast, the two deletion minima
would rise by 0.75 m to 0.896 and 2.906 m. Both still miss 3 m.

If all |d − b(t)| are at most E, then every pair i,j must satisfy

    |d_i − d_j| ≤ 2E + r |t_i − t_j|.

The largest positive excess over the drift allowance divided by two
is also sufficient. Take b(t) to be the maximum over i of
d_i − E − r |t − t_i|. This clock respects the rate limit. At each
mark j it lies between d_j − E and d_j + E by the inequalities above.
After spending 1 ms on error, multiply the remaining nonnegative E
by 1500 m/s. With direct paths, constant effective sound speed and a
calibrated B time unit, the triangle inequality bounds the separation
of the two receiver positions **at their respective arrival times**
from below at some linked call. Feasibility in these inequalities
does not construct a swimming trajectory or identify simultaneous
animal spacing, source, hearing, motion or intent.

## What drove the answer

Match equal click counts ≥3, all gaps positive and differing by <2 ms.
Require a unique modal rounded offset with ≥5 votes, then keep unique
pairs within 1.5 s. Veto either view if any mark from another row on
that tag falls within 2 ms inclusive, even at the same time. Keep
disputed roles. Of ten tag combinations, five lacked an anchor
(078a/b, 078b/c, 100a/b, 106a/b, 114a/b with 0, 4, 2, 0, 0 candidates).
On the rest 368 candidates gave 335 in-window links, all unique.
34 were vetoed, leaving 301 linked calls from 3,840 input rows.
Moving the window ±30 s gave zero retained decoys. This does not rule
out echoes, copied marks or mistaken links. Missing marks cannot count
as silence.

All bounds below are in metres. The fixed column allows no change in
offset. The minimum deletes any one link, holding matching fixed.
REC deletes any one recording identifier on either tag. These are
worst cases, without treating calls as independent observations.

| Date and pair | Candidates / window / kept | Fixed | 50 ppm | Min after one link | S01 link omitted | Min after one REC |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| 2015-03-19 078a/c | 10 / 10 / 5 | 45.750 | 41.807 | 31.636 | 1396/1509 | 0 |
| 2015-03-31 090a/b | 184 / 181 / 157 | 118.725 | 1.629 | 0.146 | 2215/2503 | 0 |
| 2015-04-01 091a/b | 88 / 60 / 56 | 35.250 | 2.364 | 2.304 | 2734/2804 | 0.058 |
| 2014-04-29 119a/b | 77 / 75 / 74 | 18.225 | 3.389 | 2.156 | 3464/3558 | 0 |
| 2016-05-12 133a/b | 9 / 9 / 9 | 103.725 | 0 | 0 | 3594/3657 | 0 |

On 090, lines 2214/2502 and 2215/2503 (header = 1) differ in lag
by 4.2 ms in 0.5494 s. Even the full set misses 3 m. Dropping the
second leaves 2199/2487 and 2209/2497 as the limiting pair.
On 119, lines 3451/3545 and 3464/3558 differ by 10.2 ms over 73.6194 s.
Omitting the latter flips the comparison, with 3466/3560 replacing it.
Omitting 3451/3545 instead gives 2.544570 m. These are the only two
deletions at or below 3 m. The 3464/3558 match has local roles 5/5,
maximum gap discrepancy 0.0417 ms and no other mark within 5.40 s
on either recorder. The omission tests influence. We have no evidence
that the match is wrong. In contrast, the two overlapping 090 codas
have other clicks as close as 18.12 and 22.55 ms on the two tags.
Either date alone defeats the two-date rule. The striking 078 contrast
(63 ms in 105.1462 s) vanishes on dropping sw078a001_3209, leaving
three calls. It needs independent first-arrival checks.

## Sensitivity to the clock and the sample

| Pair | 100 / 500 ppm | Error 0 / 2 ms | Median lag | No overlapping calls (n) | Exactly one wearer credit (n) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 078 | 37.864 / 7.946 | 43.307 / 40.307 | 41.835 | 41.807 (5) | 0 (3) |
| 090 | 1.609 / 1.444 | 3.129 / 0.129 | 1.805 | 0.146 (117) | 0 (70) |
| 091 | 2.328 / 2.114 | 3.864 / 0.864 | 2.533 | 2.364 (50) | 2.364 (48) |
| 119 | 1.778 / 1.692 | 4.889 / 1.889 | 3.460 | 2.545 (70) | 0 (22) |
| 133 | 0 / 0 | 1.038 / 0 | 0 | 0 (9) | 0 (9) |

The rates needed to admit 3 m on all links are 5.724 ppm on 090 and
57.050 ppm on 119. At 1536 m/s their bounds become 1.669 and 3.471 m.
Requiring ≥4 clicks and <1 ms gap discrepancies kept 5, 152, 55, 68
and 9 links with unchanged full bounds. Allowing free clock resets
after gaps over 120 s also left all five unchanged. A constant 11.27 s
shift cancels for fixed matches. [#429's](https://github.com/DenisSergeevitch/whales2human/pull/429)
091 timing concern still matters when joining movement to calls.

**Post hoc.** Restricting drift to one slope within ±50 ppm raised
the 090 and 119 bounds to 4.241 and 15.731 m, even with those same
omissions. For a candidate E, each pair restricts the slope to the
observed lag slope ±2E divided by elapsed time. Intersecting all such
intervals makes the intercept intervals overlap. We bisect to one
picosecond numerical resolution. The marks are far less precise.

Eligibility also differs from the parent. On the exact union of directed
and neither-wearer links used for #297's residual comparison (162 and
37), allowing competing marks for the latter within 600 s of the
directed span, the flexible bounds are 1.642 and 3.389 m versus 4.241
and 7.841 m with constant drift. With zero mark error those become
3.142 and 4.889 versus 5.741 and 9.341 m. This isolates the clock
choice on the same calls. A flexible clock can absorb real changes in
range. The fit cannot tell us which clock is physically right.

An independent implementation, blind to the primary output, rebuilt
matches and propagated feasible clock intervals in time, widening by
the drift allowance between marks. It recovered the same counts, full
bounds and deletion minima. Minimizing the range of detrended lags
over a single slope independently reproduced both straight-line checks.
A failed floating-point check of the
median sensitivity was fixed with exact arithmetic before the first
complete run. No selection rule changed.

## How much rate variation is needed?

The [follow-up plan](https://github.com/weals-theater/whales2human/commit/c015d39654ae5dc75013e26916b3104a669ce16d)
was public before this calculation. We had seen the review's results.
Fit a central drift rate and allow the actual rate to differ from
it by at most δ microseconds per second (ppm) in either direction.
Keep the total rate in ±50 ppm. A smaller δ makes the clock closer
to a straight line. We have no independent rate calibration.

The table gives the smallest required peak path difference in
metres. “Same” keeps the omission from the original flexible test.
“Best” chooses the single deletion giving the smallest bound for
that particular clock model. Every full-sample value and individual
deletion is available in the [replay](../../experiments/README.md#receiver-separation).

| δ (ppm) | 090 same | 090 best | 119 same | 119 best | 119 above 3 m |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 4.241 | 3.753 | 15.731 | 15.661 | 74/74 |
| 0.25 | 2.952 | 2.559 | 15.573 | 15.502 | 74/74 |
| 0.5 | 2.119 | 1.652 | 15.414 | 15.343 | 74/74 |
| 5 | 0.932 | 0.932 | 12.759 | 12.691 | 74/74 |
| 20 | 0.434 | 0.434 | 7.493 | 6.665 | 74/74 |
| 30 | 0.276 | 0.276 | 4.523 | 3.746 | 74/74 |
| 40 | 0.146 | 0.146 | 2.656 | 2.656 | 72/74 |
| 50 | 0.146 | 0.146 | 2.156 | 2.156 | 72/74 |

All eight values in the review agree to 0.001 m when reselecting
the omission. The straight-line minima drop 2199/2487 and 3480/3574,
explaining the difference from the previously reported same-link
scores. A separate implementation using linear programming with
one clock variable per mark reproduced the minima and the thresholds.

To admit 3 m, each lag may deviate from its fitted clock by 3 ms
including 1 ms of error. For each pair, its mean clock rate must
lie between (lag change ±6 ms) divided by elapsed time. Let L be
the greatest lower endpoint and H the least upper endpoint.
If L exceeds +50 ppm or H is below −50 ppm, the cap rules out
3 m. Otherwise the minimum δ is max(0, (L−H)/2). These conditions
suffice because after subtracting the central slope the pairwise
interval constraints give a feasible clock by the envelope above,
using the two allowed endpoint slopes for forward and backward
extensions. [Code](../../experiments/receiver_flex.py) also solves
for the smallest residual at fixed δ by tightening the most
restrictive pair constraints to one picosecond resolution.

- **090.** Minimum δ is 0.23875 ppm with all marks or the original
  omission, 0.14837 ppm without 2199/2487. At δ = 0.25 ppm even
  the full set gives 2.952 m. None of the 157 deletions then
  requires more than 3 m.
- **119.** No solution with all marks under the total cap. Without
  3464/3558 the minimum δ is **36.86391 ppm**. Without 3451/3545
  it is 37.57262 ppm. For the first deletion the lag rises 9.1 ms
  over 84.494 s (3451/3545 to 3466/3560) and falls 26.3 ms over
  548.0736 s (3478/3572 to 3480/3574). The mean rates must reach
  at least +36.689 and at most −37.039 ppm respectively. These
  intervals set the threshold. The original 73.6194 s contrast
  includes the omitted link and cannot measure this rate change.

Capping only the central rate would allow the actual rate to exceed
50 ppm. At δ = 50 ppm that alternative takes 119 to 2.712 m on
all links and 1.790 m after a deletion, versus 3.389 and 2.156 m
under the original cap. The clock assumption changes the conclusion
even without removing a link.

## Why a low bound can occur at a distance

On the actual link times we constructed noiseless direct-path lags
for one emitter at 20 m and for one emitter with separation growing
linearly from 20 to 30 m. Both scored zero on both days under the
original variable-clock model. Offset absorbs the fixed path and
drift absorbs the linear change. Alternating emitters at 20 m gave
18.498 m on 090 and 18.489 m on 119. These are constructed examples,
separate from the reviewer's noisy simulations. No biological
replication or evidence for a specific source follows.

**Next test.** Measure offset and rate changes with independent timing
references bracketing the calls, check the limiting marks against raw
multichannel audio and repeat on a new encounter with localized callers.
