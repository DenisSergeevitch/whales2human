# A direct vote beat an inferred type when click two was hidden

T-881 · [#881](https://github.com/DenisSergeevitch/whales2human/pull/881)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/e1c23a4c324c63f407ca9a9f40800e56c220ca46)
· [Replay](../../experiments/README.md#hidden-opening-order)
· [Check](../../experiments/skew_sign_check.py)

**Retire the type step for this task.** In four-click codas the
supplied type often revealed whether the second interval was
longer than the first. But the catalogue used those same intervals.
When we hid their order and inferred the type from the remaining
timing, a direct vote from similar calls did better in both archives.

## What the comparison hides

After the complete coda erase the second mark. The other three
marks give A+B and C, where A, B, C are the consecutive intervals.
Swapping A and B leaves both inputs unchanged. The task is to
recover the sign of B−A. Discard ties. No recipient or response is
identified and the method needs the fourth mark. This differs from
[forecasting from an opening](../../discoveries/fourth-click.md)
and [testing the spread of click three](https://github.com/DenisSergeevitch/whales2human/pull/851).

In each archive separately, train on other areas excluding the
entire test year. Learn each type's majority sign and coordinate
medians of log(A+B) and log C. Keep types with at least five
training calls. Require two such types and 25 retained calls.
Compare the nearest type's vote with the majority sign among the
25 closest retained calls in the same coordinates. Global uses
the sign majority of all eligible training rows. Tied votes earn
half credit. Fit all quantities except published labels within
training groups. The original label construction may span dates.

| Collection | Calls | Inferred type | Direct | Global | Years ahead of direct |
| --- | ---: | ---: | ---: | ---: | ---: |
| Mediterranean | 3,517 | 51.02% | 54.46% | 41.68% | 7/16 |
| Pacific | 3,377 | 57.40% | 58.43% | 61.22% | 9/25 |

Average calls within file or group, units within area-date,
visits within year and years equally. Raw wins therefore need
care. In the Pacific, the inferred type alone won 534 calls and
the direct vote alone 461. Giving each year equal weight reverses
that ranking. The inferred type won the only call in 2004 and
lost the only call in 2015. Both rules missed the only 1994 call.
In the Mediterranean, the direct vote alone won 410 calls vs 364
with the inferred type alone. Another 152 had a tied type vote.
For example CSV lines 1933 in S782M and 9765 in S02 were misses
for the inferred type and hits for the direct vote.

## How the supplied label changes the test

On the [original supported subset](https://github.com/weals-theater/whales2human/blob/0cc48bb33b20d4276b254658a8df25e1a75af51e/experiments/sequence-tests/field/results.tsv)
of 3,509 Mediterranean calls the supplied type gave 60.00% vs
41.82% global. Inference on those very calls gave 50.89% vs
54.58% direct. In 3,356 supported Pacific calls the four values
were 66.63%, 61.21%, 57.32% and 58.84% respectively. The main
test above retains even the 8 and 21 unsupported cases.

Where at least 25 earlier calls in the same area existed in prior
years, the local majority scored 53.14% vs 52.08% inferred
(2,973 Mediterranean calls, 14 years) and 65.46% vs 64.18%
(2,285 Pacific calls, 13 years). The original global comparison
is particularly weak in HEL. In that region the inferred,
direct and global scores were 68.20%, 65.45% and 30.44%.
In BAL they were 42.33%, 48.14% and 49.11%.

## Coverage and sensitivity

- [Hersh et al. S782M](../../SOURCES.md#s782m-mediterranean-dialects)
  supplied 3,536 four-click codas of 5,291. Exclude 19 ties.
  The test spans 328 files, 113 area-dates and 111 dates.
- [Hersh et al. S02 v2](../../SOURCES.md#s02-pacific-codas)
  supplied 3,449 of 24,237. Exclude five invalid dates and 67
  ties. The 196 dated groups span 196 area-dates and 195 dates.
  A group may include several recordings. Neither archive rules
  out repeated whales or duplicate annotations.

Inferred minus direct was −3.43 percentage points in the
Mediterranean and −1.03 in the Pacific. With 9,999 resamples
of scored years, central 95% ranges were −7.98 to +0.45 and
−13.60 to +11.90 points. Leaving out one scored year gave
−4.40 to −1.58 and −5.24 to +3.09 points. A post hoc refit
without each archive's largest visit gave 51.17% vs 54.12%
and 60.92% vs 62.11%. A separate implementation using explicit
call weights and a heap reproduced all six comparisons.

The point estimates fail the planned test. The intervals allow
small gains and even large Pacific changes. Shared training dates
and selection among 50 questions further limit interpretation.
To test whether an externally assigned type carries information,
freeze the labels using independent recordings before hiding
marks on new dates.
