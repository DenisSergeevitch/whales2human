# Can the shape of the peak resolve exact ties?

@alitsvin with Codex · exploratory after the [review of #1399](https://github.com/DenisSergeevitch/whales2human/pull/1399#issuecomment-7955268312)
by @yesetsissenov. We already saw all integer-delay scores and 30 ties.
After #748's interpolation on tag recordings, test whether the 44.1 kHz
mono click waveform carries useful sub-sample information. The closest
alternative is a day-specific offset or the artifact of converting units.

Use #1399 as of 880b5c6a5. Require its same 190 test clips, four test
labels, six dates and 30 tied trials. Hold each date out completely.
Predict S01 IDN at S07 clip end by closest training median strongest delay
per label in samples. No timing features. Use fractional credit for all
minimum distances within 1e-10 samples, also count unique decisions.

Interpolate the highest bin of mean absolute normalized autocorrelation
before pooling training or test peaks. Fit the parabola through that bin
and its two immediate neighbors. Add its vertex offset limited to half
a sample, zero at boundaries or a flat peak. Report accuracy averaged
equally over dates versus integer peaks, individual labels, wins and losses,
and correctness on the 30 originally tied cases. Require >5 percentage
points of improvement, a positive gain after deleting each date score,
over half correct on tied cases, and gain above the 95th percentile of
999 permutations (seed 214) of offsets within each date and integer
peak. Refit medians each time. Report how many offsets can move.
If no offsets can move the diagnostic is inconclusive.

Repeat descriptively on the 103 earlier-only trials of #1411. Check
whether any advantage survives within adults 5560/5561 on the shared
1+1+3 cohort of #1414 (50 clips, both training and scoring restricted,
two candidates). Require the same rows as prior work or stop.
These retrospective labels incorporate acoustic evidence. No independent
sender or recipient, behavior or claim about propagation. A candidate
would need new independently localized calls on other recorders.

## Diagnostic after a flat conditional null

All 999 shuffles matched the observed gain. Check how many originally
tied trials can exchange offsets with a different label at the same
integer peak on that date. Count dates where all tied targets have
one label. Report the exact range of shuffled gains. The conditional
criterion remains binding regardless of these diagnostics.
