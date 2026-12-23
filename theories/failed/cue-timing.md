# T-804 · How far into the future would a 2 ms saving reach?

**Retire the forecast.** A common nondecreasing curve through zero
and one-to-one reassignment of cues save **2.953 ms** with all 509
answers visible. To save even 2 ms this way requires a cue from at least
**15.888162 s** in the future. The gap being predicted lasts at most
0.6 s. Learning the curve on other dates and using the cue actually
present increased the average miss from **22.951 to 26.259 ms**.

[@astandrik](https://github.com/astandrik) with OpenAI Codex ·
[PR #804](https://github.com/DenisSergeevitch/whales2human/pull/804) ·
[Quick check](../../experiments/cue-timing/README.md) ·
[Derivation](../../experiments/cue-timing/method.md)

## Which two ideas are being combined?

A coda is a short series of clicks. At the second click of coda B, predict
the gap to B's third click. A is the previous coda with a different
local role. Compare A's second gap
with its expected length. If A ran late, should we predict a longer gap
for B? Keep B's history, the opening gaps, activity and the 15 neighbours
from other dates fixed. A shared pace could explain a match.

[@GusevV1987's #88](third-click.md) added a quarter of A's deviation,
raising the miss to 25.502 ms. Repeating B's opening cost 23.911 ms.
[Our #346](https://github.com/DenisSergeevitch/whales2human/pull/346)
let the weight vary and reassigned deviations once each within a recording
and ordered pair of local roles.
[@GusevV1987's #499](https://github.com/DenisSergeevitch/whales2human/pull/499)
kept the pairs but allowed a common monotone curve. Here we change **both**
and ask when the assigned evidence would have become available.

| Best saving over context with all answers in hand, ms | Recorded pairs | Best reassignment |
|---|---:|---:|
| One signed linear weight | 0.144 | 0.954 |
| One step away from zero | 1.413 | 2.411 |
| One nondecreasing curve through zero | 1.498 | **2.953** |

The linear row follows #346 without clipping. The last row is identical
with or without clipping to 15–600 ms. Allowing a free intercept gives
1.508 and 2.965 ms. A curve that can reverse direction falls outside this
limit, as #499 showed. The [two-slot control](../../experiments/cue-timing/method.md#two-slots)
shows why crossing only in the last column can occur even when the two
orders are independent.

## One assignment sets the time boundary

In the [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues) from
Sharma and colleagues, Project CETI and the Dominica Sperm Whale Project,
the 509 targets form 133 groups. For **none of the 3,003 pairs** within
groups was the later A3 marked by the earlier B2. Even the closest such A3
came 325.579 ms after the earlier B3. With one cue required per target,
no skips, no additions and no reuse, the first target takes its own cue.
The next target faces the same choice. The recorded order is forced.

Allow a lead of 15,888,161 microseconds on the full deviation, which
needs the donor's B2 for context. The upper bound is **1.997216 ms** rounded. One microsecond later a **single new assignment** becomes possible. A feasible set of pairs then saves **2.092592 ms**. These are
rounded displays of [integer comparisons](../../experiments/cue-timing/method.md#the-lead-test).

On 26 March 2015 the cue computed for B row **1851** can now be given
to B row **1845** in `sw085a002_9376` (CSV header is row 1). Every
solution meeting the target at that smallest lead needs this assignment.
Other changes are needed too. Even granting the entire deviation at A3
would require a 15.247344 s lead, with the same decisive pair.

The sixth mark on A row 1844 precedes B row 1845's first by just **54 µs**.
That flags possible overlap. It does not identify a caller or an echo.
After locating this case we [specified three sensitivity checks](../../experiments/cue-timing/clock-plan.md).
The curve passes through zero in each.

| What may be reassigned | Targets scored | First sufficient lead at donor B2 |
|---|---:|---:|
| All original groups | 509 | 15.888162 s |
| Keep row 1845's cue in place | 509 | 17.254383 s |
| Keep all 83 flagged cues in place | 509 | 31.674595 s |
| Drop those 83 and reweight dates | 426 | 12.173392 s |

Keeping a cue in place preserves its error in the score. Dropping a case
also changes the fitting problem. The screen uses B3 and can only be
applied retrospectively. The precise leads describe the rounded tables.

## What could be forecast on another date?

On six training dates we matched large deviations to large residuals
within each group, using five dates for each training context. On the
seventh date we used the real current deviation. Each date receives equal
weight. Positive savings mean smaller absolute errors. All entries are ms.

| Test date | Cases | Context error | Learned error | Saving on test | Saving with answers¹ |
|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 22 | 8.783 | 14.420 | −5.637 | −0.100 |
| 2014-04-24 | 12 | 27.407 | 21.742 | +5.665 | +13.484 |
| 2014-04-29 | 5 | 17.858 | 24.847 | −6.989 | +2.359 |
| 2015-03-02 | 324 | 31.422 | 40.429 | −9.007 | +0.098 |
| 2015-03-19 | 50 | 29.071 | 35.499 | −6.428 | +1.688 |
| 2015-03-26 | 57 | 24.794 | 25.367 | −0.573 | +2.517 |
| 2015-03-31 | 39 | 21.324 | 21.509 | −0.185 | +0.623 |
| **Equal dates** | **509** | **22.951** | **26.259** | **−3.308** | **+2.953** |

¹ One jointly fitted curve and reassignment on all seven dates.
The 509 triples share 917 codas in 50 recording labels. They are
not independent trials. Removing one date at a time from the scored
forecasts leaves savings from −4.803 to −2.358 ms. Removing 24 April
even from the neighbour bank and **refitting with answers** leaves a
maximum of **1.677 ms** on 497 cases.

The forecast improved 172 cases, tied 69 and worsened 268. On 19 March
(S01 rows 1381, 1383, 1384), B's gap was 259.369 ms. The context gave
254.149 ms. A was 158.969 ms early, so the learned rule subtracted
99.833 ms and turned a 5.220 ms miss into 105.053 ms. An additional start between B1 and B2 flags this case. The 426-case screen still lost 3.111 ms.

A single step saved just 0.040 ms on held dates. The original-pair
training in #499 lost 0.622 ms. Allowing reuse and taking the lower
median of cues so far lost 0.450 ms. [Other sensitivities](../../experiments/cue-timing/method.md#other-checks)
did not rescue the forecast.

With training frozen, the 106 other cases from
[Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) and
[Gubnitsky et al.](../../SOURCES.md#s04-may-recordings) gave 43.476 ms
versus 41.765 for context and 39.708 for repetition. We excluded 644 birth
cases following [#159](https://github.com/DenisSergeevitch/whales2human/pull/159).
Three dates fall short of four. Transfer remains inconclusive.

## What this changes

**Before searching for a better match, count which alternatives were
available at decision time.** This test can be run without fitting a
curve. Reassigning every cue after a shuffle leaves the same search space,
so recovering the same optimum says nothing about the original partner.

This exploratory audit reuses known outcomes. The bound concerns one
shared curve on fixed annotations. A different curve per date, new donors,
reuse or a new context changes the question. B had already started.
Neither the recording clock nor the local labels establish who heard
whom. A biological test needs new encounters with independently localized
callers, an advance rule for using cues and B3 marked blind to A's delay.
