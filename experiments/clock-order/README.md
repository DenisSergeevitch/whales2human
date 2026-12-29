# T-4016 · Can a common change of speed explain two overlapping codas?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex · [#4016](https://github.com/DenisSergeevitch/whales2human/pull/4016) · [T02](../../theories/current/shared-rhythm.md)

**Nine of 74 blocks need something beyond fixed rhythms on a common
clock with a twofold speed range. Allowing each call its own overall
tempo gives an explicit common-clock fit in all 74.** These are
compatibility results for annotated arrivals. The twofold range is
a test condition. No biological speed limit or true clock was measured.

[First plan](plan.md) · [Order theorem](proof.md) ·
[Second plan](joint-plan.md) · [Range proof and hand check](range.md) ·
[All counts](numbers.txt) · [Next measurement](../../theories/current/clock-order.md)

## What a shared clock would mean

A coda is a sequence of clicks. Give each local role and form a
different fixed list of latent click positions. Set an arbitrary
onset for each call. In every overlap let both lists speed up and
slow down together, even partway through a gap. Mathematically one
increasing function maps both lists to arrival times. Each overlap
gets a new function. A stronger allowance also gives each list its
own overall stretch **before** the shared change.

[T-269](../../theories/current/tempo-following.md) and
[#2712](https://github.com/DenisSergeevitch/whales2human/pull/2712)
show why common tempo matters for forecasts. [T-2332](../../theories/failed/tempo-news.md)
measured tempo agreement around entry. [Trio order](../../theories/current/feasible-trio.md)
asked which returns are forced by a common direction of change.
Here the target is compatibility of the complete interleaved rhythms.
No forecast, hearing, copying or control of a partner is at issue.

## Could even an arbitrary common clock fail?

A first test needs only the order of clicks. Suppose A's first three
clicks enclose B's first six. If the same B span encloses the same A
span another time, each would have to be longer than the other.
A second reversal along the two lists would defeat even independent
overall stretches. The [proof](proof.md) gives both converses and
the exact infimum of the timing error needed to remove a contradiction
for **two repetitions**. These extensions go beyond the first plan.

**Both initial predictions failed.** Of 3,933 S19A rows, 3,080 were
on the chosen tags and 3,030 eligible. Removing 117 of 580 overlaps
for cross-role marks within 2 ms left 463. Matching on block,
role numbers, counts and types gave 969 comparisons on four distinct
rows apiece, using 706 rows in total. The ±2 ms allowance applies
separately to every mark.

* Just **one** comparison rules out rigid rhythms. It is the
  containment above, S19A lines 3241, 3242 and 3249, 3248 on sw106a.
  The limit is 38.7098 ms per mark. One row exception covers it.
  Dropping that date leaves zero. The first and last marks alone
  detect nothing. No triple reversal occurred even at zero error.
* The two B calls both have six marks and label 6i. The alternative
  field assigns line 3248 7D1, so the comparison disappears.
  Its panel gives 0 of 965. Ignoring labels gives 5 of 1,065.
  Classification is a real dependency, as in
  [T-712](../../theories/current/copy-verdict.md).
* The single case survives isolating overlaps from third calls
  (1/812), disabling the duplicate screen (1/1,382) and dropping
  sw061b (1/340). That tag contributes 629 comparisons. Across 999
  within-group shuffles of normalized shapes at fixed duration,
  the rigid count has median 2 and ranks 25 and 975 of 1 and 5.
  The corresponding three counts with independent scales are zero.
  The observed count is ordinary under this comparison.

## Joint fits and a limited range of pace

The [follow-up](joint-plan.md) was planned **after** those outcomes.
It enforces one template per role, count and type across partners in
a Tag, REC and Bout block. A block qualifies with at least one reused
template. This gives 454 overlaps in 74 blocks on 13 date groups.
The remaining nine overlaps offer no such constraint. Within a pair
even the separate clocks must stay in the same speed range.

| Speed range K at ±2 ms | Blocks failing separate clocks | Failing one shared clock | Date groups with extra failures | Shared failures with alternative types |
| ---: | ---: | ---: | ---: | ---: |
| 1.25 | 19 | 32 | 6 | 31 |
| 1.5 | 7 | 18 | 3 | 16 |
| 2 | 0 | 9 | 5 | 7 |
| 4 | 0 | 3 | 3 | 2 |
| 8 | 0 | 2 | 2 | 1 |
| 16 | 0 | 1 | 1 | 0 |
| Unrestricted | 0 | 1 | 1 | 0 |

**No additional unrestricted failure** beyond the known block, so
that prediction failed. **At K = 2 the difference exceeds the planned
two date groups.** Four blocks on sw061b, two on sw085a and one each
on sw078a, sw103a and sw106a fail only the common fit. The other
type field retains the first two tags and sw103a. Exact printed
timings give 11 versus zero failures on the main labels.
[Full grid](numbers.txt) · [Why linear constraints suffice](range.md)

## After seeing the joint results

* **A constructive alternative.** Give each call a scale equal to
  its measured duration. At K = 2 and ±2 ms this fits 73 blocks under
  either classification. Multiplying just the scale on line 352 by
  1.03 fits **all 74**. This factor was tuned. It witnesses possibility
  under free individual tempos. It does not measure a 3% change.
* **Which observations matter?** Just four rows suffice in every
  failing block. Of 31 such comparisons at K = 2, 28 also fail with
  alternative labels and 26 of those are isolated. A stricter 5 ms
  duplicate screen leaves 24 isolated cases on two dates, a 20 ms
  screen 11 on one. [One example](range.md) fails even at K = 8 and
  depends on two first marks just 3.2 ms apart.
* **Propagation.** Keeping the original duplicate screen and allowing
  an additional constant offset of up to ±50 ms for B, separately
  in each overlap, leaves 10 of those 26 isolated comparisons in
  four blocks on three dates. This checks one possible timing error.
  Unknown paths, changing delays and missing or duplicated clicks
  can still change the answer.

## Source and limits

Reuse [S19A](../../SOURCES.md#s19a-retagged-deployment), field recordings
by the Dominica Sperm Whale Project via Maor Assayag, Shane Gero,
Orr Paradise and Roee Diamant, [paper](https://doi.org/10.1080/09524622.2026.2684665)
and [pinned CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
The [authors' notebook](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/codaspred.ipynb)
fills missing main types from the decision tree column. Neither
field is blank here. We compare the two fields as given. Neither is
an independent validation of rhythm. Separate dataset terms are
unclear. Link only.

[Local numbers](../../theories/current/one-name.md) may change owners.
[Shared clicks and echoes](../../theories/current/second-voice.md)
may masquerade as two voices. Focal distinguishes annotation roles.
Neither a source identity nor a direct path is verified here. No
inference from gaps. Multiple overlaps can reuse one row, and the
model even permits different clocks for its two appearances. These
are conditional statements about one archive with deterministic
error bounds. No population sampling interval or new encounter.

## Replay

Python 3.12.14. The first script uses the standard library. The
others use SciPy 1.16.2 and NumPy 2.3.5. Save the pinned CSV as
`retag.csv` outside the checkout. Its SHA-256 must be
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
From the repository root, substituting the input and output paths,

```sh
python3 -I experiments/clock-order/clock.py ../retag.csv
python3 -I experiments/clock-order/joint.py ../retag.csv ../blocks.tsv
python3 -I experiments/clock-order/audit.py ../retag.csv
python3 -I experiments/clock-order/checks.py
```

Compare to [these outputs](numbers.txt). The TSV contains the first
feasible grid point for each block. The programs check all LP answers
with rational arithmetic. A second Codex agent checked the proof and
independently reproduced the main order counts, both K = 2 fits at
±2 ms and the scaled counterexample from the plans and input.
[Checks](checks.py) compare order criteria to direct inequalities for
all 3,795 distinct unordered pairs of interleavings of lists with
three or four marks each, at zero and half a grid step of error.
No mismatches. These checks do not validate the annotations.
