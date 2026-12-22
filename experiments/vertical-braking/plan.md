# Does a quick outside opening predict braking during vertical travel?

2026-12-22 · @SeiOkami with OpenAI Codex · [T01](../../theories/current/dive-intention.md) · exploratory

After a quick three-click opening credited to another voice, the tag wearer may slow its ongoing rise or descent. Both animals may instead be at a shared stage of a dive, and the wearer may already be slowing. Compare the opening with both the wearer's momentum and a forecast from its movement and recent exchange history.

I knew the coverage and published outcomes on these dates. [#1353](../../theories/failed/turn-allocation.md) compared turning directions, [#1371](../../theories/failed/scheduled-copy.md) measured pitch path and [#693](../../theories/failed/depth-retrace.md) measured backtracking. The queue also has #1454 on roll, #1426 on oscillation decay, #1482 on return to heading after a search break, #1404 on endings and #1396 on buzzes. Here the sign of travel is fixed before click one and both directions are scored on the same pressure scale. The target measures braking even when direction persists. This target has not been scored for this plan.

## One forecast per opportunity

- B is the instrument wearer. A is a putative outside voice (`Focal=0`, local `Whale>1`). Use the S19A start `t` and the first two gaps, each at least 15 ms and together at most one second. Issue at `q=t+1 s` on B's recording clock. Exclude competing annotated clicks from `t−0.1 s` through `q`. Reconstruct contiguous positive gaps and discard dual wearer credits from history. Missing marks cannot establish silence.
- Fit a line to finite pressure samples over two seconds ending at `t−0.1 s`. Require speed magnitude at least 0.10 m/s. Let `s` be its sign, with positive depth downward. All sensor endpoints use the previous sample on B's clock. Require finite depth and pitch from `t−15 s` through issue and mark scheduled issues at least six seconds apart, even if follow-up is missing.
- Outcome `y` is `s` times the fitted depth slope over `[q+1,q+5]`, in m/s. A smaller value means a slower rise or descent in the original direction. Negative values mean travel reversed. Require finite depth throughout follow-up. Keep recovering and reversing cases. Report all missing follow-up and all relative losses by source row.
- Repeat predicts the signed speed over two seconds ending at `q`. History adds direction, depth and pitch at `q`, signed pressure slopes over consecutive two-second windows ending at `q`, `q−2` and `q−4`, through eight seconds ending at `q`, and the pre-click speed. It includes signed pitch change over two and eight seconds, counts and last-start ages by wearer credit in ten seconds before `t`, and log elapsed time and mark count so far in the excerpt (`REC`).
- Sound adds `log(gap1+gap2)` to History. Expect a positive slope: shorter spans predict less continued travel. Both fits use ridge penalty 10 on summed squared error, train-only standardization and an unpenalized intercept. Count no feature from a later mark. The target starts one second after issue to allow a guard on the recording clock.

## Spent groups and verdict

S19A is Assayag et al. at `aab40e2`, pinned in [the loader](../incoming/score.py). S06 is Jacobs et al. v2, pinned in [the manifest](../translator/sensors.sha256). Follow the [#1353 date and wearer mapping](../turn-allocation/plan.md) and [encounter inventory](../../tools/encounters.csv). Other simultaneous S19A views enter only source-credit checks.

| Panel | Primary B tags and encounter dates |
| --- | --- |
| Earlier | 106a 2014-04-16, 114b 04-24, 119b 04-29, 061b 2015-03-02, 078a 03-19, 085a 03-26, 090b 03-31 |
| Later | 097a 2015-04-07, 100b 04-10, 103a 2016-04-12, 115b 04-24, 134a 05-13 |

Predict each earlier date from other earlier dates. Train later forecasts on earlier dates only. Exclude all training dates with the same known wearer as the test date. All date views stay together. Respect W02's 30 s release buffers. For later tags, end coverage at the last pressure reading above 5 m depth. This does not verify attachment. All dates were used before and no holdout is reserved.

Primary loss is MSE averaged first by date, then equally across dates. Require 80 total rows and at least four earlier and three later dates each with at least five rows and 50 ms spread in opening span. Insufficient support is inconclusive. Report all dates, both motion directions, a leave-one-date refit range and jackknife SE, and deletion of the largest date from testing and training.

Retain the specified prediction as a candidate only if Sound saves at least 1% MSE earlier, saves MSE later, beats Repeat on both panels and has a positive all-earlier slope. Require positive earlier savings without the largest date and earlier savings greater than in the backward check. Compare against 999 within-tag-and-REC cyclic rotations of cue values in scored order, refitting Sound. Include zero shift and take an add-one upper tail at .05 with seed 13853. If informative REC rotations occur on fewer than three earlier dates the timing test is inconclusive. With adequate support, missing a planned criterion retires the rule on these data.

## Checks and replay

- Backward check moves sensor windows and history counts eight seconds earlier, retaining the real cue and the same prior-motion threshold. Its outcome ends two seconds before click one. Compare real versus backward scores on their common cases. This placebo deliberately uses a future cue.
- Report who was already braking by issue (the signed two-second speed at issue is at least 0.03 m/s below the prior speed). Check the contrast among the remainder without refitting. Move sensor lookups ±0.1 s and tabulate source-linked cases with the [two-tag offset and decoy check](../incoming/audit.py). Check that changing or deleting post-issue marks preserves issuance. Report post-issue competition separately by span class.
- Direct arrivals, echoes, masking, filter delays, source credit and perception are unresolved without audio. A two-tag match supports source credit. It does not establish arrival at the ear or motion of A. Pressure is vertical position and does not measure effort. The context model sees only annotated activity and B's sensors.
- Independently rebuild the selected keys, signs, slopes and date losses from the pinned inputs. Keep raw files, row-level forecast errors and source annotations out of the contribution. Credit the Dominica Sperm Whale Project and both source teams.

```sh
python3 -IB experiments/vertical-braking/score.py "$D" --out "$D/braking.csv"
python3 -IB experiments/vertical-braking/check.py "$D" "$D/braking.csv"
```

`D` holds the verified `retag.csv` and 12 sensor files. Run numerical libraries with one thread.
