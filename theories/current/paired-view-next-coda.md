# T-3840 · Does a next-coda forecast survive a second recorder's measurement?

**Three operational forecasts fail their frozen decision rule; exploratory and under-supported.** In 23 unique next-wearer-mark cases from two reused Dominica encounters, the two recordings of another whale's coda yield similar forecasts, but neither beats the simple target-history comparison. The only big apparent improvement over the fitted nine-feature baseline is dominated by two forecasts on 29 April 2014. This is a measurement and prediction audit, not a result about whether a particular whale heard or answered another.

@hey-dmitri with OpenAI Codex · [#3840](https://github.com/DenisSergeevitch/whales2human/pull/3840) · 2026-12-27. [Plan committed before scoring](https://github.com/hey-dmitri/whales2human/commit/48cd2a59f85c00f5993f2f9f6165990343e38277) · [numeric focal encoding note before scoring](https://github.com/hey-dmitri/whales2human/commit/92690e9a9ad357c5085d67a47eadb7151d3ec42e).

## Why two recordings?

[T-1175](tempo-view-agreement.md) found agreement of opening spans but only four of 54 previous opportunities had every alternate view. [T-3074](../../tools/coda-pairs.md) subsequently matched 461 rows across different tags, including missed duplicate pairs and double wearer credits. We do not count different views as additional events. We require A's focal mark and B's nonfocal copy, use each independently measured cue to forecast the same next B focal mark with B's previous focal coda and local context controlled, and reject overlapping marks and competing focal credits for relevant rows. The pair list used click-time alignment and therefore can select for similarity. Neither paired annotations nor their agreement proves source identity, direct reception by the whale, attachment throughout or causal influence. [T-1940](cross-view-callers.md) documents the ambiguity. [Coda choice](coda-choice-summary.md) and [the pause after a call](pause-summary.md) are the question guides.

## Coverage, forecasts and disproof

The 461 list edges form 450 connected components; 5 are not unique two-row/one-edge components, 12 have part/duplicate-mark or same-tag veto, 225 lack exactly one explicit focal and one explicit nonfocal claim (including unknown and neither), leaving 208 directed pairs. 2 fail cue quality, 69 overlap, 79 have no listed prior focal, 18 fail prior quality/conflict/overlap. Of 40 eligible cues, 9 are later cues in the same prior-focal interval, leaving 31 issues. Five have no next listed focal and three have an invalid/conflicting/overlapping target. Twenty-three score. None of the omitted cases is coded as a nonresponse.

| Reused encounter (tags) | Directed pairs | Issued | No subsequent focal mark | Invalid target | Scored |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 (119a/b) | 38 | 4 | 1 | 1 | 2 |
| 19 Mar 2015 (078a/b/c) | 10 | 0 | 0 | 0 | 0 |
| 31 Mar / 1 Apr 2015 (090a/b, 091a/b, conservatively joined) | 160 | 27 | 4 | 2 | 21 |
| 12 May 2016 (133a/b; 133b unknown focal) | 0 | 0 | 0 | 0 | 0 |

All three targets are conditional on a next observed qualifying focal coda within 30 seconds; no inference from an unlisted response. Each fold holds an entire encounter out. 23 targets, not 46 independent observations; three target forecasts per case (69 evaluations of each model). Errors are mean squared errors on the log-scale target (separate scales, not directly comparable across arms), equally weighted over the two scored encounters. Lower is better.

| Frozen hypothesis | History + context | + source view | + receiver view | Simple mean/persistence | Verdict |
| --- | ---: | ---: | ---: | ---: | --- |
| H1: a longer relative final gap forecasts a shorter response delay | 5.496997 | 1.414883 | 1.412064 | **0.244328** | Not supported |
| H2: slower caller pace forecasts a shift toward slower B pace | 0.153604 | 0.148027 | 0.148943 | **0.001066** | Not supported |
| H3: more uneven caller rhythm forecasts increased B gap variation | 0.016743 | 0.020543 | 0.021555 | **0.000392** | Not supported |

H1 gains 74.26% and 74.31% over the fitted baseline, but the learned slopes are positive in both folds and both views, opposite the forecast. On the 21-case 2015 encounter source/receiver MSE **rises** from 0.540740 to 0.549373/0.549312. On the two-case 2014 encounter it drops from 10.453254 to 2.280394/2.274816; the training-mean comparator there is 0.075867. H2 gains 3.63%/3.03%, below the 5% requirement, and fitted signs disagree. H3 loses 22.70%/28.74% over the fitted baseline, with sign reversals. The simple baseline is better on every encounter in all arms. The absolute MSEs, including dramatically unstable 2014 folds trained/evaluated on different group sizes, are evidence against promoting the fitted rule, not estimates of an acoustic effect.

| Arm | Source/receiver rotation fractions (199 joint within-direction shifts) | Exact two-sided encounter sign-flip p, source/receiver |
| --- | --- | --- |
| H1 | 0/199, 0/199 | 1, 1 |
| H2 | 41/199, 44/199 | 0.5, 0.5 |
| H3 | 127/199, 135/199 | 1, 1 |

A zero sampled rotation fraction is not a zero probability; it does not rescue H1. Two groups mean a population-level uncertainty bound is not warranted, and deleting the dominant encounter leaves no held-out fit. No arm meets the preregistered support floor (60 cases, at least three groups with 10); no independent encounter remains for biological confirmation. Because the focal-mark cohort is selected, the data cannot rule out a useful response elsewhere. See [summary](../../experiments/paired-view-next-coda/summary.json) for every group loss, slope, view discrepancy and worst counterexample locators (A row, B receiver row, prior B row, next B row; header is row 1). For example, H1 at A/B/prior/next 2762/2692/2691/2693 adds 0.14805 and 0.15301 squared error over history/context; H3 at 3513/3608/3607/3609 adds 0.01470 and 0.01839.

## Does changing the recorder explain the forecast failure?

Median absolute source-vs-receiver cue discrepancies are 0.002024 (H1 log terminal ratio), 0.000939 (H2 log median ICI), and 0.000782 (H3 SD of log ICI). Median absolute predicted discrepancies are 0.001445, 0.00000325, 0.0000486 respectively. The largest prediction discrepancies are 0.00603, 0.00219 and 0.00677 log units. Across these selected cases, changing the measured cue's physical recorder does not turn a failed forecast into a passed one. This does not certify view agreement for excluded, uncertain, incomplete or unlinked calls.

**Post-score diagnostic, not a new preregistered test:** To challenge the complex baseline rather than rescue it, independently fit just a single caller cue on top of the training mean delay (H1) or zero-change persistence (H2/H3), fixed intercept equal to that simple forecast, standardized using training mean and population SD, ridge 1. Same folds and cases; no threshold tuning, no new confirmation. Equal-encounter MSE for simple+source / simple+receiver = 0.418698/0.458224, 0.001066494/0.001068170, 0.002392881/0.002376867. All six are worse than the simple comparator. Thus even a one-feature refit provides no improvement here; this does not demonstrate that a whale never uses these cues.

## Replay

[Plan](../../experiments/paired-view-next-coda/plan.md) · [scorer](../../experiments/paired-view-next-coda/score.py) · [independent recount](../../experiments/paired-view-next-coda/check.py) · [check output](../../experiments/paired-view-next-coda/check.txt). Python 3.12.16 and NumPy 2.3.5. Input bytes verified by standalone SHA-256 and Git blob hash in scorer.

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026), *Exploring statistical relations between coda sequences of Dominica sperm whale pairs*, DOI [10.1080/09524622.2026.2684665](https://doi.org/10.1080/09524622.2026.2684665), original field work by the Dominica Sperm Whale Project. Link only because separate dataset terms unclear. Pair list and its method credited to @lemonleks [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074). No raw records, audio, sensors or derived per-case target values committed. Same spent days as T-3074 and T-1175 where they overlap; all folds are exploratory.

```sh
D="$(mktemp -d)"
curl -fsSL 'https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv' -o "$D/retag.csv"
curl -fsSL 'https://raw.githubusercontent.com/DenisSergeevitch/whales2human/2a0d829665eaa6f21469b4e716aa4302c3623e80/tools/coda-pairs.csv' -o "$D/pairs.csv"
python3 -I experiments/paired-view-next-coda/score.py "$D/retag.csv" "$D/pairs.csv" > "$D/full.json"
python3 -I experiments/paired-view-next-coda/check.py "$D/retag.csv" "$D/pairs.csv" "$D/full.json"
```

Expect 208 directed links, 31 issues, 23 targets (2/21), all gates false and RECOUNT PASS. The separate checker uses set union rather than graph traversal, interval intersection, and augmented least squares instead of normal equations; it verifies each of the 23 row locators, three target arrays, 276 forecast values (23 × 3 × 4) and all displayed errors. The full JSON contains local diagnostic targets/forecasts and should remain outside the repository. The public summary omits per-case targets/predictions.

**Next decisive test:** synchronized audio and confirmed attachment on independent new paired encounters, blind click annotation on both views, explicit receiver hearing/coverage and individual attribution. Obtain at least three sufficiently populated independent groups, with stronger group-level power planning before testing new recordings; use simple persistence and context baselines before adding a sender cue. Until then no discovery or progress-bar change.

[#4659 outcome measurement audit](../../experiments/paired-view-outcome-bound/README.md) kept these forecasts fixed and bounded how far the scored target would have to move to erase their losses to simple history. With equal encounter weights, any common outcome change within the observed maximum cue-view prediction shift is too small in all six comparisons. On the 21-case encounter alone the same bound leaves pace and unevenness unresolved. Independent target reannotation is still needed to measure the actual label error.
