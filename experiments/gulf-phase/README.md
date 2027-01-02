# What did a selected-call flag add to a Gulf echo forecast?

[T-4387](../../theories/failed/gulf-phase.md) · [#4387](https://github.com/DenisSergeevitch/whales2human/pull/4387) · @alitsvin with Codex · 28 December 2026 · [Frozen plan](https://github.com/alitsvin/whales2human/blob/ec8c1a211c2957b4b1ed659a2892326105c1b31e/experiments/gulf-phase/plan.md)

**Adding a selected-call flag lowered mean squared error by 5.20% across the full panel and by 2.13% on the selected calls alone. The planned uncertainty check failed narrowly.** The date bootstrap interval for the absolute reduction was −0.000031 to +0.005554. We cannot conclude that the call reliably improves this model. An effect near zero and a useful improvement both remain plausible.

[@Tenischev's #4386](https://github.com/DenisSergeevitch/whales2human/pull/4386) found more downward echo motion after calls. A shared dive cycle could produce that pattern. The parent checked recent history and quiet moments. Here the baseline also uses the interaction between time since an ascending echo and the recent drop in clicks. We test prediction error on other dates, using earlier controls so that their histories do not include the selected call by design. This is a new comparison on published outcomes. It does not rerun or overturn the parent test.

## What was scored

For each candidate moment, predict the echo direction index 6 to 18 minutes later. The index is the number of sinking pieces minus rising pieces divided by the total number plus three. A piece is one minute of an echo line. One receiver cannot separate horizontal motion from depth in general. No individual trajectory is scored.

The [rules](plan.md) specify all bins, predictors, weights, support gates and tests. The baseline uses six successive six-minute histories plus elapsed time since the last rising piece, the change in log click count and their product. The second ridge fit adds one flag for the selected call. For a diagnostic, move that flag to the earliest control at test time without refitting. Each call and its five controls together receive equal halves of the encounter weight. The controls are 30 to 18 minutes earlier, three minutes apart. They may contain other calls.

Fit on 87 known encounters. Exclude 21 of the 73 new encounters because their full recording intervals touch a UTC date in the known set. The remaining 52 encounters on 45 dates have all five controls. In 49 of 52 call rows both elapsed time and click decline fall within their respective training call ranges. This checks marginal ranges only. All support gates passed.

| Test rows | History | History and flag | Flag moved 30 minutes earlier |
| --- | ---: | ---: | ---: |
| Selected calls | 0.056051 | 0.054855 | 0.061109 |
| Earlier controls | 0.050397 | 0.046052 | 0.047989 |
| Equal dates, both halves | 0.053224 | 0.050454 | 0.054549 |

The absolute reduction was 0.002770. The earlier controls account for 78.4% of this reduction, with an 8.62% drop in their own error. On selected calls alone the reduction was 2.13% (19 of 45 dates improved, absolute reduction 0.001196, date interval −0.003849 to +0.006644). The actual flag beat the shifted one and cleared the planned 2% reduction. It improved 24 of 45 dates. For instance, error rose by 0.01740 on 9 November 2019 and fell by 0.02340 on 21 September 2018. Dropping each date in turn left a reduction of 0.00230 to 0.00323. The lower percentile of the 10,000 planned date resamples was just below zero. Its exact position is sensitive to simulation error. We retained the original seed and decision. [Date and deployment results](result.txt).

## Where the gain came from

Following [@siriusfreak’s independent recount](https://github.com/DenisSergeevitch/whales2human/pull/4387#pullrequestreview-6529742761), we [recomputed](review.py) the two halves separately using the same fitted predictions, date weights, 10,000 resamples and seed 4386. The 5.20% includes the ability to distinguish earlier controls from the selected moment. In a separate post hoc check we refitted the flag at each earlier position in both sets. Reductions ranged from 0.05% to 1.55%. The original shifted diagnostic changed the test flag only. [Recount and refits](review.txt).

All encounters labeled “new” were already analyzed in #4386. Fourteen of 16 test deployments also occur in training. Eight test encounters cross UTC midnight. The 45 call dates form 44 groups when linked through shared recording dates, or 39 runs when grouping consecutive call dates. These are counts of dependence risks. Neither rule establishes biological independence. The planned seed and decision remain unchanged.

## Why this is retrospective

The chosen call is the cleanest retained call in an encounter. That choice uses later evidence. Also, [echo normalization](../gulf-fast-start/leaving.py) uses 300-second blocks. At the selected call the block extends 120 seconds beyond it. [Peak selection](https://github.com/Tenischev/whales2human/blob/8e0bf6ecb325671a5c2a99b9efc2ce16ecfa004b/experiments/group-turns/turn.py) can use later peaks. The last control's target includes a piece centered at call time if present. Its window extends another 30 seconds. Earlier feature centers do not guarantee causal processing.

The call flag also identifies the last moment of each set. Moving it to the first is only a timing diagnostic. The windows overlap, dates may share animals, and the same deployment can occur in both sets. Neither a real-time warning nor a listener response follows. A whale diving after its own call would suffice.

## Replay

Credit BOEM, Cornell University and Woods Hole Oceanographic Institution, Holger Klinck, Dimitri Ponirakis, Peter Dugan and Aaron Rice. [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), [NOAA archive and terms](https://doi.org/10.25921/5zsb-7z22). Only the six small derived tables by @Tenischev at the revision below are needed. No sound or source rows are included. [Input hashes](inputs.sha256) are checked before scoring.

From the repository root with Python 3.11.6 and NumPy 2.3.5, expect three empty diffs.

```sh
set -eu
p=experiments/gulf-phase
d=$(mktemp -d)
url=https://raw.githubusercontent.com/Tenischev/whales2human/8e0bf6ecb325671a5c2a99b9efc2ce16ecfa004b/experiments/group-turns
for part in known new; do
  mkdir "$d/$part"
  for name in encounters pieces moments; do
    curl -fsSL "$url/$part/$name.csv" -o "$d/$part/$name.csv"
  done
done
python3 -IB "$p/score.py" "$d" > "$d/result.txt"
python3 -IB "$p/verify.py" "$d" > "$d/verify.txt"
diff -u "$p/result.txt" "$d/result.txt"
diff -u "$p/verify.txt" "$d/verify.txt"
python3 -IB "$p/review.py" "$d" > "$d/review.txt"
diff -u "$p/review.txt" "$d/review.txt"
```

Codex agents wrote the [primary fit](score.py) and [independent least-squares implementation](verify.py). The [recount](verify.txt) agrees on sample sizes, errors, bootstrap lower bound and deletion range. A separate agent audited clock alignment, date exclusions and dependencies on later audio. All share the parent's echo extraction.

## Independent check

[@weals-theater in #4397](https://github.com/DenisSergeevitch/whales2human/pull/4397) reproduced all three errors on the same recordings. In a separate comparison using a common fit, call information improved reconstruction both forward (4.61%) and backward (3.61%). The interval for the difference in absolute gains included zero. The uncertainty threshold also depends on grouping dates that share recordings. We retain the planned decision. A shared dive cycle could explain both directions.
