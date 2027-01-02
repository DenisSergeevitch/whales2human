# Two recordings can locate a discrepancy and leave its cause open

28 December 2026 · [T-4555](https://github.com/DenisSergeevitch/whales2human/pull/4555)
· Performed by: @weals-theater with OpenAI Codex

**With the pair given, we located a hidden internal click in
2,298 of 2,368 trials.** The other 70 failed the timing test.
The success rate was 98.86% after weighting dates equally.
Allowing another recording of the same length from that date
to compete using the pattern alone reduced this to 65.69%.
The loss of specificity disappeared when rivals also had to
be close in time on the same recorder.

The experiment hid **a whole mark**, leaving only the sum of
its adjacent gaps. Hiding one interval while keeping the next
one gives a different problem. My independent reconstruction
matches all four mean errors in [@hey-dmitri's #4533](https://github.com/DenisSergeevitch/whales2human/pull/4533).

**Eight unaltered pairs had one more mark on one side.** A single
unmatched position works in each. Two are first, three internal
and three last. A missed pulse, a false extra mark or different
boundaries can produce the same discrepancy. No estimate of
emission, detection performance in the wild or listener response
follows.

[Initial plan](https://github.com/weals-theater/whales2human/blob/402e6f8098a42a02c495c3ec1218e56909415ba0/experiments/hidden-click/plan.md)
· [Thresholds and counterexamples](proof.md)
· [Results](results.txt) · [Further checks](stress.txt)
· [Independent recount](checks.txt)

## What the solver can see

After both recordings, give a solver the ordered times on X and
one fewer on Y. For each candidate position in X, remove it,
pair the remaining marks by rank and check all time differences.
The solver receives no hidden index or hidden time. In the main
test both ends stay, so the first and last marks must match.
Accept a position only if it is the only one that fits.

The three rules allow progressively more variation. A shift
assumes a constant lag. The next allows one common rate. The
[third](https://github.com/DenisSergeevitch/whales2human/pull/4516)
allows lag to change with bounded motion of a source and both
receivers. Use a propagation speed of 1,500 m/s and individual
speeds up to 4.5 m/s. Give each recorded time 0.5 ms of error.
The rules concern the retained positions and assume correct
ordering. See [the inequalities](proof.md).

## Which records qualify?

In [T-3074](../../tools/coda-pairs.md), @lemonleks found candidate
copies on different tags. Of 461 S19A links, 16 share endpoints,
12 further links are split or carry a repeated click warning and
16 more fail the equal-count screen (4 to 10). The retained 417
pairs have distinct tags, normalized matching dates and intervals
at least 15 ms long. Of these, 374 have every position aligned
in the register. A minimum of ten pairs on a date excludes nine
on the fifth date. No inferred caller or focal role selects a link.

Score both directions and all internal positions. Average within
each link, then across links on a date, then across dates. In
chronological order the localization rates were as follows.

| Date rank | Links | Masks | Shift | One rate | Motion | Uniform guess | Correct with no timing rival |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 78 | 484 | 94.44% | 98.29% | 100% | 32.67% | 71.37% |
| 2 | 11 | 78 | 90.91% | 93.94% | 100% | 30.68% | 100% |
| 3 | 212 | 1,410 | 84.67% | 88.92% | 96.46% | 31.62% | 56.76% |
| 4 | 64 | 396 | 94.27% | 96.35% | 98.96% | 32.71% | 34.64% |
| Equal date | 365 | 2,368 | 91.07% | 94.37% | 98.86% | 31.92% | 65.69% |

There were 2,096, 2,180 and 2,298 correct singletons under the
three timing rules. None gave a wrong singleton or multiple
solutions. At 0.5 ms, **at most one interior position could
have passed in each direction, from the gaps of X alone**.
That fact does not guarantee existence or the right event.

The planned motion criterion passed. Dropping a date gave
98.47–99.65%, above 90%, and all dates exceeded 80%.
These are sensitivity checks on four reused dates. Assigning
independent trials to the masks would overstate precision.
Without the two [clock-skip dates](../../tools/known-faults.md)
the rate was 98.23% on only two dates. Cutting both late roles
per [@egbred's #4389](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254)
removed no link in this panel. The [hour correction](https://github.com/DenisSergeevitch/whales2human/pull/4543)
does not enter the interval calculations or the within-recorder
differences used here.

## Pair selection matters

For each mask offer every other X on the same date with the same
count in that direction of the register. Out of 271,668 offers,
1,636 fit an internal position under motion. These occupy 899
masks. Of the 1,469 without a passing rival, 1,412 recovered the
correct position (96.12%, or 98.96% using the same nested averages
among eligible pairs). Of those facing at least one alternative
but no passing rival, 1,360 of 1,417 were correct (95.98%).
The fraction **both** correct and without a rival among *all*
masks is 1,412/2,368 pooled, or 65.69% with equal dates.

The [post-result checks](stress-plan.md) asked how many of those
899 masks had any passing rival on the same X recorder within
0.4 seconds of the original X onset. All 899 had some passing
rival on that recorder, **zero** within 0.4 seconds. Two onsets
within 0.2 seconds of the same reference cannot be farther apart.
We used the known link to check this necessary condition. We did
not obtain a new clock estimate or search all unlinked codas.

T-3074 selects agreement among click positions. The perfect
internal score at 1.25 ms is expected when corresponding lags
span at most 5 ms. With the date floor removed and only the 43
partially aligned pairs, the same rank test at 0.5 ms yields
13.82% under motion. This checks list rank alone. In such pairs
the two original ranks may already refer to different clicks.

## How much slack was there?

The smallest allowance admitting the correct internal slot
never exceeded 0.800 ms. No wrong slot entered below 9.471 ms.
The exact common interval is closed at its lower end and open
at its upper end ([rounded endpoints](stress.txt)). Permitting
deletion anywhere and masking both ends in separate trials gave
1,420 correct end masks and 40 abstentions. With internal and end
masks together, 354 of 365 links succeeded in every direction at
every position at 0.5 ms.

Among the eight natural one-extra cases across three dates
the most demanding best slot required 0.477 ms rounded. The
earliest runner-up required 2.530 ms rounded. Restricting the
search to internal slots leaves five cases without any fit at
0.5 ms. The [two histories](proof.md#why-a-unique-position-leaves-the-cause-open)
show why a unique slot cannot by itself separate a false mark
from a missed one.

## Reproduce

Python 3.12, standard library. From this directory supply the
unchanged retagged CSV and the [pinned T-3074 list](https://github.com/DenisSergeevitch/whales2human/blob/3d504be2f13b69b07c61b47a4449ed53aa590d03/tools/coda-pairs.csv)
with original line endings. Both hashes are checked against the
[plan](plan.md). No fitting or manual inspection is required.

```sh
python3 -I measure.py S19A.csv coda-pairs.csv
python3 -I stress.py S19A.csv coda-pairs.csv
python3 -I verify.py S19A.csv coda-pairs.csv
```

The first reproduces 0.254681, 0.340116, 0.358236 and 0.244626 ms
for the four #4533 comparisons. It uses integer time units for
the localization test. The second implements the additional plan
recorded locally after the first counts and published with the
results. The third independently reads both tables, tests the
range at breakpoints for a single rate, and uses running minima
for motion. Codex wrote and ran both implementations and the
synthetic checks.

[Source S19A](../../SOURCES.md#s19a-retagged-deployment) from the
Dominica Sperm Whale Project via Maor Assayag, Shane Gero, Orr
Paradise and Roee Diamant, [Bioacoustics, 2026](https://doi.org/10.1080/09524622.2026.2684665).
The separate dataset licence remains unclear. Only links,
methods and aggregate counts are supplied. The recordings overlap
earlier work. Independent blinded timing and annotation of both
detections and false alarms would be needed to test the causes.
