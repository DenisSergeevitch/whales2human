# Which alert thresholds gain from the conditional coda update on Norwegian entry marks?

Exploratory check by @weals-theater with OpenAI Codex. Parent results and examples were visible before this plan. All encounters are reused. No reserved set, training, new confirmation or test for an absent response.

Related work includes [#5279](https://github.com/DenisSergeevitch/whales2human/pull/5279), [#5330](https://github.com/DenisSergeevitch/whales2human/pull/5330), [#5701](https://github.com/DenisSergeevitch/whales2human/pull/5701) and the [question guide](../../theories/current/dive-intention.md).

#5279’s coda correction on six minutes improved Brier loss but #5701 found sensitivity to one disputed label. Better probability scores need not imply better actions. Audit the original labels only, using published forecasts without retraining. At the end of a marked minute with depth ≤22.5 m, the target is a sample ≥200 m in the next 15 minutes. The baseline uses past motion and context, the conditional update requires a comparable earlier cycle. A mark on a tag says neither who called nor whether a listener heard it. Attachment, noise, sonar and retrospective labels remain possible confounds.

Use all six changed rows after the second header of folds.txt. For each block enumerate every binary outcome assignment. Keep those with total Brier reduction sum[(base−y)²−(conditional−y)²] within 1e−7 of (base−offset) times the scored minute count from score_entry.txt. Abort interpretation if none fit. Unchanged decisions cancel, including on the four other supported blocks of the eight. Carry every compatible solution through the calculation.

At threshold h in [0,1] alert if probability ≥h. A missed entry costs 1−h, false alert costs h and correct decisions cost zero. Give each of the 18 scored marked minutes weight 1/(8 × its block size). Compute baseline loss minus conditional loss across the entire threshold range by splitting at every printed probability, then at linear zero crossings. Report positive, negative and tied widths for all and after dropping each of the four changed blocks (renormalize across the remaining seven). Compare against direct binary losses on each subinterval. Require a positive-width interval of strict gain common to all omissions and labels. Also check h=0.5 and h at jumps separately. No claim on the many unmarked minutes or on refitted annotations.

## Reproduction

[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) (Burslem, Miller and Isojunno) and [S148M](../../SOURCES.md#s148m-norwegian-minute-records) (Isojunno and the Norwegian 3S and earlier field teams) via @Billibonk’s #5279 folds and #5330 block scores. Recover all compatible event labels and compute alert cost differences. Use only derived summaries at d601248fda22a5688f2113385397e3ff55a92059. Check bytes before counting.

- [norway-dive-forecast/folds.txt](../norway-dive-forecast/folds.txt), SHA-256 `cce3050ee611313b846a5f1df0fa350a229b4a44f7fee26de187508772876f41`
- [entry-residual/score_entry.txt](../entry-residual/score_entry.txt), SHA-256 `d3832a27bfee88dd267ed181b3f553e59f467f94e479b7fd101725c10bbe9353`

From the repository root run `python3 -I experiments/entry-thresholds/analysis.py` with Python 3.11 and the standard library. No manual selection.
