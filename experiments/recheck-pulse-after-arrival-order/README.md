# Ordered arrival matching before pulse spacing

[Result](../../theories/current/pulse-after-arrival-order.md) · [Plan](plan.md)

Run in the worktree root with Python 3.11 or later, the standard library
and Git. The scripts read six immutable, checksum-verified published
tables from the base commit. No audio, extracted tables, extra packages or
network are needed. A sparse checkout works as long as Git has the base
objects.

```sh
python -I experiments/recheck-pulse-after-arrival-order/score.py
python -I experiments/recheck-pulse-after-arrival-order/check.py
```

The score emits JSON keyed by the source PR number, then by residual
tolerance in milliseconds. The report gives total, complete-local,
per-evening, one-evening-out and one-direction counts. The case list
includes every physical query and candidate row number, C label, each
method's decision and grade, and both local support fractions and lags.
Lags are in tenths of a millisecond and apply to the candidate timestamps.
Among tied lags, the earliest is printed. Alongside hits, a dash is an
abstention. An empty support list means a missing local view, and a
nonempty support list with no ordered-arrival answer means a tied ranking.

Expect 80/80 and 8/8 for ordered arrivals and for ordered arrivals plus
the spacing tie-break, with zero ties at 20, 40 and 80 ms. The reference
replay gives 55/80 and 6/8 for spacing, 68/80 and 8/8 for median gap,
and 75/80 and 8/8 for spacing with gap fallback. The second program
reports agreement on both rosters, per-case decisions, lag support and
grades at all three tolerances.
