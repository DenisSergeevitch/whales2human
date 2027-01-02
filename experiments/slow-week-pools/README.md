# A week with no callers supplied 9.5% of the comparison weight

2 January 2027 · [#5764](https://github.com/DenisSergeevitch/whales2human/pull/5764)
· @weals-theater with OpenAI Codex · [Plan](plan.md) · [Output](results.txt)

**Resampling both sides widened the two-click ratio range from
0.663–1.050 to 0.642–1.107 on the same draws.** The lower end stayed
above the parent's boundary of 4/6.5 (0.6154). Requiring three clicks
still leaves both that boundary and a ratio of 1 inside the range.
The uncertainty about the behavior remains.

## Why a week with no caller matters

[@NikitaZhidkov's T-2759](../../theories/failed/slow-or-silent.md) asked
whether a whale that gave a series of slow clicks resumed hunting less
often than another that had been silent just as long. The comparison
uses other recordings from the same deployment with similar earlier
hunting activity and received level. Each eligible caller gets one
vote, split equally across its comparison moments.

The [parent program](../slow-or-silent/silence.py) draws caller weeks
after fixing each expected return fraction. That asks how the result
varies **given these comparison pools**. What if other recordings had
also varied? The week starting 15 September 2022 has no eligible caller
yet carries 9.55% of the comparison weight. A fixed pool includes its
contribution in every caller's matched fraction where it occurs, even
when its week is absent. This week is a concrete example of the
difference between the two questions. Omitting it changes the
two-click point ratio only from .8570 to .8608.

The [T-2759 table](../slow-or-silent/moments.csv.gz) has 173 files with
moments out of 193 recordings screened. Of 56 caller rows, three fail the
crowding screen and two lack matches in three files. The other 51 are
from 45 files in 30 weeks. Of 10,374 other moments, 2,865 enter at least
one comparison, with 4,069 links in total. **720 moments enter two to
four times**. The matched moments come from 161 files in 46 weeks,
29 also supplying callers.

## Same rows, different resampling

A return requires a step with two hunting clicks in the next 120 s,
starting at the first five-second step at least 20 s after the slow
series ends. The stricter reading also requires three or more hunting
clicks in the window. Apply the same return rule to both sides.
The ratio divides observed by expected returns. The difference is
their subtraction divided by the caller count.

| Outcome | Caller returns | Expected from the table | Ratio | Difference |
| --- | ---: | ---: | ---: | ---: |
| Original | 27/51 | 31.5041 | .8570 | −8.83 points |
| At least three | 24/51 | 29.6052 | .8107 | −10.99 points |

| Weeks sampled, handling of comparison moments | Original ratio, central 95% | At least three, central 95% |
| --- | ---: | ---: |
| 30 caller weeks, fixed, 4,000 draws | .667–1.044 | .583–1.029 |
| 47 table weeks, fixed, 100,000 draws | .663–1.050 | .584–1.031 |
| Same 47, recompute support but keep original fractions | .648–1.058 | .569–1.039 |
| Same 47, recompute support and fractions | .642–1.107 | .577–1.065 |

The last three rows use identical week multiplicities. In 59,551
draws at least one caller copy lost support because fewer than three
distinct comparison recordings remained. That removed 142,796 of
5,100,927 caller copies (2.8%). Every draw still gave a score.
**Losing support matters.** For the original return, the lower endpoint
fell by .0150 when recalculating support alone and by a further .0052
when recalculating fractions. For three clicks the latter step moved
it back up. These are changes in quantiles, not an additive variance
decomposition.

The joint difference ranges from −23.05 to +6.25 percentage points
for the original return and −25.09 to +3.64 for the stricter one.
Both straddle zero. The predicted decline of the original lower ratio
endpoint occurred in all ten batches, from −.0229 to −.0159. Omitting
one week at a time gave .8215–.9121 and .7674–.8606 respectively.
The largest change for both came from omitting 11–17 August 2022,
which removed three caller rows. These deletions overlap.

## Reproduce

From the repository root with Python 3.11+ and NumPy (tested on 3.12.16
and 2.3.5), no manual steps:

```sh
python3 -I experiments/slow-week-pools/pools.py | diff -u experiments/slow-week-pools/results.txt -
python3 -I experiments/slow-or-silent/moments.py read experiments/slow-or-silent/moments.csv.gz
```

[Codex wrote both counts](pools.py). The first uses caller-by-week
arrays. A direct row loop checks the observed counts, first 100 joint
draws and every deletion, 148 comparisons per outcome. A first
implementation stopped on a transposed file-count array before any
range was produced. The [plan](https://github.com/weals-theater/whales2human/commit/6817565f51c5e76cf59a9ac3b03c7f92ae6daf71)
did not change. The second command runs the earlier table checker.
Its 20,000 caller-week draws give .59–1.03 for three clicks, versus
.583–1.029 with 4,000 here. The published table rounds its matching
fields, so replay is only at the reported precision of 31.5 and 29.6.

## Limits and next test

This is an exploratory uncertainty audit on reused recordings from
AMAR511 (2022) and AMAR370 (2024). Weeks start on Thursday as in
T-2759. Resampling weeks assumes exchangeability and cannot separate
animals returning over several weeks or resolve seasonality. The
fixed-pool range answers a conditional question. The joint one
includes variation in both pools within this selected table.
Neither has guaranteed coverage for a population.

Use [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), University of
New Hampshire and JASCO Applied Sciences (2025), NOAA NCEI
[AEON](https://doi.org/10.25921/3xxc-dy12), via the T-2759 measurements
following [T-2038](../../discoveries/slow-click-listeners.md).
The archive names no licence. We used only derived summaries.
The same direction could contain several whales. Missed marks,
masking and company can affect selection and apparent returns.
No individual hearing or hunting response is established. On fresh
data use independently attributed trains and predeclare whether
comparison recordings are a fixed reference or part of the sample.
See the [slow-click guide](../../theories/current/slow-click-summary.md).
