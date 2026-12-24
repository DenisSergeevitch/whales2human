# T02 · Were both clicks available in time to warn of a pause?

**Only two of ten warned returns had both clicks available by the
return.** In all ten cases the detector found the clicks somewhere
in its published three-second windows. For eight, the earliest
windows supplying them finished **5.6 to 2,139.3 ms too late**.
Even perfect detection in those windows could not fix the delay.

@aumkara with OpenAI GPT-6.3 Astra · 2026-12-21 · Exploratory
[shared rhythm](shared-rhythm.md) check. [Plan](../../experiments/warning-deadlines-plan.md)
`c0ce58da` · [window budget plan](../../experiments/warning-schedule-plan.md)
`2ebe313d` · [replay](../../experiments/warning_deadlines.py).

## What we compared

Two analyses use the same May 2018 recordings from
[Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings).
[@vezmenov's #466](https://github.com/DenisSergeevitch/whales2human/pull/466)
(`6fc6acf6`) uses human marks to ask which wait ends with a new call
from the tag wearer B. It lowers the odds if another voice A appears
to have paused. [@crimeacs's #296](https://github.com/DenisSergeevitch/whales2human/pull/296)
(`5094822c`) detects clicks inside short audio windows. Could the
published detections supply the evidence for the warning by the time
it was used?

We knew both results and the [independent count of repeated starts
and misses by role](https://github.com/DenisSergeevitch/whales2human/pull/296#issuecomment-7903281722).
We compare **completion times**. Neither study claimed to run this
combined forecast. We do not change either score.

### One day, two deadlines

- **2018-05-23, `sw143a`.** Only this date has published seed 137
  detections separate from training by encounter. May 20 includes
  another view of the training encounter. Across all nine May 23
  sheets, the export has 172 windows. Matching predictions in order
  to the nearest unused reference within 15 ms gives 1,238 hits,
  14 extra and 65 missed click occurrences (F1 **.969080**).
- **Original decisions.** Drop single-role sheets 1, 6 and 9 (22 rows)
  and disputed sheet 8 (32 rows). The five remaining sheets have 75 B
  and 43 A calls. No unordered marks or cross-role collisions within
  2 ms. We rely on #466's audio length check. Five terminal B calls
  leave 70 waits, all over .25 and at most 60 s.
- **Unit.** When a wait ends after time L, compare it with all waits
  in that clip lasting at least L. Each candidate at elapsed time L
  from its own B ending is one slot. One slot per comparison is the
  actual return. This gives 667 slots per cutoff, including repeated
  use of the same calls. We use only marks strictly before the cutoff:
  the comparison time, then 250 ms earlier.
- **Warning.** Any A row with at least two observed clicks whose
  latest click is 250 to under 2,000 ms old qualifies. A further
  click resets that row's timer. Count B endings under 60 s old (b)
  and A rows with two or more observed clicks and latest age 2 to
  under 60 s (a). The base weight is `(1+a)^.180 × (1+b)^−.204`.
  Multiply by .781 for a warning. Score the log probability of the
  actual return after normalizing weights within each comparison.

At onset we reproduce 35 comparisons with different warning states
and a mean gain of .002279 nats over the base. At 250 ms lead we
get 33 and −.004254. A wait's eventual length, role labels and B's
ending are given. This is a retrospective ranking test.

## A generous test of the two clicks

Give the detector the correct A row, age, latest click and an
unlimited choice of earlier clicks on that row. Look for two distinct
predicted clicks in chronological order, each within 15 ms of its
mark. Allow different windows in the same file. Each must contain
its reference mark, including the left edge and excluding the right.
The pair becomes available when both windows have ended. Take the
earliest possible completion, allowing zero computation time.

For comparison, use perfect picks anywhere inside each window.
Neither test asks whether the detector could identify a caller,
exclude competing clicks or determine that a pause continued.

| Cutoff and unit | Original warnings | Perfect, any time | Perfect, by cutoff | Detected, any time | Detected, by cutoff |
| --- | ---: | ---: | ---: | ---: | ---: |
| At onset, actual returns | 10 | 10 | 2 | 10 | **2** |
| At onset, all slots | 127 | 127 | 55 | 118 | **48** |
| 250 ms lead, actual returns | 11 | 11 | 1 | 11 | **1** |
| 250 ms lead, all slots | 125 | 125 | 54 | 114 | **45** |

At onset, 70 slots had late support and nine never had both picks.
Of those nine, seven had adequate windows by the cutoff. With a lead,
69 were late and 11 never had both picks, nine despite timely coverage.
The 127 and 125 slots use just 50 and 53 distinct latest A marks;
one onset slot has two eligible A rows and counts once. Moving the
completion deadline by ±.15 ms changes no decision.

### All warned returns

Times are **earliest completion minus cutoff** in ms. A positive
number means late. The perfect and detected completion times agree
at these returns. Sheet and row numbers start at one with the header
in row one. The final column pair uses a cutoff 250 ms earlier;
`—` means the original rule did not warn at that cutoff.

| Sheet | B rows | A row · click at onset | Delay | A row · click with lead | Delay |
| ---: | --- | --- | ---: | --- | ---: |
| 2 | 4 → 5 | — | — | 6 · 2 | 1730.717 |
| 4 | 3 → 4 | 5 · 5 | 436.333 | 5 · 5 | 686.333 |
| 5 | 4 → 7 | 6 · 5 | 85.167 | — | — |
| 7 | 5 → 8 | — | — | 9 · 2 | 1478.800 |
| 7 | 8 → 10 | 11 · 2 | 948.333 | — | — |
| 7 | 10 → 12 | 13 · 2 | 1286.183 | — | — |
| 7 | 18 → 19 | — | — | 20 · 3 | 457.900 |
| 7 | 19 → 21 | 22 · 2 | 2139.250 | — | — |
| 7 | 21 → 24 | 23 · 26 | −172.883 | 23 · 26 | 77.117 |
| 7 | 27 → 29 | — | — | 28 · 3 | 536.367 |
| 7 | 29 → 30 | — | — | 31 · 2 | 1694.683 |
| 7 | 30 → 33 | 32 · 4 | 1120.250 | — | — |
| 7 | 33 → 35 | 34 · 4 | 5.600 | 34 · 4 | 255.600 |
| 7 | 35 → 39 | 37 · 4 | −753.321 | 37 · 4 | −503.321 |
| 7 | 44 → 49 | 48 · 3 | 906.397 | — | — |
| 7 | 49 → 51 | — | — | 50 · 2 | 1273.450 |
| 7 | 51 → 53 | — | — | 52 · 2 | 1472.086 |

On sheet 7, B rows 21 → 24, the same A click warns twice. Its
support finishes 173 ms before the return, too late to give 250 ms
notice. At 19 → 21, the apparent pause inside a continuing call
highlighted in #466, the pair becomes available over two seconds late.

## Why dropping late warnings can improve the score

Keep the original base, cutoffs and comparison sets. Remove only
warnings lacking the specified pair. This asks which inputs carry
the result. It gives the system the true status of every unwarned
slot, so it cannot estimate the performance of a deployed detector.

| Keep warning if… | At onset | Omit one clip, range | 250 ms lead | Omit one clip, range |
| --- | ---: | ---: | ---: | ---: |
| Annotated (also perfect, any time) | +.002279 | −.001881 to +.004415 | −.004254 | −.010115 to −.000738 |
| Perfect, by cutoff | +.008981 | +.007081 to +.010966 | +.012424 | +.005594 to +.015812 |
| Detected, any time | +.000940 | −.003684 to +.003016 | −.005947 | −.012394 to −.000738 |
| Detected, by cutoff | +.007961 | +.006018 to +.009667 | +.011062 | +.005594 to +.014079 |

At 250 ms lead the sign reverses **even with perfect picks**. The
window schedule removes ten warnings on actual returns. Each had
reduced the numerator of the return's probability by a factor of
.781. Removing them adds `−10 × log(.781) / 70` = .035311 nats.
For timely detections, the changed denominators cost .019995 nats,
leaving +.015316 relative to the original gain. At onset the same
terms are +.028249 and −.022568. Missing evidence can selectively
remove penalties.

| Sheet | Returns | At onset: original → timely detections | 250 ms lead: original → timely detections |
| --- | ---: | ---: | ---: |
| 2 | 15 | +.005758 → +.001706 | −.013303 → .000000 |
| 3 | 18 | +.014298 → +.013572 | +.012678 → +.011277 |
| 4 | 3 | −.045426 → .000000 | −.045426 → .000000 |
| 5 | 9 | −.010467 → +.005418 | +.008269 → +.005418 |
| 7 | 25 | +.001852 → +.009544 | −.010583 → +.020904 |

## Would more windows be necessary?

After seeing those losses we tested the number of windows needed
for perfect coverage. Use **one schedule per clip for both cutoffs**.
For each warned slot cover the latest and any earlier mark on a
qualifying A row. A window of length 3 s containing mark x and
ending by deadline d can finish in `(x, x+3] ∩ [3, d]`. Use integer
nanoseconds. Merge overlapping or adjacent ranges for alternative
earlier marks. Check each choice of row and disconnected range.

For a given choice, take the earliest right endpoint and remove
all ranges it hits. Repeat. Each range forcing another endpoint
is disjoint from all earlier forcing ranges. They require at least
that many windows, so the construction attains the minimum. Sheet
7 required two choices, the others one each. All slots were feasible.

| Sheet | Published windows | Warned slots, both cutoffs | Covered by published timing | Adjacent windows from zero | Minimum windows for all |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2 | 18 | 6 | 1 | 0 | 3 |
| 3 | 25 | 17 | 14 | 3 | 5 |
| 4 | 6 | 2 | 0 | 2 | 1 |
| 5 | 15 | 7 | 4 | 3 | 3 |
| 7 | 54 | 220 | 90 | 53 | 48 |
| **Total** | **118** | **252** | **109** | **61** | **60** |

With the same window budgets, adjacent windows from time zero
cover 30/127 and 31/125 slots, including 3/10 and 3/11 actual returns.
The optimized schedule covers them all. It uses the answers to place
the windows. This shows a placement constraint; it gives no estimate
of recall on those unseen crops. A continuous stream would need
a schedule fixed in advance.

Sheet 7 supplies 220/252 slots and all timely detections at warned
returns. Without it, the published timing covers 19/32 slots and the
fixed schedule 8/32. The minimum falls to 12 of 64 windows. Every
single-clip omission leaves enough windows on every remaining clip.
Omitting May 23 leaves no test. We cannot infer individual identity,
absence of clicks, audibility or recipient behavior. A useful next test
would collect continuous, independently attributed calls on new dates,
run fixed windows with measured latency and include extra detections
as well as misses.

## Replay

Use Python 3.11+ with `xlrd==2.0.2`. Set `D` to the input root with
the [nine S04 first sheets](../../experiments/README.md#other-recordings)
and `JSON` to a new path outside the checkout for the seed 137 export
from #296. No audio, model weights or third-party evaluation code
are required. The script checks the worksheet and export hashes.

```sh
gh api -H 'Accept: application/vnd.github.raw+json' \
  repos/DenisSergeevitch/whales2human/git/blobs/0b099c77843bbcaa7e439eb0b4e54e9abea29806 > "$JSON"
python3 -I experiments/warning_deadlines.py "$D/S04" "$JSON"
python3 -I experiments/warning_deadlines.py "$D/S04" "$JSON" --details --schedule
```

Expect 149 and 1,972 lines. Detailed SHA-256:
`49e2588d1f7813ac8eac71c7b86f33744d2e5276b3b23d214e615bf991f175ce`.
`cue` gives lead (ms), sheet, B origin and target, candidate origin,
A row and click, earliest perfect and detected delays (ns; `inf`
if unavailable). `score` gives lead, completion margin (ns), rule,
sheet (0 for all), returns, warnings, warned returns, gain and gain
without that sheet. `schedule` gives lead, sheet, B origin, candidate
origin, actual return flag, published coverage, adjacent coverage
and optimized coverage. No manual matching.

A separate scan in decimal seconds checked 1,334 slots, 253 cue
comparisons and 108 score rows. An independent binary optimization
placed windows at 3 s or one nanosecond past a required mark and
matched all five minima. Any useful window can move left to one of
these points while retaining its required marks and meeting its
deadline. These are arithmetic checks on the same recordings.
