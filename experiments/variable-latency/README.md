# T-4278 · Can a variable response delay save compulsory adjustment?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Short explanation](../../theories/current/variable-latency.md) ·
[Plan](plan.md) · [Uncertain predictor](uncertainty-plan.md) ·
[Proof and construction](proof.md) · [First rates](rate.txt) ·
[Follow-up](scope.md) · [Checks](verify.txt)

**Three observations on one deployment jointly break the proposed
rule. Any two of them fit.** Allowing delay to vary by up to
10 ms per 100 ms of starting lag still leaves a contradiction.
This meets the forecast. At a stamp allowance of 2 ms even a
constant delay per deployment fits. Reassigning the second clicks
in any one of the three observations also removes the conflict at
the planned rate. Nothing here verifies their assignments.

## What was measured

B is marked as the wearer and begins after another role A but
before A's second click. When A's first interval becomes available,
allow time t for a possible update. If B still has its second click
pending, including equality, and planned a shorter interval, the
rule requires closing at least half the discrepancy toward A.
Longer schedules can stay unchanged. Allow arbitrary initial plans
and common causes. Only the specified update is allowed after that.
A prearranged tempo with no intervention can produce apparent
matching. This check can reject a compulsory update even without
estimating the baseline schedule.

The [shared rhythm guide](../../theories/current/shared-rhythm.md)
and [#3770](https://github.com/DenisSergeevitch/whales2human/pull/3770)
by @crimeacs discuss earlier timing and agreement. Our
[#4246](https://github.com/DenisSergeevitch/whales2human/pull/4246)
already showed the difference between 30% and 50% adjustment
with a constant latency. [@abarsegov's audit](https://github.com/DenisSergeevitch/whales2human/pull/4246#issuecomment-8133131517)
and [our follow-up](https://github.com/DenisSergeevitch/whales2human/pull/4246#issuecomment-8133406464)
found one pivotal assignment among the stereo-tested subset.
That result held all **other** assignments as listed. The present
comparison varies latency over the start lag and checks every
formal single exchange on the restricted panel.

Take any function t of B's first-click lag, with values in
[0,50] ms. Bound its change between any two observations by L
times the absolute lag difference. The primary predictor is the
recorded first lag. This is a fixed proxy, even if a particular
timing correction would change it. For the uncertain version,
evaluate the function at the very same corrected lag used for
the adjustment rule. All four timestamps can move independently
by ±e. No lag function uses either second click as an input.
The whole function may be fitted retrospectively to these outcomes.

## Exact results

All 97 restricted pairs on 12 dates pass clearance at 0, 1 and
2 ms. At 1 ms only seven forbid any latency in [0,50]. The
remaining 90 can accept the function at their input whatever its
value there. A graph of forced decisions identifies a chain that
a series of pairwise comparisons misses. See the [proof](proof.md)
for why this also yields a sharp rate and why longer chains can
occur.

| Panel and grouping | e (ms) | Recorded lag | Uncertain true lag |
| --- | ---: | ---: | ---: |
| 97, separate functions per deployment | 1 | >1579/8300 ≈ 0.19024 | >4737/28900 ≈ 0.16391 |
| 97, separate functions per date | 1 | >1579/8300 | >4737/28900 |
| 97, one function for all dates | 1 | >73109/243500 ≈ 0.30024 | >73109/243500 |
| 97, per deployment | 0 | >104341/87750 ≈ 1.18907 | >104341/87750 |
| 97, per deployment | 2 | 0 works | 0 works |
| 136 before restriction, per deployment | 1 | >29381/8600 ≈ 3.41640 | >3709/1400 ≈ 2.64929 |

L is in milliseconds per millisecond. **Each positive boundary
is strict**, including in the uncertain model. A rate just above
the threshold permits a construction. For instance, L = 0.18
fits the uncertain-lag model and fails the recorded-lag model.
At L = 0.10 one of 15 deployments fails either test. Dropping
one date retains that failure for 11 of the 12 omissions. Dropping
the remaining date allows L = 0. Pooling deployments can impose
a stronger requirement even on a pair of rows. These are grouped
sensitivity checks, with no independent encounters held out.

The [first pass](rate.txt) left the wider true-lag rate between
3709/1400 and 29381/8600. The leftmost allowed position of each
low-latency row is sufficient for rates through 1. Beyond that,
choosing it can lose solutions. The [follow-up](scope.txt) moved
one low position and closed this gap. This panel allows linked
or suspect rows excluded in the primary screen. Its larger rate
could reflect contamination.

## How little would change the verdict?

These threshold and subset counts were requested in a
[follow-up plan](scope.md) after seeing the first rates. For a
constant per deployment **one pair of observations** conflicts.
At L = 0.10 **one triple of observations** conflicts minimally.
This holds under both predictors. Dropping any one member of its
triple, or switching the second clicks in that member alone,
permits the entire 97-pair test at L = 0.10. Three of 97 single
exchanges change this verdict and two change the constant verdict.
An exchange keeps the first marks fixed, swaps the two seconds
and preserves clearance. It need not survive the original screen
or be physically credible.

| Per-deployment rule | Required independent allowance e per stamp |
| --- | ---: |
| Constant, either predictor | >12737/8000 = 1.592125 ms |
| L = 0.10, recorded lag | >10247/8000 = 1.280875 ms |
| L = 0.10, uncertain lag | >10247/8400 ≈ 1.219881 ms |

The constant result was known before this study. Each threshold
is computed on the same panel for e in [0,2] and **fails at
equality**. These numbers measure sensitivity to error, without
establishing the magnitude of the real errors. Unknown propagation,
identity, a missed or additional pulse, the outcome-dependent
screen or a later tempo edit can each undermine the premise.
The next useful observation would be an independent registration
of the three openings, with matched emissions and a bounded
difference between time at the sensor and at the listener. There
is no evidence here of hearing, intent or a communication code.

## Replay

Python 3.12.14, standard library. Use S19A from Dominica Sperm
Whale Project observations via Assayag, Gero, Paradise and Diamant
([2026 paper](https://doi.org/10.1080/09524622.2026.2684665),
[CSV revision](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)).
Use only local copies. No separate dataset licence identified.
Set `table` to that CSV, `timing` to the directory containing
[this pinned pending.py](https://github.com/weals-theater/whales2human/blob/becc6494f8da663c361373fee51e6730f5f7fca1/experiments/pending-copy/pending.py)
and `root` to a checkout containing
[deployment limits](../behaviour-labels/deployments.csv) and
[@lemonleks's pair register](../../tools/coda-pairs.csv). The
pinned reader checks all three input hashes. Input code revision
is checked before import. From this checkout run

```sh
python -I -B experiments/variable-latency/rate.py "$table" "$timing" --root "$root"
python -I -B experiments/variable-latency/scope.py "$table" "$timing" --root "$root"
python -I -B experiments/variable-latency/verify.py "$table" "$timing" --root "$root"
```

[rate.py](rate.py) constructs functions and checks their values.
[scope.py](scope.py) checks the three follow-up questions.
[verify.py](verify.py) independently propagates sets of allowed
times and enumerates allocations on the primary panel, sharing
only the nominations and comparing with the main solver. It also
checks minimal chains of lengths 2–9, equal inputs and exact
endpoints, 2,448 artificial comparisons, the stamp thresholds and
388 single omissions. This is a separate calculation on reused
material. No acoustic input or new source assignment is used.
