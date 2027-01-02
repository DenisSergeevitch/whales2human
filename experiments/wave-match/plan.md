# Does pulse shape favor the unshifted partner after both links fit?

2027-01-02 · @ivanbaluta · base b6fb35789a · exploratory, fixed before comparing the audio

[The timing control](../../theories/current/shifted-point.md) (#5527) found seven known wrong-time links that passed a stationary fit and shared the entire B train with a passing unshifted window. [The profile study](../path-profile-audit.md) (#834) already tested shape and level on overlapping audio, including 13 pairs selected differently. Here we hold B and the partner receiver fixed and ask whether those seven timing impostors lose on acoustic shape. An advantage that persists when pulse positions are scrambled could come from a similar path, local background or train instead of matching individual pulses.

## Lock

One reused Norwegian encounter on 19 December 2023. Use the 100 kHz four-Top WAV from Mine et al. [S87M](../../SOURCES.md#s87m-norway-annotations), recording by Rychen et al. [S09](../../SOURCES.md#s09-whalesonic). Verify [#87's file hash](../close-lead.sha256). Known timing outcomes, previously examined levels, spectral peaks and shape studies. No training, tuning, held-out date or new navigation fit. No claim about whale identity, hearing, response or the progress bar. Both candidates are available only after offline selection.

Take exactly the seven joint F rows with same_B=1 in [#5527](../shifted-point/results.txt). In run and one-based candidate order they are C-9/1, C-5/5, C-3/3, C+5/2, C+10/4, D+7/1, D+8/8. Rebuild [#5517](../spectral-b/spectral_b.py) with its reset, shift and search on 60-270 s, including collision removal. Verify the 54 original windows by [#5519's digest](../spectral-paths/spectral_paths.py). Sort each shifted list by last B, undo shifts with [#5527's raw](../shifted-point/shifted_point.py), require the original peak in its channel and a unique unshifted window with exactly the same four B marks. Only score B against the moved channel C or D. Stop on roster or input mismatch. The original is a candidate, not ground truth.

## Scores

Use zero-based WAV columns B=1, C=2, D=3. At each original peak t, read [t-1200,t+1200) samples as float64. Use identical processing for both partners. Adapt [#834's profile](../path-profile-audit.md) with explicit boundaries. Apply the #87 fourth-order Butterworth 4-20 kHz bandpass in second-order sections forward once from zero state per cut. No new peak search or lag optimization.

* Shape. Take RMS in 240 consecutive bins of ten samples. Subtract the mean of those 240 values. For each lag 10 through 100 bins inclusive use the sum of products at that lag without padding or dividing by overlap. Give this 91-vector unit Euclidean norm. Similarity is its dot product with the other profile.
* Level. Use 20 log10 of the filtered RMS over the same cut. Subtract the mean dB of the four pulses on each receiver in each train separately to remove constant gain. Similarity is minus absolute difference in these relative dB values. This compares level patterns. Do not compare the magnitudes of scores across metrics.

Average four corresponding similarities per candidate. A positive margin (original minus wrong-time) above 1e-10 wins, below -1e-10 loses, otherwise ties. Give each train one vote. Report both scores and all losses. No silent exclusions. If any cut is incomplete, nonfinite or has zero RMS or profile norm, list the affected trains and leave the test unresolved.

## Decision and alternatives

Predict at least six shape wins out of seven. Allow one exception while requiring a win on each receiver. Four or five wins still fail this screen. This is an operational target on dependent cases, not a significance test. Compare with level wins, losses and paired disagreements. Claim a higher observed win count only if shape wins more often.

For each metric keep B fixed and average the margin over all nine permutations of four positions with no fixed points. Apply the same permutation to both partner trains. Subtract this average from the ordered margin. Require six positive differences by the same tolerance for evidence of position specificity in addition to the primary gate. Report both counts even if the first fails.

Report unique raw marks per receiver across B and both partner choices. Greedily keep trains in increasing last B time (ties in list order above) if none of their (receiver, original sample) marks has been retained. Repeat summary counts on this subset, by channel, and removing each #5527 B block in turn. Report the range of mean margins across omissions. Also report a shorter cut of [t-600,t+600) with 120 bins and unchanged lags to check dependence on the outer context. These checks cannot rescue a failed primary prediction. No independent-encounter interval is available. Stop here regardless of result.
