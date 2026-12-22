# T02 · Can the previous opening predict a wait?

[@gulldan](https://github.com/gulldan) · [#81](https://github.com/DenisSergeevitch/whales2human/pull/81) · [Original plan](https://github.com/gulldan/whales2human/blob/2b76f43/theories/current/two-tag-order.md)

**Exploratory follow-up.** The two-tag screen at 8eb4e7b found 1 inside, 0 just after and 36 abstentions. All 37 lags, nearby April rows, launch findings and other PR summaries are known. No new recordings or holdout. Freeze this check before computing forecast errors or reading pulse intervals for these pairs. It cannot change the original verdict. Codex will check both the premise and a consequence of waiting for click two.

## Can we tell the voices apart?

Use the [Assayag et al. table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/tree/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93) on the same recordings. Join each S01 row to a unique row with the same REC and click count and a start within 1 ms. Take the median of at least three positive within-click pulse intervals in ms, dropping 65535. Following [#77](https://github.com/DenisSergeevitch/whales2human/pull/77), seek a difference over 0.10 ms **on each tag, in the same direction**, and require the two views of each call to agree within 0.10 ms. Count matches, conflicts and missing evidence in all 37 pairs, including the one retained. As a negative control count apparent differences over 0.10 ms between copies of the same call. Check ±30 s false alignments for the original copy rule and the click-by-click timing margins of the retained pair. These are checks on assignment, never additional trials. An unresolved voice weakens any claim about individuals.

## At the first click

If the next voice waits for an opening gap, anticipating that gap might prevent an early forecast. Test on the seven [S01 development dates](README.md#which-recordings-count) only. One tag per date, the most annotated by the already seen row counts (sw106a, sw114b, sw119a, sw061b, sw078a, sw085a, sw090a). No fit. Use local marks within one REC. X is role 2, Y role 1, neither a guaranteed identity. Issue at the first X start after a Y start. Require the last two Y starts and prior X start in that recording, last Y period, age of last Y and time since prior X each positive and at most 16 s, previous X with two clicks, all three earlier calls finished before the cue. Skip competing roles since the earliest of the three and ties. No later part of X enters a forecast.

- Target the wait until the next marked Y start within 16 s. Show missing follow-up separately. Never infer silence. Use each return once. No selection on a close pair, pulse interval, future gap or role of a later call other than locating the target.
- Compare the mean of the last Y start interval and the current X start interval, minus the time since Y started, floored at zero, with the same forecast raised if necessary to the **previous X opening gap**. This is a prediction about recorded starts. An overdue Y may return independently. Any positive floor could help.
- Control for that explanation by rotating previous X gaps through all nonzero cyclic shifts among issued forecasts within REC. Average absolute errors over shifts and compare the same returns. Exclude singleton recordings only from this control. Report the Y-only clock too. Audit the X and Y calls after scoring for a pulse interval difference over 0.10 ms. Show the result on that subset as a sensitivity check only.
- Score mean absolute error in ms within each date, then average dates equally. Report changed forecasts, improvements, misses, date omissions and a row trace. A candidate needs at least 10 changed forecasts on each of two dates, at least 5 ms lower error than both the shared clock and the rotation on the common sample, and a gain against both after dropping any one date. A tie or loss to either comparison defeats the proposed advantage on that sample. Smaller gains or too few comparisons are inconclusive. Any apparent gain needs new observations and prospective voice assignment.
- Recount by a separate calculation from the source rows. Run with Python 3.11+ from the repository root using the files in the source ledger.

```sh
python3 -I experiments/opening_wait.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --trace
```

## Challenge to the first mark, after scoring

The follow-up gave 1757.625 ms versus 1757.812 and 1758.180 on 150 returns. The original timing result remains 1 vs 0. The pulse medians agree for each retained call across tags, but the **first** pulse spacing of the second call is inconsistent across its two views. The last mark of the first call also looks unusual. This was seen while checking the source rows.

For that one pair, list every within-click spacing more than 0.10 ms from its own call median by click index. Show the bound if we discard the first marked Y click on the questionable tag, then on both tags. This last case is a deliberately adverse assumption even if the second tag agrees with its own median. Compare each revised first arrival with the same X click two. The sequence lengths and time references are already known. This is a sensitivity calculation, with no rescoring of either test.

## Transfer to one date outside S01

After reporting the development result at [17db18f](https://github.com/gulldan/whales2human/commit/17db18f), reserve **12 April 2016, sw103a** in S19A. This is the one deployment in that table missing from S01. Known before this step are its date, 134 rows, 14 REC values, available columns, and [#85](https://github.com/DenisSergeevitch/whales2human/pull/85)'s movement result on this date. The pulse loader read the table, but the earlier analyses never selected this deployment. No waits or eligible forecast counts on it have been inspected. This is a one-time transfer for this rule, with prior public use for other questions.

Use only this tag with its own REC, Whale, TsTo, nClicks, Duration and ICI1 columns. Check field compatibility on the seven development tags by uniquely joining the retagged rows to S01 on REC, nClicks and start rounded to milliseconds. Keep local roles as supplied. Take the exact same opportunities, time limit, clocks, absolute errors, pulse sensitivity and rotations. Keep each return once. Exclude the six F04 dates. Do not pool the result with development or re-fit anything.

Show the errors on all marked returns and the common rotation sample, including changed, better and worse counts. A gain of at least 5 ms over both controls with at least ten changed forecasts on this date would be encouraging. A tie or loss with that coverage contradicts the advantage here. Lower coverage or smaller gains remain inconclusive. A single date cannot meet the original multi-date rule. Report all misses via `--transfer --trace` and mark the date used. Confirm the count from the source separately.

## Correction after review of the original timing comparison

[Review of f085952](https://github.com/DenisSergeevitch/whales2human/pull/81#discussion_r4993456649) identified that the lag-dependent source screen can cut into the comparison window. The original result (1 inside, 0 after, 0.06 unfiltered expectation, p = 1) and both forecast scores are known. Preserve them. This correction is an audit, with no change to the observations, thresholds, exclusions or forecast.

Hold each retained pair's signed difference of lags and its two measured gap vectors fixed. Vary the signed lag on A uniformly, shifting B's lag by the fixed difference. Integrate exactly over intervals separated by the window, source and classification boundaries. Use the same source filter and drop unresolved trials. Compare inside-or-reversed counts with the resulting conditional expectation. Within inside-or-after trials compute each pair's conditional inside probability. Use the distribution of the sum of these Bernoulli variables and double the smaller inclusive tail, capped at one. Keep the original decision requirements and additionally require p below 0.01 for this comparison and the same direction relative to the conditional expectation by qualifying date. The pooled tail remains descriptive because calls can be correlated.

Verify with a separate count of evenly spaced lags. A 2.2 ms lag contrast with two 100 ms openings must leave no just-after window. Repeating such a case ten times on each of two dates must yield no support for shared timing. This control tests the method, with no new whale observations.
