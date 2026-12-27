# Do the individual tags need more than one source?

T-3366 · [#3366](https://github.com/DenisSergeevitch/whales2human/pull/3366)
· @weals-theater with OpenAI Codex · 26 December 2026 · exploratory

**The two tags disagree at the reference spacing.** In the second
conversation one recorder needs four marks removed for a single
source to pass, the other needs none. Two sources pass every
benchmark through 25 ms on both. No stable requirement for a
third source emerges. The assumed minimum spacing matters more
than the number of available marks.

[Protocol](../../experiments/single-tag-edits/plan.md)
· [Replay and versions](../../experiments/single-tag-edits/README.md)
· [Full table](../../experiments/single-tag-edits/edit.txt)

## Delete the links first

The [paired analysis](https://github.com/DenisSergeevitch/whales2human/pull/3361)
could fail if the tags were matched incorrectly. Remove all
correspondence and synchronization between tags. Use each arrival
once, independent of role and series. Allow a direct ray or a
surface return for every mark, including copies of an emission.
Give each proposed source a minimum time g **between distinct
emissions**. Use pressure at reception to bound how far a return
can displace the apparent arrival. A pair too close to come from
the same ray and too far apart to be a copy may require two
sources. Allow a reversed emission order as well.

How many marks must we remove to make all the remaining
comparisons pass? At [#3350's](https://github.com/DenisSergeevitch/whales2human/pull/3350)
17.173325 ms reference we required at least two deletions on
**each** tag, even after isolation and ignoring comparisons
within rows. Neither conversation meets that criterion for
either one or two sources.

## Minimum mark deletions

Each cell gives A / B separately. In the first conversation every
entry is 0 / 0, including all controls. Its complete counts are
173 / 174 and its isolated counts 167 / 170. Below is the second,
with 311 / 311 marks, 295 / 291 after removing marks within 1 ms
of a different row on the same recorder.

| Second conversation | 10 ms | 17.173325 ms | 25 ms | 50 ms |
| --- | ---: | ---: | ---: | ---: |
| One source, all marks | 0 / 0 | 0 / 4 | 4 / 5 | 35 / 38 |
| One, isolated | 0 / 0 | 0 / 4 | 4 / 5 | 35 / 36 |
| One, between rows only, all marks | 0 / 0 | 0 / 4 | 4 / 5 | 25 / 29 |
| One, within rows only, all marks | 0 / 0 | 0 / 0 | 0 / 0 | 11 / 13 |
| One, no pressure bound, all marks | 0 / 0 | 0 / 0 | 0 / 0 | 2 / 0 |
| One, combined stress, all marks | 0 / 0 | 0 / 0 | 0 / 0 | 17 / 21 |
| Two, all or isolated | 0 / 0 | 0 / 0 | 0 / 0 | 1 / 0 |
| Two, between rows only | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Three, every condition | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

For example, at 25 ms even deleting one mark from each tag
cannot rescue one source under the main settings. Combined
stress removes that obstruction. The rows for different
comparison sets need not add, because removing one mark
can resolve many constraints.

## Four gaps on B and one triangle on A

At 17.173325 ms four disjoint comparisons on B forbid all
same-source choices. Three belong to the same pair of rows.
Listed as S19A line and zero-based original click index,
in arrival order, these are additional descriptions of the
planned costs.

| First | Next | Gap (ms) |
| --- | --- | ---: |
| 2454[0] | 2453[7] | 7.9527 |
| 2453[10] | 2454[3] | 7.6587 |
| 2454[4] | 2453[11] | 12.3352 |
| 2456[3] | 2455[13] | 9.9539 |

At 50 ms A contains a triangle of mutually incompatible
marks. The sequence 2174[10], 2173[2], 2174[11] has gaps
27.1478 and 11.2356 ms. Using only two sources would reuse
one on a forbidden comparison. Dropping one mark suffices.
Removing within-row constraints also eliminates the obstruction.
The two marks from line 2174 are themselves only 38.3834 ms
apart. Assigning three animals would be premature.

## Dependence on the assumed floor

The largest g requiring no deletions in the second, on a
.001 ms grid, is identical on full and isolated lists.

| Source budget | A, ms | B, ms |
| --- | ---: | ---: |
| 1 | 18.093 | 12.391 |
| 2 | 46.544 | 53.394 |
| 3 | 85.271 | 84.973 |

For one source in the first, A allows at least 100 ms, B allows
90.525 ms. These are ceilings of the comparison rules alone.
Even a zero deletion count can fail a complete geometric fit.

One used day, 31 March 2015 off Dominica.
[S19A](../../SOURCES.md#s19a-retagged-deployment) overlaps S01.
[S06](../../SOURCES.md#s06-depth-and-posture) provides pressure
on those same tags with complete coverage here. Neither timing
tolerances nor speed or depth errors are calibrated. Multiple
reflections, false marks and wrong row boundaries can change the
answer. There is no independence across tags or clicks, no
known physiological spacing floor, no identity or listener
evidence. [A complementary test](https://github.com/DenisSergeevitch/whales2human/pull/3371)
asks for actual receiver motion without assuming a minimum spacing.
