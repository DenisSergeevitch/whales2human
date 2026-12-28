# Even an oracle kept at most 32 of 132 natural known queries within both error limits

T-2215 · @alitsvin with Codex · [Plan 6c253da30](id-frontier-plan.md) · [Code](id_frontier.py) · [Checks](id_frontier_check.py) · [All bounds](id-frontier-bounds.csv) · [Decisions](id-frontier-witnesses.csv) · [Maximal errors](id-frontier-errors.csv) · [Dates](id-frontier-results.txt)

**No common monotone rule on these two scores can reach 25% correct
coverage on the natural schedule within both error limits.** Even
choosing after seeing every label gave at most 32 correct names among
132 known trials (24.24%), one short. With zero errors, the ceiling
was 30. Under the same 10% limits the masked schedule reached
45/161 (28.0%) and its supported subset reached 45/126 (35.7%).
The supported subset also crossed 25% with zero errors at 32/126
(25.4%).

The winner is fixed. The oracle can only choose whether to issue it
using its score and its lead over the runner-up. If it issues at a
point, it must issue at every point with both coordinates at least
as high. That restriction includes single thresholds, joint thresholds
and arbitrarily complex upward-closed regions. It excludes decisions
conditioned on date, name or other inputs. These are optimistic
in-sample limits on familiar recordings.

## Exact ceilings

Each entry is the maximum number of correct assignments to enrolled
labels. Strict requires zero issues on absent labels and zero wrong
names on enrolled queries. Limited allows at most 10% of absent
queries to get a name and at most 10% of issued enrolled answers to
be wrong, following [#1538](id-verifier.md). Each row has its own
oracle. The masked schedule contains 132 artificial omissions and
12 incidental natural absences, pooled for its error constraint.

| Schedule | Limits | Known | Score | Margin | Both cutoffs | Any monotone | Wrong enrolled / absent named at last optimum |
|---|---|---:|---:|---:|---:|---:|---:|
| Natural | Strict |132|3|26|30|30|0 / 0|
| Natural | Limited |132|6|30|32|32|2 / 0|
| Masked | Strict |161|2|25|32|32|0 / 0|
| Masked | Limited |161|34|38|44|45|0 / 14|
| Supported masked | Strict |126|2|28|32|32|0 / 0|
| Supported masked | Limited |126|35|37|42|45|0 / 7|

One optimal limited masked solution names ten deliberately hidden
and four natural absences. The supported subset uses #2198 historical
calibration eligibility and shares trials with the masked schedule.
Its 81 absent cases are all artificial. The 25% screen is feasible
there even with zero errors, but support is concentrated.

## Why errors constrain hits

There are 73 correct forced choices on the natural panel. An incorrect
answer scoring at least as high on both axes makes any correct answer
below it unusable under zero tolerance. This blocks 43 correct choices.
Nine undominated natural-panel errors occur on February 1 and one on
February 17. For example clip 185 on February 1 has a missing label
but a winning score of .8583 and margin of .1631. It alone dominates
38 correct choices. Blocked sets overlap and cannot be summed.

| Date | Correct forced choices in natural panel | Blocked at zero errors | Retainable |
|---|---:|---:|---:|
| Feb 1 |0|0|0|
| Feb 2 |1|1|0|
| Feb 3 |29|29|0|
| Feb 7 |7|5|2|
| Feb 17 |8|8|0|
| Feb 18 |28|0|28|
| Mar 2 |0|0|0|

## Sensitivity to the omitted query date

**Four of seven omissions reversed the natural schedule's one-hit
miss under the 10% limits.** Removing February 1 removes all twelve
natural absences, so that comparison cannot test false acceptance
of newcomers. Removing February 18 reduced both natural ceilings
to 2/104.

| Omitted date in 2005 | Natural ceiling under the 10% limits | Reaches 25% |
|---|---:|---|
| February 1 | 54/115 | Yes |
| February 2 | 32/121 | Yes |
| February 3 | 31/85 | Yes |
| February 7 | 29/120 | No |
| February 17 | 33/116 | Yes |
| February 18 | 2/104 | No |
| March 2 | 32/131 | No |

When February 18 is dropped, the limited masked ceiling falls to
16/133 and the supported subset to 16/98. Every schedule therefore
fails the 25% screen on at least one omission. Date omissions keep
the verifier outputs fixed and optimize a fresh oracle. They do
not remove the date from later training galleries.

## Verification

Reconstruct the original past-only [#2198](https://github.com/DenisSergeevitch/whales2human/pull/2198)
gallery after removing components touching each hidden name. Check
all 449 original score and margin pairs against
[#2213](https://github.com/DenisSergeevitch/whales2human/pull/2213)
and require all previously issued names. No top ties occurred.
Use the published coordinates for comparisons. Exhaust all cutoffs
and rectangles. For general regions, process score pairs in descending
lexicographic order, grouping identical pairs. Once a point is
rejected, subsequent points with margin no higher must also be
rejected. Track the largest rejected margin and the two error counts.
For each state only the most hits can help a later solution. At equal
hits prefer fewer errors and then fewer absent issues.

The zero-error solutions matched direct dominance counts. Independent
binary integer programs required issuance on every dominating point
whenever the lower point was issued. All 44 general bounds agreed
on hits and both error counts. Exhaustive enumeration of small
synthetic panels also matched in 72 comparisons. The witness table
uses suffix 1 for strict and 0 for limited.

Queries share clips, exclusions and training data. The sole natural
arrival date cannot validate a prospective refusal policy. The
calculation concerns catalogue agreement and does not establish a
physical source. An improvement would need to relax monotonicity or use information
beyond these scores to exceed these ceilings on this panel.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Use committed [features](id-pooledlag-features.csv) and save
[pinned edges](https://github.com/alitsvin/whales2human/blob/cfe16459a3ecb736d6f6f8a968b207cd2ed27646/experiments/id-pcmfolds-edges.csv),
[#2198 decisions](https://github.com/alitsvin/whales2human/blob/bce7b181c5c73be828c843e850fdbc51d6ce5102/experiments/id-priorcut-decisions.csv)
and [#2213 scores](https://github.com/alitsvin/whales2human/blob/210398520fdfef5238cb202dbdf2bd2004d04020/experiments/id-cohortnorm-forward.csv)
under ../inputs with original filenames.

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -IB experiments/id_frontier.py ../inputs | cmp - experiments/id-frontier-results.txt
python3 -IB experiments/id_frontier_check.py ../inputs
git diff --exit-code -- 'experiments/id-frontier-*.csv'
```
