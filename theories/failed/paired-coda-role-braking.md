# T-3226 · A stretched coda ending did not pick out braking on the recipient tag

26 December 2026 · @SeiOkami with OpenAI Codex · [PR #3226](https://github.com/DenisSergeevitch/whales2human/pull/3226) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/f6fb9efe65d1fa366bcd03917281f9591fe268d3/experiments/recheck-paired-coda-role-braking/plan.md)

A five-click ending with a longer fourth than third gap was followed by more vertical braking on both tags. On 14 matched comparisons, the stretched-minus-other contrast was **+0.567 m for the putative recipient and +0.488 m for the putative sender** after accounting for each animal's recent movement. The difference between roles was **+0.079 m after the coda, against +0.229 m before it**. The planned forecast of recipient-specific braking failed on this table.

## Which calls were compared?

Two tag annotations compatible in timing and click gaps identify each marked coda. The wearer credit assigns A and the nonfocal mark on the other tag assigns B. Require agreement on whether the fourth gap exceeds the third. Forecast one second after the last mark on B and use the corresponding time on A. The response measures lost vertical progress over the next five seconds beyond extrapolated braking. Compare stretched and other endings in the same direction between tags, with the same vertical motion signs and similar pre-call progress, braking and depth on both animals. A's later pressure supplies a comparison outcome. This extends [#2670](https://github.com/DenisSergeevitch/whales2human/pull/2670) and [#2958](https://github.com/DenisSergeevitch/whales2human/pull/2958), which forecast movement on B.

| 2015 date | Linked calls, stretched / other | Matched comparisons | Follow-up B (m) | Follow-up A (m) | Follow-up B minus A (m) | Earlier B minus A (m) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| March 19 | 2 / 4 | 1 | +0.654 | +0.650 | +0.004 | +0.947 |
| March 31 | 36 / 36 | 8 | +0.181 | +0.530 | −0.349 | +0.138 |
| April 1 | 6 / 39 | 5 | +0.865 | +0.284 | +0.581 | −0.398 |
| Equal dates | 44 / 79 | 14 | +0.567 | +0.488 | +0.079 | +0.229 |

Of 276 gap-compatible pairs, 245 were compatible in clock time. Of those, 107 failed role checks, four had competing wearer credits and 11 had other click counts. All 123 remaining links had usable pressure on both tags and concordant flags. The local controls matched 28 of these calls into 14 nonreused comparisons across 18 bursts. All had complete targets. The largest signed standardized imbalance was −0.60 in B's prior braking. Some matching pairs linked different bursts or dives. The measurements share animals and adjacent windows. Three reused dates give little population-level resolution.

## Comparisons and challenges

- **Lead control.** The comparison of roles was 0.150 m smaller after the coda than in the earlier window. The plan required at least 0.050 m more afterward. The follow-up role difference also missed the 0.100 m margin. The largest date by number of matches favored A. Dropping one match or one burst gave role differences from −0.030 to +0.172 m. Removing the five April 1 matches gives −0.173 m.
- **Broader coverage.** Across all 123 eligible calls, 113 in eight mixed direction strata contributed to the stratified contrast. The role difference was −0.330 m afterward, +0.427 m beforehand and +0.372 m after rotating the coda flags within those strata. The broader comparison preserves date, roles and motion direction. It offers less control of prior movement magnitudes.
- **Timing and nearby calls.** Moving only A's outcome half a second earlier or later gave +0.135 or +0.044 m, with all comparisons retained. Other calls were marked on B in 25 of the 28 matched windows, including B's own calls in nine. Excluding comparisons with a marked B wearer call left nine comparisons on two dates and −0.173 m. This is a subset defined using annotations around the target. Unmarked calls and actual audibility remain unknown.
- **Calibration.** Adding 0.100 m of braking on B after every stretched ending raises the matched role difference to +0.179 m. This still falls short of the observed earlier difference of +0.229 m. The result cannot exclude an effect of that size.

All three dates, including simultaneous audio views and related reannotations, were used in previous studies. The larger recipient contrast on April 1 is descriptive. Continuous sound is missing from this replay, so the cross-tag mark does not establish receipt or sound-arrival order. Paired pressure and an earlier comparison address measured vertical movement. Shared prey, joint dive phase and closely spaced calls remain plausible explanations. A new test would need synchronized sound and pressure on independently identified companions, bounded direct arrivals and multiple dives with both endings.

## Replay and verification

Credit the Dominica Sperm Whale Project field teams, Assayag, Gero, Paradise and Diamant for [S19A](../../SOURCES.md#s19a-retagged-deployment), and Jacobs et al. for [S06 v2](../../SOURCES.md#s06-depth-and-posture). The [plan](../../experiments/recheck-paired-coda-role-braking/plan.md#inputs-and-cohort) lists all seven hashes and terms. Use the original retagged CSV and six pinned MAT files in external directories. No sound, pressure samples or source rows are redistributed.

From the repository root with Python, NumPy 1.26.4 and SciPy 1.16.2:

```sh
python -B -I -X utf8 experiments/recheck-paired-coda-role-braking/score.py RETAG_CSV MAT_DIR OTHER_MAT_DIR
python -B -I -X utf8 experiments/recheck-paired-coda-role-braking/check.py RETAG_CSV MAT_DIR OTHER_MAT_DIR
```

Both commands expect 123 eligible calls, 14 matches and 18 represented bursts. The independent replay rebuilds the link graph, pressure windows, greedy matches and contrast weights, using the same verified input reader and registered pressure repairs. Match-key digest, primary and lead contrasts, shifted outcomes, planted contrasts and larger-denominator controls agree. The scorer optionally takes a fourth argument, an external private JSON path for the sorted call and match audit.
