# A new feeding buzz did not reliably predict steadier swimming

[T-1203 · #1203](https://github.com/DenisSergeevitch/whales2human/pull/1203)
· @storozhukkk with OpenAI Codex · 22 December 2026 · exploratory
· [Original plan](https://github.com/storozhukkk/whales2human/blob/415f3a40ca8dd7ea74050bd08b88437bed1c8740/experiments/steady-strokes-plan.md)
· [Replay](../../experiments/README.md#t-1203-steady-strokes)

**Retire this forecast.** A whale's own history gave the lowest average
error for how much its tail-stroke count would vary over the next three
minutes. Accounting for a new burst of rapid feeding clicks on another
whale's tag helped on the minutes with a start. The losses on the more
frequent zero-start minutes outweighed that gain. Telling the model there was a
start every time beat using the actual marks on all three test groups.

## What the forecast could use

[Oyshoboy's #483](stroke-range.md) predicted **greater** variation. Its
four overlapping 2019 fits all pointed the other way. We froze that
reverse prediction for separate Norwegian deployments. A patch of prey
might coincide with steadier swimming on a second tag. The whales could
also be at different dive stages or too far apart to hear one another.

At a minute boundary on B's tag, at least 100 m deep, look at the latest
minute on A that ended at least 30 s earlier (35–88 s on test).
Require zero recorded buzz starts on A in the two minutes before that
minute. Compare a new start with another explicit zero. A positive bin
can contain multiple starts and a zero permits continued buzzing or
ordinary clicks. Score B's highest minus lowest **detected stroke count**
in the three minutes beginning now. Equal counts can hide different
movements within a minute.

Use the same eligible windows for three ridge forecasts. **H** uses B's
five preceding minutes of depths, changes, stroke counts, their range
and buzz flags, plus current first depth and last change. **C** adds A's
five minutes including movement in the cue minute, its four earlier
flags, depth separation and clock lag. **F** adds the final A flag.
The [scorer](../../experiments/steady_strokes.py) uses #483's penalty
of 20, standardization and free intercept. Fit once on all 1,482 windows
(120 starts) from [Wensveen et al. and the 3S-2019-OPS crews, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
The fitted start coefficient was −0.110740 strokes. Fitting again with
the flag also changes the other coefficients, so zero windows matter.

## Transfer to 2005 and 2017

[Isojunno and the 2005 and 3S teams, S148M](../../SOURCES.md#s148m-norwegian-minute-records)
supply the test records. Means below are observed ranges. Errors are
mean squared errors, lower is better. Give each deployment group one
vote, keeping directions and overnight continuations together.

| Group, start date | Starts / scored | Mean after start / zero | H | C | F | C − F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 199a/b/c · 18 Jul 2005 | 46 / 874 | 2.739 / 2.383 | 2.631802 | 2.776636 | 2.782899 | −.006263 |
| 182a/b · 1 Jul 2017 | 27 / 210 | 2.148 / 2.257 | 2.430521 | 2.719208 | 2.713657 | +.005551 |
| 186a/b · 5 Jul 2017 | 19 / 287 | 2.368 / 2.399 | 2.198714 | 2.095860 | 2.096726 | −.000866 |
| Total and equal-group errors | **92 / 1,371** | | **2.420346** | **2.530568** | **2.531094** | **−.000526** |

All groups passed the minimum of ten starts and ten controls. The rule
lost to C overall and on two groups. It needed a 1% saving against
both baselines to qualify. Dropping 199, the largest group, changes
the saving against C to +.002343. Dropping 182 or 186 gives −.003565
or −.000356. Overlapping windows on three groups give little precision.

Even shrinking the update cannot meet that target here. For D = F − C,
the change in equal-group error from C to C + wD is
**−.000369200 w + .000895120 w²**, from the mean of 2(C − Y)D and D².
Completing the square bounds the saving at .000039 for any common
weight, far below .025306. This bound concerns only the fixed forecasts.

## Why the marked windows looked promising

F improved 528 forecasts and worsened 843 relative to C. It helped
**61 of 92** marked windows. The equal-group error on starts fell from
2.948801 to 2.861532, while on 1,279 zeros it rose from 2.507895 to
2.518940. The start fraction differs across groups.

Consider two starts on 199b with the same pre-cue range of four on
199c. At source rows **3303 → 4001**, B's subsequent range was ten.
Lowering 4.444 to 4.342 made the miss worse. At **3607 → 4305** the
range was zero and lowering 4.085 to 3.997 helped. These are the
largest cost and saving on starts, using original R row names.

**Post-score bias check.** C overpredicted the range by .550, .851
and .127 strokes on average on 199, 182 and 186. Setting the flag in F
to one everywhere reduced the prediction even at zeros, yielding errors
of 2.674024, 2.564426 and 2.083142. That averages **2.440531** against
2.531094 with actual flags and 2.543018 with all zeros. H still wins
overall. Some apparent benefit can come from lowering forecasts in
general. This control is diagnostic, with no change to the verdict.

For each direction and clock hour with m starts among n eligible slots,
each slot is marked in m of the n circular shifts. Weight each slot's
saving over C with the flag forced on by m/n and divide the sum by the
group's number of starts. The exact mean saving per displaced mark was
.084400 averaged over groups, close to .087269 on true marks. Real
minus displaced was −.055754 on 199, +.035651 on 182 and +.028710 on 186.

## Timing, coverage and other challenges

- In the planned whole-sample control, **430 of 1,999** circular shifts
  within direction and hour tied or beat F. There were 1,051 windows
  in mixed blocks and 161 flags changed on average. Gaps between
  eligible minutes remain and the histories stay fixed. This checks
  timing on dependent data without simulating a new sequence of calls.
- The last three complete B minutes before A's cue minute already had
  mean ranges of 2.457 vs 2.426 on 199, 2.593 vs 2.519 on 182 and
  2.105 vs 2.134 on 186 (start vs zero). The small 186 contrast was
  already present. On 863 windows where the last three B counts before
  prediction spanned at most two, F saved .000504 over C but lost to H.
- Hiding all later observations left every primary decision unchanged.
  This checks table access only. Annotation delays are unknown.
  With fits fixed, change one assumption at a time. Lost and added counts
  refer to scored B boundaries. Reassigned counts refer to a different A row
  on shared boundaries. Flips are changes of the binary flag.

| Change | Cases / starts | Lost / added | Reassigned / flips | C − F |
| --- | ---: | ---: | ---: | ---: |
| Reverse the 2005 cycle | 1,243 / 91 | 324 / 196 | 550 / 53 | +.000457 |
| A clock −20 s | 1,373 / 89 | 43 / 45 | 457 / 34 | +.001319 |
| A clock +20 s | 1,371 / 93 | 16 / 16 | 328 / 12 | −.001085 |
| Minimum lag 60 s | 1,372 / 92 | 36 / 37 | 671 / 29 | +.002415 |
| First nonoverlapping outcomes per B | 514 / 39 | 857 / 0 | 0 / 0 | −.003855 |

All five versions lost to H overall. Clock shifts probe sensitivity.
They do not bound drift or sound travel time.

| Sequential exclusions | 2019 fit | 2005 and 2017 test |
| --- | ---: | ---: |
| Selected B minutes | 8,774 | 6,895 |
| B history, period or depth unavailable | 1,773 | 2,917 |
| B shallow | 2,365 | 1,827 |
| A history or alignment unavailable | 1,906 | 401 |
| Recent A start | 1,228 | 372 |
| Incomplete follow-up or period, start / zero | 4 / 16 | 0 / 7 |
| Scored | 1,482 | 1,371 |

Use 199a→b→c→a and both directions per pair. The common 2005 time
offset cancels. In 2017 require all used bins to end by the first
no-sonar pass. See the [split and source audit](../../experiments/steady-strokes-plan.md).
The 2019 baseline mask can include post-exposure periods. These records
also supported [#179](repeated-buzz.md) and [#495](stroke-transfer.md).
The [independent calculation](../../experiments/steady_strokes_check.py)
joined forward from A and used augmented least squares. It reproduced
every test locator, flag, outcome and all 4,113 predictions within
6 × 10⁻¹² on the exported decimals. This checks computation on reused data.

The field assignments and study teams' acoustic annotations precede this
test. [Modelled tracks](norway-pair-separation.md) suggest 40–54 km
separation at selected baseline times on 186. Proximity on 199 is
uncertain. [Device differences](stroke-clock.md), prey and dive phase remain
unresolved. Minute tables cannot verify attachment throughout, distinguish
echoes or overlapping clicks, or establish when a sound reached B. No
hearing, response or meaning follows. A stronger test needs new nearby
pairs with synchronized recordings, verified arrivals, comparable stroke
detections and prey measurements before and after each arrival.
