# Can one whale's first gap predict the sound of the next voice?

Exploratory plan · @DenisSamilton with OpenAI Codex · 2026-12-20

[Beguš et al.](https://doi.org/10.1098/rspb.2025.2994) distinguish two
spectral categories, *a* and *i*. They report more *i* in 1+1+3 than in
some regular rhythms within a call. Test a different prediction **across
voices**. A long first gap in another source A predicts a higher probability
of *i* in tag wearer B's next recorded coda. B's previous sound and shared
activity may already explain the pattern. Unlike [W03](../discoveries/paired-starts.md)
and [#16](https://github.com/DenisSergeevitch/whales2human/pull/16), predict
a spectral label. [#18](https://github.com/DenisSergeevitch/whales2human/pull/18)
tested movement, [#21](https://github.com/DenisSergeevitch/whales2human/pull/21)
warns about disputed roles and [#2](https://github.com/DenisSergeevitch/whales2human/pull/2)
also used focal metadata.

## Evidence and split

- Use [Assayag et al. timing and roles](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv),
  [manual](https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/codamd.csv)
  and [automated](https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/codasp.csv)
  labels, and [S06 v2](../SOURCES.md#s06-depth-and-posture) pressure and pitch.
  Link unique codaNUM2018 to codanum. Require focal agreement and duration
  within 1 ms. Use the [W02](../discoveries/dive.md) release cutoffs.
- Take one view per development date (106a, 114b, 119a, 061b, 078a, 085a,
  090a). Never use the six spent S01 dates. Reserve **sw103a, 12 April 2016**,
  absent from S01, for one transfer after freezing code. Train on development
  only. It is one more date in published data, not independent replication.
- I saw S01 and movement outputs in #18, other PRs, within-call findings,
  article and archive metadata, class totals, join coverage, timing fields
  and approximate cue counts on development. No linked vowel forecast scored.
  Focal and other mean Focal=1 with Whale=1 and Focal=0 with Whale>1.
  Exclude disputed focal credits on either side of the forecast, screening
  other tags that day for a focal call of the same length with all gaps
  within 2 ms (at least three gaps). This retrospective attribution audit
  cannot certify individual identity, direct paths or hearing.

## One forecast per prior focal call

1. Freeze 320 ms after A starts. Require the second mark by then with gap
   ≥15 ms. **Long** means ≥200 ms. Reject another row's mark within 5 ms
   of either click through the cutoff. No B start from A onset through cutoff.
2. Take the last B start before A, same REC, within 20 s, with a known
   manual a/i label and at least two clicks. Require it finished by A onset.
   Keep the first qualifying A for this B in onset then CSV order, before
   checking follow-up. Count exclusions including sensor coverage separately.
3. Score the first B start strictly after cutoff in the same REC within
   10 s, requiring an undisputed manual label. Never skip an unknown to find
   a later label. Missing follow-up is unknown. No claim about reply rates.
4. Baseline features are B's previous i indicator, duration, first gap and
   age since start at A onset, focal and other onset counts in the preceding
   20 s, and mean depth and pitch in each of two 5 s windows ending 1 s
   before A (floor the 10 Hz index). The second model adds just long vs
   short. Fit linear probability ridge on all scored events from other dates,
   training-only population standardization (drop constants), unpenalized
   intercept, slope penalty 10 in summed squares. Clip probabilities to [0,1].

## Decision

- Primary gain = baseline minus augmented Brier score, average per date then
  equally over scored development dates. Report both errors, long slope,
  every miss and all exclusions. Require ≥40 cases on ≥3 dates, ≥10 of
  each gap class and each outcome overall. Less is inconclusive. With
  support, nonpositive gain rejects the extra predictor here.
- A candidate needs ≥0.005 gain, positive long coefficient in every fold,
  positive gain deleting and refitting without each date, and one-sided
  rotation tail ≤0.05. Rotate long labels independently within 300 s
  tag-time blocks of scored cases, retaining order cyclically, refitting
  both sides of each split, 999 draws including possible identity shifts,
  seed 20261220, add one to count and denominator. Report whole-date sign
  flips descriptively.
- Require positive gain also when rescoring predictions with at least
  250 ms from cutoff to B start, and against the automated a/i outcome
  where unambiguous. Check overlap with A as an annotation risk. No retuning.
  For transfer report every forecast and both scores, require ≥5 cases,
  both outcomes and both gap classes to assess it. A nonpositive transfer
  with support rules out transfer. Otherwise insufficient support or mixed
  guards leave a positive association inconclusive.
- Independently reconstruct opportunities and scores. Replay from the root
  with Python, NumPy and SciPy using `python3 -I experiments/vowel.py "$D" --events`.
  Add `--transfer` to include the reserved date.

## After development, before transfer

The [development replay](https://github.com/DenisSamilton/whales2human/commit/c565bd371f5a833d1b9ace1ab40baa9b0933150c)
gave 0.026433 vs 0.026861 on 104 cases. An independent recount also
noticed 103 manual repeats. Keep the forecast and negative decision fixed.
Describe this ceiling on accuracy. Compare repeating the prior label with
the expected number of matches over **all** cyclic rotations of targets
within each date and, separately, each 300 s block used above. Keep singleton
and uniform groups. Count how many cases can change. This is a descriptive
check of local prevalence, not a significance test, since consecutive
forecasts can share a coda. Report the same diagnostics for transfer. Also
flag each case where the prior label mismatches the outcome or the model's
probability crosses the wrong side of 0.5 (predict i on ties).

## After the manual transfer failed for lack of labels

The [frozen run](https://github.com/DenisSamilton/whales2human/commit/772acc3c9e65f3be9c6eb50ed785f81c596f9efa)
produced no transfer cases. All 47 focal IDs join, but all 47 manual labels
are blank. Retain that missing result. Before inspecting the automatic
classes for this date, plan one **exploratory measurement check** on these
already identified calls. Run the same selection, split, features and models
with automated `autovbycoda` for **both** prior and target on **all** dates,
including training. Abstain on anything other than a or i. Do not impute or
skip ahead. Report class coverage, every transfer forecast, both Brier scores
and the original support rule. Compare development scores to describe how
changing measurement affects the sample. This cannot validate the manual
forecast. No further substitutions if this measurement also lacks support.

## Post-score source audit

Two provenance issues merit checks on the same development rows. First,
sw078a and sw085a share a named wearer in the metadata. Hold them out
together for predictions on either date, scoring dates equally as before.
Second, the annotated click count differs from the length of the spectral
string for eight joined focal IDs across the eight tags. One of these (5092)
is a scored endpoint. Remove affected prior or target rows and refit using
the original date split. Report each check separately for both measurements.
These diagnostics cannot change the primary decision or supply transfer data.
