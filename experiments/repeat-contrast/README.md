# T-3411 · A selection check for timing within 1+1+3 repeats

[Question and limits](../../theories/current/repeat-contrast.md) · [Retrospective plan](plan.md)
· Owner @o-kvasnikov with OpenAI Codex

The tag wearer produced A and then B according to the annotations. For each
five-click coda, R = (gap 1 + gap 2) / (gap 3 + gap 4). The outcome is
log R(B) − log R(A). A positive estimate means a greater increase in R for
pairs **without** an annotated non-wearer start. This is a relative difference
in the change factor, conditional on the repeat and its timing.

| Comparison | No start | Start | Sessions with both / all | Dates with both in a session / all | Adjusted difference | Approx. 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Between starts, 0.15 s margins | 276 | 371 | 44 / 55 | 9 / 12 | −1.02% | −2.76 to +0.74% |
| Same, neither A nor B overlaps a non-wearer coda | 133 | 37 | 15 / 39 | 6 / 9 | +2.13% | −2.55 to +7.04% |
| Fixed three seconds after A, recent activity and clean A | 61 | 39 | 15 / 37 | 6 / 10 | −2.24% | −10.14 to +6.36% |

These are overlapping selections from the same recordings. The third row
also changes the window and adjustment. It does not isolate a window effect.

## Reproduce from two pinned files

From the repository root with Python 3.12 and NumPy 2.3.5, choose a fresh
working directory outside the checkout. The command below uses the network
only for missing inputs. For offline use put the two files named below in
`../repeat-work/input/` and omit `--fetch`. Preserve the original bytes.

```sh
python -IB experiments/repeat-contrast/replay.py ../repeat-work --fetch
```

```text
Pairs 647, eligible starts 119, repeats 100
-2.24% [-10.14%, +6.36%], inconclusive
113 numeric checks passed, max deviation 3.89e-16
```

The last number can vary with linear algebra libraries. The tolerance is
1e−8. [replay.py](replay.py) checks for fixed counts and verdict. It writes
`result.json`, `verification.json` and audit tables to the working directory.
Keep those files local. [verify.py](verify.py) reconstructs the cohorts from
source using decimal timestamps and checks the fits using within-session
pairwise differences. It verifies pair IDs, flags, exclusions, date and
whale omissions, decomposition and resampling counts. Codex wrote both
implementations. This checks arithmetic on the same data.

### Input provenance

- `S19A.csv` comes from the [pinned retagging](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  of Dominica Sperm Whale Project recordings by [Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant](https://doi.org/10.1080/09524622.2026.2684665).
  See [S19A](../../SOURCES.md#s19a-retagged-deployment). A separate license
  for redistributing the data was unclear. Use the annotations directly,
  ignoring precomputed pairs and histories.
- [deployments.csv](https://github.com/DenisSergeevitch/whales2human/blob/39b4fad55856672b039b23bdcdc8064568d7368f/experiments/behaviour-labels/deployments.csv)
  supplies only attachment bounds, some estimated visually, from
  [T-1632](../behaviour-labels/README.md) using [S06](../../SOURCES.md#s06-depth-and-posture)
  by Ellen Jacobs and colleagues ([v2, CC BY 4.0](https://doi.org/10.17632/msvscjgtfp.2)).
  Both files are checked against SHA-256 digests in [fetch.py](fetch.py).

All dates are exploratory. In 2014 they are April 16, 24 and 29. In 2015
they are March 2, 19, 26 and 31 and April 1, 7 and 10. In 2016 they are
April 12 and 24 and May 12 and 13. The local inventory lists tag coverage
and contributions by date. Thirteen dates overlap S01. Other annotations
and simultaneous tags provide no independent replication.

## Rebuild the pairs

[cohort.py](cohort.py) reads 3,933 rows from 23 tags. One tag with 157
rows lacks focal labels. Of 1,423 wearer marks, exclude 109 as possible
cross-tag conflicts at A or B. These share a date, click count and all
40 padded intervals within 2 ms with a wearer mark on another tag. Timing
agreement alone does not establish a duplicate.

Order each tag by onset then source row. End a coda at onset plus the larger
of Duration and the sum of its intervals. Split when the next mark is over
60 s past the running latest end across both roles. Take consecutive wearer
marks in one session, both fully on tag, both labeled 1+1+3 with five clicks,
four positive gaps and zero padding. Allow 0 < g ≤ 30 s from A's end to B's
start. Non-wearer means Focal = 0. Count touching endpoints as overlap.
Gaps in the annotations can reflect [near-surface omissions](../../theories/current/deaf-surface.md).
[Shared clicks and echoes](../../theories/current/second-voice.md) can create
spurious marks.

### Why the sign changed in the first comparison

Use the open interval (start A + 0.15 s, start B − 0.15 s). Fit one
intercept per session with equal weight per pair. Adjust for log R(A) and
its square, log(1 + g) and its square, log of A's four-gap duration and
log(1 + seconds since session start). For fixed slopes each session's
adjusted group difference gets weight n₀n₁/(n₀ + n₁).

[composition.py](composition.py) gives this order-dependent breakdown in
`decomposition.csv`. Start at −1.02%. Restrict to sessions retaining both
groups (−0.03%), update their weights (−0.37%), replace the pairs using
the original adjustment slopes (+1.34%), then refit (+2.13%). The sign
changes when the membership within those sessions changes.

Draw without replacement within session × original mark × pause band
(upper cutoffs 1, 2, 4 and 8 s, then longer), matching the counts after
the overlap filter. Refit 4,999 times with NumPy seed 1132027. Of the 170
slots, 57 are fixed. The median is +1.32% and 1,401 draws (28.0%) reach
the filtered estimate. This is a selection diagnostic, with no assumption
that actual overlaps arose randomly.

### Fixed window and selection into a repeat

Of 764 eligible A calls, remove 159 lacking a non-wearer onset in the
prior 10 s on tag, 404 with non-wearer overlap at A, 72 with wearer
return through 3.15 s after A, then 10 lacking attachment or a later
annotated start in the session beyond 3.15 s while on tag. That last
check uses future coverage. It cannot establish continuous recording.

| Non-wearer start in (end A, end A + 3 s] | Eligible | No return by 30 s | Uncertain B | Other type or count | Repeated 1+1+3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Absent | 69 | 6 | 0 | 2 | 61 |
| Present | 50 | 5 | 0 | 6 | 39 |

The 100 repeats use 178 distinct codas on 13 tags. Only 66 pairs occur
in sessions with both conditions. Of 61 unmarked windows, 19 have a later
non-wearer start before the final 0.15 s margin and 30 have overlap at B.
The unadjusted geometric changes are +1.27% and +3.73%, respectively for
absent and present. No outcome is imputed for missing returns.

[model.py](model.py) uses the [follow-up adjustment](plan.md#decision-rule-for-the-follow-up).
For all three rows compute the jackknife SE from D leave-one-date estimates
as the square root of (D−1)/D times their summed squared deviations from
their mean. Transform the coefficient and its t interval with D−1 degrees
of freedom by 100 × (exp(b) − 1). Dates can share whales and encounters.
Rerunning without March 31, 2015 gives +1.26%. Omitting PINCHY gives +1.17%.
Greedily retaining disjoint pairs gives −3.50% (81 pairs). Excluding overlaps
at B gives −1.87% (46). See `estimates.csv`, `by_date.csv` and `by_name.csv`.

Rotate the no-start labels within each session, holding outcomes and
covariates fixed (seed 1132026). Of 9,999 rotations, 8,661 meet or exceed
the observed estimate, giving a one-sided tail of 0.8662 with the plus-one
correction. Neither decision threshold was met. The interval still includes
the original +5% reference difference. No inference about the absence of
a listener response follows.
