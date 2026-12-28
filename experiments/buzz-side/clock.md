# Does a second change which tag we predict?

T-1286 · @storozhukkk with OpenAI Codex · 26 December 2026
· [Protocol](clock-plan.md) · [Output](clock-output.txt)
· [Original result and revision](../../theories/failed/buzz-side.md)

When exactly one tag records a start, which tag is it?
**The corrected forecast beats shared context on three pairs and
both baselines on only two.** The same pairs win for every fixed
offset of up to one second per tag. Moving seven individual starts
can cost the third win over context. We found this counterexample
while [reviewing #3375](https://github.com/DenisSergeevitch/whales2human/pull/3375#issuecomment-8095452420).
This is a replay on previously scored whales. We knew the result
when documenting the sensitivity analysis.

## Why the decision changed

[The chart audit by @sergey-nechaev](../buzz-marks/README.md)
restored starts in 140 minutes on 244a and 117 on 255b.
[@Waland2's event audit](https://github.com/DenisSergeevitch/whales2human/pull/3375)
connected those minutes to the event archive. Here we start from the
archived times directly and score the [original forecast](plan.md).
The disputed zeros on 243a are outside these pairs. We kept all
1,121 target pairs, the [original exclusions](README.md#views-and-screening)
and the original training data. We rebuilt the five-minute histories
and outcomes together. A minute used more than once always gets the
same mark.

H uses own history. C adds the shared context. F adjusts C by the
other tag's latest unexpected start. A single is a window with a
start on one tag only. Positive differences below mean F has lower
log loss in nats per single, weighting the four pairs equally.
The last column applies [all the original criteria](plan.md#what-would-defeat-it).

| Event times | Singles | H − F | C − F | Pairs beating C | Decision |
| --- | ---: | ---: | ---: | ---: | --- |
| Original minute flags | 510 | −.008582 | +.000631 | 2 | Retire |
| Archive UTC | 556 | +.019961 | +.009463 | 3 | Candidate |
| Every start 1 s earlier | 555 | +.017922 | +.008354 | 3 | Candidate |
| Every start 1 s later | 555 | +.015889 | +.008188 | 3 | Candidate |
| Seven individual moves | 558 | +.016986 | +.006991 | 2 | Retire |

| Pair at archive UTC | Windows | Singles | H − F | C − F | Misses H / C / F |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 503 | 218 | +.028432 | +.009393 | 53 / 52 / 45 |
| 244a/245a | 181 | 102 | **−.010754** | +.001089 | 15 / 17 / 15 |
| 255b/c | 259 | 161 | +.025948 | **−.002018** | 15 / 11 / 13 |
| 259a/b | 178 | 75 | +.036217 | +.029388 | 29 / 26 / 26 |

**Why only two pairs beat both baselines.** On 244a/245a adding
shared context makes the forecast worse than own history alone.
The partner update recovers .001089 nats per single but still
trails H by .010754. H and F each miss 15 times, yet H assigns
better probabilities. On 255b/c F beats H but loses to C.

The [original rule](plan.md#what-would-defeat-it) requires mean
savings of at least .002 against each baseline and a positive
C − F on at least three pairs. The third win over C comes from
244a/245a. Reporting H − F by pair after
[@sergey-nechaev's review](https://github.com/DenisSergeevitch/whales2human/pull/3425#issuecomment-8098235654)
clarifies the limit of that rule. The decision stays *candidate*. In the
[earlier replay](../buzz-marks/README.md#the-verdicts-that-change),
leaving either of two dives on 244a unrepaired cost the third win.

The biggest gain is on 259a/b, which has the fewest singles.
The middle 95% of the 256 ordered resamples of four pairs runs
from −.000465 to +.022313 for C − F.
It includes zero. Neighboring windows share histories. More precise
timestamps add no independent encounters. The [seven-event example
below](#if-individual-starts-can-move-separately) affects a different
pair from the one with the two decisive dives.

## If one offset applies to the whole recording

Move each tag's starts relative to its own minutes. A crossing
occurs when a start reaches either edge. Keep only distinct patterns
of presence in the minutes used by the forecast, including the
alternative matches under the original ±15 s controls. There are
120 × 15 × 36 × 12 = **777,600 combinations**. Mean C − F spans
+.006334 to +.011078. Only 241a/b and 259a/b beat both H and C
in every combination. Each pair's score depends only on its own
two offsets, so we can check both gains together for each option.

| Pair | H − F range | C − F range | Options beating both |
| --- | ---: | ---: | ---: |
| 241a/b | +.018508 to +.030403 | +.003098 to +.010476 | 120/120 |
| 244a/245a | −.012210 to −.008224 | +.000941 to +.004903 | 0/15 |
| 255b/c | +.018656 to +.028910 | −.002655 to −.000561 | 0/36 |
| 259a/b | +.025571 to +.041140 | +.023950 to +.029493 | 12/12 |

[The replay](clock.py) evaluates each pair separately, checking that
the next pair always starts at the same random generator state. Pair
minima bound the mean, each omission and the worst alignment. For
rotations it sums the four loss differences at the same rotation
index. It can skip any index whose sum of minima already exceeds the
tie tolerance. At most 10 of 999 rotations tie or beat F. Even the
worst omission leaves +.000461 and the worst alignment +.000566.

If the **whole clock** moves, the starts move with the minute grid.
With up to 2 s of relative offset per pair, in tenths of a second,
no target match changes. The signed lag still changes. Mean C − F
ranges from +.009445 to +.009481 and the decision holds.

## If individual starts can move separately

On the nominal matches, [the second calculation](clock_events.py)
connects movable starts whenever they can affect the same window.
It evaluates every choice within a connected set and combines the
changes to total losses and single counts before dividing. This
keeps repeated uses of a start together. Across all choices the
smallest mean C − F is +.004579, above the .002 threshold. The
requirement to beat C on three pairs is vulnerable.

On 241a/b, 21 starts can affect the nominal windows. **3,190 of
2,097,152** choices lose the positive sign. The fraction describes the choices
we enumerated. We have no measured error distribution.

To reproduce the smallest loss of a winning pair, take the one-based
row numbers in the full 53,567-row S2648R event table before filtering.
Move 26308, 27753, 28345, 29690, 29869 and 30139 earlier by one second.
Move 28764 later by one second. Leave all others fixed. On 241a/b,
C − F falls to −.000496. No six moves cost a win over C. The
smallest allowed radius that can lose a win on the millisecond grid
is 992 ms. The example above uses the full second. None of the seven
starts is on either repaired tag.

We checked the full decision on that example. For other individual
moves we bound the gains and count sign changes only. No new
evidence separates a partner response from discounting one's own
last mark, which [gives identical side odds](../../theories/failed/buzz-side.md).
The [listener guide](../../theories/current/listener-summary.md)
explains why shared activity matters. Test one recipient's absolute
probability on new close pairs with verified sound arrivals.

## Replay from the repository root

Use the [same environment and two original files](README.md#run-from-the-repository-root)
in an external directory D. P is the Python executable from that setup.
Add the v1 archive below. There are no manual labels or dependencies
on an unmerged branch.

```sh
curl -fLsS --retry 2 'https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1' -o "$D/experiment_clean.RData"
"$P" -I experiments/buzz-side/clock.py "$D"
```

Compare with [clock-output.txt](clock-output.txt). Keep assertions
enabled. The readers verify all three SHA-256 digests. For each of
the five direct runs [check.py](check.py) independently rebuilds
keys and flags, refits by weighted least squares and checks every
forecast probability to absolute tolerance 1e−9. It shares the
decoding and the same recordings. OpenAI Codex wrote and ran the
two calculations. No independent field validation is claimed.

Credit Saana Isojunno and the 2005 and 3S teams for [S148M](../../SOURCES.md#s148m-norwegian-minute-records),
Wensveen et al. and 3S-2019-OPS for [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags),
and Burslem, Miller and Isojunno and the acoustic audit teams for
[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals). We used
the [T-2648 layout](../click-imprint/intervals.py) to read deployment,
UTC and label. We did not reassign callers, verify attachment, measure
hearing or treat missing labels as silence.
