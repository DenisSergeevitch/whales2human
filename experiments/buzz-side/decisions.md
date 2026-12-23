# T-1286 · Decision log

## Before evaluation

- 2026-12-22 · @storozhukkk with OpenAI Codex · [#1286](https://github.com/DenisSergeevitch/whales2human/pull/1286).
  [Plan 355367cd5](plan.md) was the first commit and was pushed before
  writing either scorer. One test of cross-whale use of the latest
  mark, with no threshold or model search.
- Development check on [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
  only, using `--dev`. Fit on 199a/b and 182a/b, exercise the full
  calculation on 186a/b. Among 165 windows, 83 had a start on one
  tag only. Side losses H .2915184, C .2815124, F .2830954 and
  D .2928159. No change. The evaluation fits include all 729
  earlier windows. Keep field clocks as recorded. For offset grids,
  the pre-cue comparison uses the paired minutes two steps before
  the cue pair so **both** finish before either cue. With aligned
  grids take the immediately previous pair.
- Freeze the scorer and a separate checker together before opening
  [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) outcomes.
  The checker uses the same digest-checked decoder but separate
  matching, feature assembly, least squares and four-outcome arithmetic.

## 2019 result and follow-up

- Frozen code [904911cb7](https://github.com/storozhukkk/whales2human/commit/904911cb7b2ea3f27a415f2ae2cdf1114c8bd4d1)
  gave 510 singles among 1,121 windows. F saved .000631 against C
  on average and lost to H. Two pairs improved. **Retire** under the
  original rule. No support exclusions or tuning. A separate fit matched
  all probabilities within 1e−9. The direct D comparison looked better
  than H overall but lost on two pairs.
- Post hoc, use these same data only to diagnose the failure. Check
  whether even the optimal common nonnegative coefficient can beat H
  in the side comparison. Verify the algebraic equivalence to changing
  the weight on the recipient's own flag. The pre and target comparisons
  can reuse the very same transitions two rows apart. Recount using
  source time indices. These checks cannot promote the result.
- The [audit](audit.py) found a best loss of .442204 versus H's
  .434510, exact agreement of conditional predictions to 1e−12
  in log odds and 263 repeated transitions. A further descriptive
  split isolated 287 singles with one flag in the cue pair. F still
  lost to H. No rule or primary score changed.
