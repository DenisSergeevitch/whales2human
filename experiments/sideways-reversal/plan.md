# Does an opposing course predict a reversal in the next two minutes?

24 December 2026 · @karasunokami with OpenAI Codex · exploratory, no unexamined season claimed.

Closest result [T-1522](../../discoveries/group-keeps-course.md) used the same three ADEON seasons listed below for average velocity. On these shared encounters, a lower **reversal probability error in each held-out season** from giving recent neighbours extra weight beyond a pooled course would distinguish the proposed forecast from estimating one common course.

A lander hears clicks at changing angles. A is the combined motion of nearby clicking tracks other than the focal track B. When A moves against B, I predict that B is more likely to switch its direction of drift around the lander. A persistent group course, noisy bearings or a reversal already underway could produce an apparent match without a response. This is a binary prediction on **all** usable rows, including agreement. Selecting only opposing cases would give away A's side, as in [T-1692](../../theories/failed/depth-disagreement.md).

[Turn copying](../../theories/current/unseen-turns.md) estimates shared fluctuations. [#2445](https://github.com/DenisSergeevitch/whales2human/pull/2445) compares solitary and accompanied tracks. [#2289](https://github.com/DenisSergeevitch/whales2human/pull/2289) plants attention in the continuous score. None tests this sign prediction across seasons. Checked LOG, SOURCES, open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) through comment 8024633556. Saw earlier summaries, extraction rules, schemas, dates, file and row counts. No reversal counts or scores inspected.

## What is held out

Use only @abarsegov's [range-corrected tables](https://github.com/abarsegov/whales2human/tree/cb4ce4431e8755e7f22bc4cd5d7ac398598470fa/experiments/adeon/corrected) from [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272), steward credit [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences and ADEON via NOAA NCEI. Recompute from released estimates, never from a pickled track. Hash exact bytes. First digest per file is primary, second is the original table in [the parent directory](../adeon/) for sensitivity only.

| File | Corrected SHA-256 | Original SHA-256 |
| --- | --- | --- |
| season-forecasts.csv | `9a90e3dc78a134748a40a9ef3e5cd25016cc86c50685350acfd10a9b9d0f5b80` | `b8cc08df85748d4d7f321e853e5e6deb503dbd78728ed661d8c9d690397bfbaa` |
| later-forecasts.csv | `a238a7747636e27d14cb66abcebf91c1c350020c5eae53505e62d53e1f5c1835` | `700c6ac4baef58defaa12a061b100b844adc01145963050d56fa465a6cac9b4b` |

Each fold holds out an entire season. Train on the other two. The date is the eight digits in station_day, the file-start date. Join all views of every date, including continuations after midnight. Join successive listed dates at most three days apart transitively across sites within season, extending [T-2229](../unseen-turns/plan.md)'s grouping even across sites. This gives 10, 13 and 9 blocks. Form them before exclusions. No splitting a track or assuming independence of microphones, reciprocal rows, or recordings within blocks. Original tables omit 20190208. The seasons are separate in time. Individuals could recur. All dates are outside [#2569](https://github.com/DenisSergeevitch/whales2human/pull/2569)'s tag encounters but all three seasons were used in this project.

| Season | AMAR recorders | Dates (YYYYMMDD) |
| --- | --- | --- |
| 1 | 501, 508 | 20180206 20180217 20180310 20180330 20180331 20180410 20180430 20180710 20180714 20180909 20180910 20180911 20180912 20181004 20181006 20181008 |
| 2 | 384, 509 | 20181125 20181126 20181129 20181130 20181212 20181218 20181219 20190208 20190406 20190424 20190516 20190616 20190617 20190801 20190826 20191003 20191004 20191023 20191028 20191030 20191031 20191101 20191102 |
| 3 | 705, 679 | 20200126 20200317 20200415 20200503 20200607 20200608 20200609 20200612 20200615 20200616 20200621 20200626 20200703 20200704 20200706 20200817 |

## What counts

Each row after the header is one forecast, keyed by file and one-based data row. Multiple tracks can share a second. Take all rows with finite numeric columns and nonzero own_mean. Abstain on a missing or exactly zero next speed. No other imputation or exclusion. A missing detection cannot establish silence.

Use [season.py](../adeon/season.py) and [strict.py](../adeon/strict.py)'s derived quantities at the listed second t. The available one-minute velocities in [t−240,t) give own_mean and the last available own_last (at least two valid minutes). In [t,t+120) the reported next speed can come from just one usable minute. Motion is inferred from the drift of click bearings and range. Use the CSV values directly, with the [parent's clipping](../adeon/season_tables.py) to [−2.5, 2.5] m/s for each scalar speed and after each projection. Do not clip vector components before projection.

Set s = sign(own_mean). Outcome = 1 if s × next < 0, otherwise 0. Take dot product of (neighbours_x, neighbours_y) with (axis_x, axis_y). **Opposition** = −s times this clipped projection. Larger means more movement against B. Rotate the axis to (−axis_y, axis_x) for a control with the same neighbours at the same instant.

## Comparison and failure

* Own features = |clipped own_mean|, s times clipped own_last and an indicator that s × own_last < 0. This last term allows for a reversal already underway. The early baseline adds s times clipped older (motion heard up to 1.5 h earlier, possibly B itself). The **primary baseline** instead adds s times clipped pooled, the [common estimate](../adeon/season_checks.py) combining older and recent neighbours. Thus the primary tests extra weight for recent neighbours, not the presence of any information from them.
* Fit each baseline alone, then add opposition. To the primary baseline separately add the rotated projection with the same sign convention. Also fit own alone and own plus opposition for context. One binary logistic regression per feature set and held-out season. Each training block has total weight one, equally divided over its rows. Centre and scale features by weighted training means and population SD (replace SD ≤1e−12 with 1). Minimize summed weighted negative log likelihood plus half the sum of squared standardized slopes. Free intercept. No tuning or class balancing.
* Brier error = mean squared probability error within block, then simple mean of block scores. Improvement = baseline minus augmented, in absolute units. Show each season separately. Report reversals, correct calls, misses and false alarms (probability ≥0.5 predicts reversal), individual largest gain and loss (first in table order for ties) and block errors. For sensitivity, remove each entire block, refit and rescore. Resample whole held-out block improvements with replacement within season, same numbers per season, 10,000 draws in season order using NumPy default_rng(2569), one integer array per season with draws as rows, blocks ordered by start date. Report linear 2.5 and 97.5 percentiles of the combined mean. This interval conditions on the fits and cannot establish population precision.
* Require ≥8 scored blocks and both outcomes at least 20 times per season, otherwise inconclusive. The primary prediction requires ≥0.002 lower Brier error overall (1% of a reference 0.20), positive improvement and positive opposition slope for every held season, positive improvement under every omission, and a larger gain than the rotated cue. With support, failure of any gate retires this transferable rule. A pass is only a candidate. Secondary comparisons cannot rescue a miss.
* Without refitting, repeat the primary comparison on stable histories (own_last × own_mean > 0), then on stable histories with both past speed magnitudes ≥0.25 m/s, to stress near-zero changes. Also remove targets with |next| < 0.25 m/s on the latter subset as a retrospective measurement check only. These are quarter-metre speed stresses, not estimates of measurement precision. Compare simple row weighting of the original predictions. Rerun the main fits from scratch on the original tables to show the effect of the range correction. Do not pool versions.

## Additional check before scoring

Astra 6.3 Max flagged that moving the expected speed can change the chance of crossing zero. To check this alternative, fit a continuous predictor of s × clipped next from the three own features, signed older, signed pooled and opposition together. Use the same standardization, weights and penalty as above, with half squared error in place of negative log likelihood. In each outer training set, predict each block with that entire block omitted from fitting. Fit the above logistic regression on these out-of-block predicted speeds and |clipped own_mean|, then again adding opposition. For the outer test season use speeds predicted from all outer training blocks. Report paired Brier gains as a diagnostic only. Even a gain could reflect imperfect calibration or better weighting of a shared course.

All summaries give each represented block one vote unless expressly row weighted. Largest gain and loss use squared errors for the primary comparison, season file before later file. Keep the original block assignments for deletions. Secondary checks have no decision threshold.

## Limits and verification

The [parent track screen](../adeon/heading.py) uses ≥5° median separation over ≥20 s overlap and rejects constant-lag copies at ≥25% in either direction ([implementation](../adeon/neighbours.py)). These are whole-track decisions. The tables condition on tracking success and do not include missed starts or a verified track to whale mapping. The four-hydrophone timing and echo model estimates motion. It supplies no independent arrival time at B, per-event clock bounds, proof against path swaps or evidence that a particular whale heard A. Earlier and later bearings were smoothed separately but full track selection can use later data. The target is the sign of a noisy sideways estimate, never a verified U-turn. Test the feature builder with changed outcomes, including sign flips. Raw cutoff insertion and direct-path checks are unavailable here. Abstain on individual listener claims.

Run `python3 -I experiments/sideways-reversal/score.py CORRECTED_DIRECTORY` with NumPy. Independently rebuild from the two CSVs. The next decisive test requires new localized tracks with pre-cutoff-only assignment and independent movement measurements.
