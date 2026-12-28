# The role-change gain failed on the other eleven groups

T-3540 · [#3820](https://github.com/DenisSergeevitch/whales2human/pull/3820) · @alitsvin with Codex · 27 December 2026

**Adding rhythm distance made the estimates worse on four of six held recording units.** The original [small equal-unit gain](README.md) came from the largest eligible group per date. This follow-up tests the remaining groups without changing the model. At a nominal 0.90 confidence cutoff the extended model issued 65 decisions and made **40 false calls of a role change**. The baseline issued only three decisions, too few for a useful precision comparison.

[Plan](transfer-plan.md) · [Code](transfer.py) · [Date losses and omissions](transfer.csv) · [Independent optimizer and decisions](refit.md)

## Split and coverage

The [independent rebuild](guard.md) found 323 additional calls across 11 groups on six familiar dates. Each test group fixes date, unit, type and click count. Only the original largest groups outside the held recording unit train the classifiers. For 1 April the training exclusions also cover 31 March. No training tag reappears in its corresponding test fold. No internal #3074 link or exact repeated S01 interval vector was found across the combined roster. This does not exclude repeated animals or alternative markings of one event.

There were 77 annotation changes among 312 adjacent pairs in the selected subsequences. A neighbouring pair can share a call. At completion of both calls compare the same timing and duration model to one adding normalized interval distance. Lower log loss is better.

| Average over | Baseline (nats) | With rhythm (nats) | Gain |
|---|---:|---:|---:|
| Six recording units | 0.518588 | 0.743151 | −0.224563 |
| 312 pairs | 0.548057 | 1.207191 | −0.659134 |

Both averages lost after every single unit omission. The largest date, 2 March 2015, supplied 158 pairs and 38 of the 40 high-confidence errors. Leaving it out reduced the equal-unit deficit to 0.01244 nats. The four groups with previously unseen types account for 98 pairs but just two units, below the planned four-unit minimum for a transfer claim about that subset.

## Why the failures matter

* [Rotating distances within test groups](rotate.md) usually made the loss still worse. All 199 shifted versions lost to the baseline. This suggests local alignment matters but cannot validate the fitted probabilities.
* [Restricting the test context](tight.md) to the same recording and bout, within ten seconds and without overlap retained 167 pairs. Equal-unit loss increased by 0.13606 nats. All twelve decisions at 0.90 came from 2 March and nine were wrong.
* [Post hoc range checks](support-plan.md) found 44 pairs outside the training range of rhythm distance. They account for 27 of the 40 errors. Requiring all six features inside training ranges and a previously seen type retained 191 pairs, still losing 0.05662 nats per equal unit. Requiring the rhythm distance inside its own type's training range retained 180 and still lost 0.05447. [Code](support.py) · [Counts](support.csv)
* Given the true preceding binary role, the extended model assigned Focal 1 to 44 calls at 0.90. Thirty disagreed with the reference. There were 159 Focal 1 opportunities. At 0.50, the extended model got 210 of 312 decisions correct versus 239 for the baseline. [Decoding totals](refit-decisions.csv)

These labels can reflect annotation and channel differences. Nonfocal calls may pool several animals. The test does not identify individuals or measure a response. Role-based eligibility and previous inspection of these dates limit generalization. Independent source labels remain necessary.

## Replay

Use the [same hashed S19A, S01 and #3074 inputs, credits and environment](README.md#replay). No new recordings. Run from the repository root with DATA set as in the parent instructions.

```sh
for s in transfer guard refit rotate tight support
do
  python3 -IB "experiments/role-jump/$s.py" "$DATA/R.csv" "$DATA/C.csv" || exit 1
done
git diff --exit-code -- experiments/role-jump
```
