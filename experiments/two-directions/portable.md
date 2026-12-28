# Check the transfer without rebuilding the Atlantic detector

23 December 2026, after [@siriusfreak's independent audit](https://github.com/DenisSergeevitch/whales2human/pull/2053#issuecomment-7989061078).
The auditor recovered all 137 Hawaiian targets and the mixture counts,
but could not reproduce the detection hashes on three platforms. The
Atlantic features remain conditional on the cache used here. Stop on a
hash mismatch as before. We have not established its cause.

For the [137-row replay](review.md) from this tree alone, use
`python -I -B experiments/two-directions/review.py --merged`.

## Short replay

Use the versions and the shell block on the [result page](../../theories/failed/two-directions.md#replay).
Keep the setup through the loop fetching the two Hawaiian sets.
Skip the Atlantic metadata loop over files, trains and dates.
Instead of running extraction and the remaining commands run

```bash
python -I -B "$E/portable.py" "$PWD" "$D/S08K"
```

The fit reads [moments.json](moments.json) and the 16 pinned S08K
tables. No Atlantic audio, tracks, or detection matrices are required.
The [reader](portable.py) refits from group moments and reconstructs
test windows with the same Hawaiian code as the main run. A separate
reader can instead use the auditor's own feature table.

## How to use the numbers

Two screens, catalogue and past. One record per observed Atlantic
training group, sorted as in [composition.py](composition.py).
Group sizes in order are 40, 276, 2, 63, 1, 157, 470, 37 and
38, 342, 4, 3, 188, 2, 308, 1010, 58, 4, 2 respectively.
Each record holds a count, a vector of 15 means and the upper
triangle of the within-group **population** covariance, including
the diagonal, row by row. For the group with one forecast, means
are its derived model inputs and response and covariance is zero.
These are fit summaries without recording IDs or click times.

The first 13 positions are in [transfer column order](pacific/test.py).
Use B's newer log median, median absolute deviation of the log
intervals, fraction retained and click count, then their newer minus
older differences. Next come the newer log median and retained
fraction for A, then the same two for C, then their mean change
in log median. This corrects the earlier description of the peer
columns. The original plan, matrices and fitted models are unchanged. Positions 14 and 15 are observed
change in B and nearer minus farther change. See the [plan](plan.md)
for window, screen and selection rules.

1. Average the means with equal group mass. Average the covariances
   with the same weights, adding the covariance of the group means.
   Use multiplicity divided by group count for the composition test.
2. For 8 or 13 inputs, solve the covariance normal equations with
   the response column. Add ten times each input variance divided
   by training row count to its diagonal. Use one in place of a
   variance below 1e-16 in this penalty. Set the intercept to mean
   response minus prediction at the means without the intercept.
3. For the 13-input fit, subtract the fitted slopes times the
   covariances of inputs with the contrast from the covariance
   of response with contrast. Divide by 1.05 times the **uncentred**
   second moment of the contrast. Use zero for zero denominator.
   Multiply that slope by the Hawaiian contrast and add to the scene.
4. Compare mean absolute errors with equal date mass. For removal
   reduce row count and group count. For resampling hold the original
   row count fixed and use multinomial multiplicities. Keep the
   1e-12 comparisons from composition.py and 1e-14 for sign swaps.

Expect scene and updated errors of .071519 and .072214, then
.072465 and .071625. Omitting the fifth catalogue group changes the
gain to +.000086. The two composition masses improving on the scene
are 27.91% and 69.73%. These are checks on a calculation, with the
same reused dates and selection as before.

## Rebuild the summary

With the original verified development cache from the full replay,
run this before any of the optional coverage diagnostics.

```bash
python -I -B "$E/freeze.py" "$D/ade" > "$D/moments.json"
cmp "$E/moments.json" "$D/moments.json"
```

The summaries cannot verify detection, group membership, the
269-file support check or the Atlantic within-group residuals.
Do not use them to certify a different cache. Credits and conditions
are on the [result page](../../theories/failed/two-directions.md).
