# Does an intervening start bring an overdue role back sooner?

**If A was already more than half a second late when B started,
A returned within a second in 5 of 13 scored cases.** Giving
a quick return extra weight made the timing forecast worse by
154 ms. Another 18 opportunities in that subset were unresolved.
The apparent 10/10 in the earlier sample depended on selecting
by **when A eventually came back**. Whether a whale adjusted to
another remains open.

[T02](shared-rhythm.md) · [#3683](https://github.com/DenisSergeevitch/whales2human/pull/3683)
· @dKosarevsky with Codex · 27 December 2026 · exploratory.
[Plan before scoring](https://github.com/dKosarevsky/whales2human/blob/2a3ec4394478daeb23731949b219ee80b58dac63/experiments/pending-beat/plan.md)
and [subsequent checks](../../experiments/pending-beat/plan.md).
[Joining guide](joining-summary.md) · [S19A](../../SOURCES.md#s19a-retagged-deployment).

## Reverse the forecast

[#3682](https://github.com/DenisSergeevitch/whales2human/pull/3682)
asked when B started given a late A. In ten cases B had started
while A was still pending. All ten A starts followed within one
second of B. Seven B starts came before the delay even reached
half a second. Only three came after that threshold.

Here we predict **A at B's start**. Project A's next beat using
its last two to five intervals. Choose the most recent other
role B just before the beat. If B enters during the next half
period while A is still pending, forecast the remaining wait for
A, conditional on a start within ten seconds. Keep the forecast
even if A ultimately misses that half-period window.

Own uses A's period and the time already elapsed. Quick doubles
the weight of waits up to one second in that distribution and
renormalizes. Compare their median forecasts. Below are mean
absolute errors in seconds, averaging within date group then
equally across groups. Counts are raw. Rows overlap.

| Selection | Within 1 s | Groups | Own | Quick | Saved (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Previously selected ten | 10/10 | 3 | .711 | .373 | +338 |
| Others | 15/28 | 8 | 2.548 | 2.579 | −32 |
| All scored | 25/38 | 8 | 2.161 | 2.136 | +24 |
| B at most .5 s past beat | 20/25 | 7 | 2.195 | 2.102 | +92 |
| B over .5 s past beat | 5/13 | 4 | 2.976 | 3.129 | −154 |
| A steady | 2/4 | 4 | 1.884 | 1.919 | −35 |
| Both steady | 1/3 | 3 | 2.261 | 2.382 | −121 |
| Wait over 150 ms | 13/26 | 5 | 2.999 | 3.189 | −190 |

At CSV line 1789 B entered .866 s past A's beat. A started
.260 s later (1790). At 1629 B entered .731 s past the beat
but A took another 7.081 s (1631). The old upper limit drops
that second example. Of all 38, those back before the limit
were quick in 23/23, those beyond it in 2/15. Even among the
old ten only two had a remaining window of at most one second.
Conditioning the own clock on the old limits predicts 7.29 quick
returns in ten. Selection favors short waits without forcing all
ten. No independent-trial probability is implied.

## Is it specific to B?

At the same delay past another projected beat in the same
conversation and ordered roles, require both roles still pending.
Use the nearest such beat before checking its outcome. Of 38,
six lacked a control and 12 controls lacked a scored return.
Among 20 pairs in four groups, **13 real vs 7 control** starts
were followed by A within a second. Quick saved 61 ms at real
entries and cost 68 ms at controls. But only four pairs in one
group had A already over .5 s late. They gave 1 vs 0 quick
returns and costs of 300 vs 283 ms.

Post-score breakdown, same 20 pairs with 20 distinct control
anchors. The bins preserve the denominator.

| A wait | Real | Control |
| --- | ---: | ---: |
| Through 150 ms | 6 | 2 |
| Over 150 ms through 1 s | 7 | 5 |
| Over 1 s | 7 | 13 |

Eight pairs were quick only at real entries and two only at
controls. The group-equal quick-rate difference was +10.7
percentage points, ranging from −19.0 to +47.6 dropping one
group. The corresponding advantage in savings ranged from
−139 to +381 ms. Shared activity and calls already being
prepared can produce nearby starts.

## How much depends on the date?

| Tag group | Quick / scored up to .5 s past beat | Over .5 s | Own error (s) | Quick error (s) |
| --- | ---: | ---: | ---: | ---: |
| 061b | 10/12 | 2/7 | 1.632 | 1.609 |
| 078a | 1/1 | — | 1.037 | .675 |
| 085a | 6/7 | 2/3 | 1.441 | 1.301 |
| 090b + 091b | 2/2 | — | 1.118 | .717 |
| 103a | — | 0/1 | 2.686 | 3.204 |
| 106a | 0/1 | 1/2 | 5.295 | 5.365 |
| 119b | 1/1 | — | .754 | .528 |
| 133a + 134a | 0/1 | — | 3.321 | 3.689 |

Only two groups reached five scores, five required. Quick won
24/38 but missed the 50 ms criterion. Omitting one group gave
−29 to +102 ms saved overall and −233 to −32 ms for the 13
already late. A constant .5 s wait scored 2.125 overall, ahead
of Quick. Shared and fixed clocks gave 2.326 and 2.292 s,
2.226 and 2.198 with doubling. Halving the weight gave 2.225 s.
Disjoint windows saved 26 ms on 36. Excluding 061b saved 25 ms.
Omitting 119b, 090b and 091b together cost 72 ms. With only ties
excluded Quick cost 34 ms on 114 and 44 ms on 51 already late.

Post-score checks show why dropping near coincidences alone is
hard to interpret. On the five groups that survive the 150 ms
cut, Quick already cost 159 ms before removing any cases.
On the three groups with both entry times, group-equal quick
rates were 56% vs 48% and savings +9 vs −32 ms. For the binary
within-one prediction the mean squared error improved from
.237 to .225 overall, but worsened from .224 to .283 for the
13 late entries. For real and control pairs it went from .263 to
.256 and .236 to .264 respectively.

## Replay and limits

Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant's
[retagged table](../../SOURCES.md#s19a-retagged-deployment),
Dominica Sperm Whale Project. Separate data terms unclear.
Save the linked CSV outside the repository as
`../metronome19.csv`. Python 3.10+ standard library, pinned
SHA-256 checked, no manual scoring.

```sh
python3 -I experiments/pending-beat/run.py ../metronome19.csv
```

Issue lines give tag, anchor, B, A, offset, status, steady
flags and wait. Summary rows give cases, groups, within-one
count, Quick wins, group-equal rate and savings, then own,
Quick, shared, fixed, half weight, constant, shared doubled
and fixed doubled errors and omission range. A separate scan
from B using integer ticks, a sorted click list and bisection
recovered all 63 issue-target pairs including unresolved ones,
the main losses and the late split. Truncating at each B
preserved the projected histories with quality flags frozen.

Of 3,041 marks across 185 blocks, 806 lacked A pace, 968 had
an early A, 307 lacked recent B, 142 lacked B pace and 486
failed history checks. Of 332 projections, 212 lacked B in
the window, A came first or tied in 53 and four B marks were
flagged. Of 63 issues, 20 lacked A within ten seconds and five
had a flagged A. The 38 scored here differ from the 38 in
#3682. If every unresolved mark could be recovered with a wait
within ten seconds, the quick counts could span 20–27 of 32
up to .5 s past the beat and 5–23 of 31 after. These are
sensitivity bounds. Missing marks do not establish silence.

Fourteen previously studied dates, one tag each. Labels can
pool animals. The flags use complete marks retrospectively.
Direct paths, movement, masking, hearing and distinct callers
are unverified. Seek continuous, independently localized pairs
where A is already overdue when B starts, retaining long waits
and comparable moments without B.
