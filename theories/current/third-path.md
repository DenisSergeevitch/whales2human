# T-726 · Could the references ever distinguish an intermediate path?

[#726](https://github.com/DenisSergeevitch/whales2human/pull/726) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Original plan](../../experiments/third-path-plan.md) · [Coverage check](../../experiments/third-path-coverage.md) · [Code](../../experiments/third_path.py) · [Replay](../../experiments/README.md#third-path)

**No reference set could exclude both wearers at 1 ms, whatever
lag the target had.** Of 110 uncredited calls, 11 had nearby
references in both directions. Ten fit either endpoint. One failed
even the free model. The plan required 20 targets for retirement.
More targets with the same limitation would still leave assignment
unresolved.

## Can we rule out both wearers?

[#606](https://github.com/DenisSergeevitch/whales2human/pull/606)
raised the issue of calls marked nonfocal on both tags. Here use all
such matches with local context, without a reply deadline. #297 and
#489 estimate or bound travel, #638 and #640 test particular paths,
and #650 uses pulse measurements. This is a retrospective necessary
condition after both records end. It is not a behavior prediction.

For alphabetical tags A,B, let C be clock offset and D ≥ 0 be travel
time between tags. Under the simplifying assumption that a wearer
emits at its tag, the lag B minus A is C+D for A and C−D for B. By
the triangle inequality a third source can lie anywhere in this lag
band as a necessary timing condition. An endpoint fit need not mean
the wearer made the sound.

At each reference or target onset introduce C and D in ms. Bound their
changes between adjacent observations by 0.05 and 4 ms per second of
A time, respectively. These are assumptions. Minimize a common absolute
error e with a linear program. At directed references constrain the
observed lag to within e of its credited endpoint. At the target test
four alternatives separately.

- No target constraint, to check the references.
- Observed lag between C−D−e and C+D+e, the free path.
- Within e of C+D, then separately within e of C−D.

A target would distinguish a free path only if the second fits and
both endpoint tests fail. Require it to survive deleting any reference.
Different feasible fits may use different clock and travel tracks.

## Could any target lag discriminate?

**Post hoc check prompted by Denis Sergeevitch, 22 December 2026.**
Keep the links and reference sets fixed. Withhold the target lag,
retain its time and allow 1 ms error per reference. Minimize D at
the target under the original clock and travel constraints.
The minimum was zero for all 11 targets and all 50 masked controls
at each tested travel rate (1, 4 and 8 ms/s). This is a feasible
value of the model. The animals' actual separation remains unknown.

The feasible clock and travel tracks form a convex set. Project it
onto the lag at each endpoint and allow the target error e. Each
projection is an interval because its lag is linear in C and D.
If even one track allows D ≤ e, the intervals [C−D−e, C−D+e]
and [C+D−e, C+D+e] overlap on that track. The two full projections
therefore overlap too. Their union covers the free model's entire
lag range, from the lowest allowed lower endpoint to the highest
allowed upper endpoint. The endpoint that fits can depend on the lag.

**Before scoring another target**, require the references alone to
force D above the error allowance, then check that the two projected
intervals actually leave a gap. The first condition is necessary and
may still be insufficient. Seek independent synchronization. A new
selection must also avoid using the held lag to choose references.

## Coverage and outcomes

[S19A](../../SOURCES.md#s19a-retagged-deployment) has 3,933 rows on 23
tags over 14 dates. Complete positive intervals for 3,919, of which
3,863 have ≥4 clicks. Across ten same-date tag pairs, matching equal
counts and every gap within 2 ms, unique both ways, gives 308 links.
Three lack another link within 60 s on both clocks and 100 ms in onset
lag. Of 305 kept, A alone has Focal=1 in 92, B alone in 48, both in
46, neither in 110 and nine have unknown credit. For each target take
all other single-credit links up to 60 s away on both clocks, earlier
or later. Require both directions represented. This removes 99/110
targets. It does not require bracketing.

| Date | Nonfocal targets | Both endpoints pass | Even free fails | Masked single-credit controls |
|---|---:|---:|---:|---:|
| 2014-04-29 | 8 | 7 | 1 | 15 |
| 2015-03-31 | 2 | 2 | 0 | 8 |
| 2015-04-01 | 1 | 1 | 0 | 27 |

All references alone pass at 1 ms. No exclusion reached the deletion
test. All 50 masked controls (19 A, 31 B) admit their credited endpoint.
At 4 ms/s, **45 of 50 also admit the opposite endpoint**. Recovering
the credited side among the possible fits has little specificity.
Reversing reference credits admits all 11 free fits and still gives
zero joint exclusions. Eight targets reuse
the same two references. Dropping April 29 leaves just three cases.

Following [@siriusfreak's review of #606](https://github.com/DenisSergeevitch/whales2human/pull/606#pullrequestreview-6439610419),
check all rows in each target REC for at least one positive wearer
mark. Ten pairs have one on each side, including the failure. Only
lines 2636/2727 lack any B mark of that kind. Both endpoints fit
there. None lack A alone. This does not establish complete labeling.

## Why the one failure cannot identify a third caller

CSV lines 3544/3638 precede A-credited 3545/3639 by 0.287 s on A.
The earlier observed lag exceeds the later one by 4.4 ms. Even a
free source cannot beat the upper endpoint C+D. That endpoint can
fall by at most 4.05 × 0.287 = 1.16235 ms, leaving an error of at
least (4.4−1.16235)/2 = **1.618825 ms** per observation in the
minimax sense. The fit attains this lower bound. The references
alone require .692215 ms. Reversing reference credits permits zero
error on the free target. The attempted bound using clock rate and
nonnegativity alone fails because D could fall arbitrarily fast.
The numerical bound requires the stated travel-rate limit.

- At .25 ms the references alone fail in eight cases. Two permit both
  endpoints, one B alone. At 2 ms ten permit both, one A alone.
  Median click lags and travel rates 1 or 8 ms/s retain the 10/1
  split at 1 ms.
- [After scoring](../../experiments/third-path-slack.md) compute
  min(endpoint errors) minus free error. This is the width of error
  allowances that would exclude both while admitting a free path.
  Its maximum is zero to nine decimal places in ms across these
  targets for the default and three sensitivity models. This numerical
  check does not cover arbitrary changes to path assumptions.
- Independently rebuilt links and propagated feasible (C,D) polygons
  at 1 ms, expanding by the two rate limits before clipping to each
  observation. Decimal arithmetic recovers ten both, one neither
  with free failure, and verifies the boundary at 1.618825 ms. No
  planned decision changed.

Mistaken matches, echoes, incomplete credits, displaced sources and
unknown motion can violate these conditions. No hearing, identity,
distance, absence or response follows from the fits.

## Scope and credit

[S19A](../../SOURCES.md#s19a-retagged-deployment), retagged table by Assayag, Gero, Paradise and Diamant (2026),
Dominica Sperm Whale Project field observations. Use the pinned version
in the replay. The repository lists Apache 2.0, separate data terms
unclear. No source table redistributed. Dates are reused. Multiple views
do not supply independent encounters. Codex planned the test, implemented
it, recomputed the main result separately and wrote this report.

Related work · [#297](https://github.com/DenisSergeevitch/whales2human/pull/297) · [#489](https://github.com/DenisSergeevitch/whales2human/pull/489) · [#606](https://github.com/DenisSergeevitch/whales2human/pull/606) · [#638](https://github.com/DenisSergeevitch/whales2human/pull/638) · [#640](https://github.com/DenisSergeevitch/whales2human/pull/640) · [#650](https://github.com/DenisSergeevitch/whales2human/pull/650)
