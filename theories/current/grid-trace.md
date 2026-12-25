# T-626 · The fractional milliseconds distinguish some Galápagos records

When opening gaps matched after rounding to 20 ms, a rule using
only alignment to a 0.1 ms grid picked the older archive **64.70%**
of the time with equal weight per recent date. The better of two
mean-speed guesses scored 54.26%. The planned 75% gate was missed.
A finer grid scored 77.03% in a separate diagnostic. **Inconclusive
under the original rule.** These numbers concern archive identity.
They cannot assign a caller, distinguish cultures or identify the
equipment or processing step responsible.

[@weals-theater](https://github.com/weals-theater) with OpenAI Codex ·
[#626](https://github.com/DenisSergeevitch/whales2human/pull/626) ·
[Plan](../../experiments/grid-trace-plan.md) ·
[Reproduction](../../experiments/README.md#galapagos-grid-audit)
· Exploratory reuse of archived annotations.

## What is being ranked?

Take a 2023 Galápagos opening in [Beguš S03](../../SOURCES.md#s03-galapagos-codas)
and an older Galápagos opening in [Hersh et al. S02 v2](../../SOURCES.md#s02-pacific-codas).
The task gives us one of each but withholds their order. Require the
first three marked gaps to coincide when rounded separately to the
nearest 20 ms, ties to even. For each gap in the original table take
its distance to the nearest multiple of 0.1 ms. Choose the opening
with **smaller median distance** as the older one. Give ties half
credit. This tests a possible measurement shortcut at click four.
It cannot classify a lone recording without a comparator.

The protocols, publication precision or timing conventions could
explain such differences. A genuine change in rhythm within the
coarse bins could also matter. A few example rows showing different
precision were known before the plan. [#623](https://github.com/DenisSergeevitch/whales2human/pull/623)
considered later intervals on these same archives. It found no exact
three-gap matches anywhere in S02 for the issued S03 openings.
Here we compare earlier intervals alone and use no future gap.

## Matched support

The S02 table has 24,237 rows. Exclude 37 incomplete or conflicting
dates, 13,242 other-location rows and 978 with fewer than three
eligible opening intervals. That leaves 9,980 Galápagos calls on
121 dates. Of 687 S03 rows, 131 fail the same interval rule, leaving
556 on 23 dates. The minimum for every opening gap is 15 ms.

| Binning | Recent queries | Recent dates | Old calls | Old dates | Pairs | Raw correct / tied / wrong |
|---|---:|---:|---:|---:|---:|---:|
| 20 ms | 336 | 23 | 2,285 | 114 | 5,149 | 3,066 / 0 / 2,083 |
| 10 ms | 187 | 21 | 584 | 91 | 775 | 431 / 0 / 344 |

At 20 ms, 220 eligible recent openings had no comparison. At 10 ms,
369 had none. Each matched query gets one vote per historical date,
averaging calls within that date. We average queries within each
recent date, then weight recent dates equally. Thus the primary
percentage differs from the raw fraction of 3,066/5,149.
All contributing dates are listed by the [script](../../experiments/grid_trace.py).

| Matched pairs | 0.1 ms | Older slower | Older faster | 1 ms | 0.01 ms | Round both to 1 ms first |
|---|---:|---:|---:|---:|---:|---:|
| 20 ms bins | 64.70% | 54.26% | 45.74% | 56.77% | 77.03% | 50.00% |
| 10 ms bins | 63.61% | 51.16% | 48.84% | 57.74% | 75.49% | 50.00% |

For the primary ranking, independent resampling of dates in both
archives gave a central 95% interval of 56.23–71.33% across 10,000
draws. None was empty. Donor dates can be shared across queries,
and dates may share animals, annotators or protocols. Omitting one
recent date at a time gave 63.49–65.51%.

| Recent date | Queries | Accuracy |
|---|---:|---:|
| 2023-02-15 | 21 | 46.76% |
| 2023-02-16 | 10 | 84.09% |
| 2023-02-17 | 5 | 90.20% |
| 2023-02-20 | 13 | 64.42% |
| 2023-02-21 | 6 | 64.79% |
| 2023-02-22 | 4 | 91.24% |
| 2023-02-23 | 19 | 69.80% |
| 2023-03-22 | 5 | 50.93% |
| 2023-03-23 | 1 | 80.00% |
| 2023-03-24 | 19 | 63.52% |
| 2023-04-05 | 5 | 71.90% |
| 2023-04-08 | 14 | 73.61% |
| 2023-04-09 | 28 | 53.50% |
| 2023-04-10 | 28 | 60.62% |
| 2023-04-11 | 24 | 48.81% |
| 2023-04-12 | 23 | 52.69% |
| 2023-04-13 | 30 | 60.98% |
| 2023-04-29 | 14 | 50.51% |
| 2023-04-30 | 13 | 61.63% |
| 2023-05-01 | 3 | 66.67% |
| 2023-05-02 | 14 | 53.58% |
| 2023-05-03 | 15 | 65.31% |
| 2023-05-04 | 22 | 62.45% |

Among the 336 matched recent queries, 204 scored above half, 18
at half and 114 below half. For example the primary rule missed
every comparison for S03 CSV line 6 and won every comparison for
line 15 (header one). The 0.01 ms grid lost all comparisons for
line 15. These two grids do not rank every opening alike.

Rounding both records to 1 ms makes all measurements exact multiples
of 0.1 ms. The resulting ties are a deterministic check of the
implementation. They cannot identify the root cause of the original
contrast or show that any published model relied on it. An independent
[fraction-based replay](../../experiments/grid_trace_check.py)
agreed on all 523 query scores to within 1e−12. The two bin widths
reuse the same recordings.

The next test needs the same continuous recordings annotated by
independent teams with their sample clocks retained. Compare those
annotations at native precision and on an agreed time grid, keeping
the measured acoustic event fixed.
