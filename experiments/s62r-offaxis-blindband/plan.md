# T03 | Can a frequency-dependent loss hide a continuation?

27 December 2026, @antonakulov with OpenAI Codex. Local methods audit for
[call endings](../../theories/current/endings.md#do-marked-calls-end-where-the-clicks-fade).
On the same 2022–23 S62R encounters as [#3258](../s62r-end-level-results.md)
and [#1592](../../theories/current/seven-ceiling.md), with the reused S07 stereo
material of [#3236](../id-bandcopy-impostor.md) for development, test whether
last clicks lose high relative to low frequencies and whether faint compatible
pulses favor the end over both a mirror and foreign pulse intervals, while
checking if the claimed fade sensitivity survives fixed row lengths.

I know the published levels, mirror counts, impostor results and planted
walks, and have developed the instrument on S07. Only file hashes have been
checked here on S62R. This is a frozen reanalysis of spent data, no untouched
biological replication, no stage change. Local draft inventory only. The
retrospective unit is an anonymous marked row on one recorder. No identified
caller, recipient, behavior, transmission time or response forecast. Even a
joint signal could reflect path changes, competing sources, clipping, delayed
copies or editing. A late turn after the last mark can leave no tilt.
Symmetric truncation can leave no excess.

## Inputs and rules common to all parts

Check all S07/ and Remote/ hashes in [stereo-caller-label](../stereo-caller-label.sha256)
and [paired-opening](../paired-opening.sha256) respectively, ignoring unrelated
CSV entries. [S07](../../SOURCES.md#s07-wham-clips) 1204–1422 is one development
pool with overlapping views, mostly linked to sw061b, 2 March 2015, 1390
uncertain ([mapping](../stereo-tail-steering/plan.md)). [S62R](../../SOURCES.md#s62r-remote-codas)
is CETI22-027 and CETI23-037 through 239. No tuning or identity transfer
between sources. No release of sound or annotation rows.

Use normalized PCM, round sample offsets to nearest (even ties), inclusive
windows unless stated, first maximum, zero-phase fourth-order Butterworth
bandpasses (SciPy SOS default padding) separately from raw signal. BB =
2–24 kHz, LF = 2–6, HF = 10–22. Level = 20 log10 absolute BB peak
(minimum 1e-12), searched −2 to +4 ms from center. Tilt = 10 log10 ratio
of sums of squared HF and LF samples over that same time window. Zero
energy abstains. No gain correction. Times are local to the file.

### Low-frequency envelope and interval search

For a template, refine each BB peak to the absolute LF maximum within
±1 ms. Take the Hilbert magnitude of LF from −0.5 through +8 ms around
that LF point, subtract its median and autocorrelate without wrapping,
normalizing by lag zero (flat fails). Find the largest value over 1.8–5 ms
(integer lags inside the limits). Keep lag if value ≥0.08. Require at least
three lags and at least three and half of all anchors or more within ±0.20 ms
of the retained median. Use this median interpulse interval (IPI).

In each search window use SciPy find_peaks of absolute LF, height at least
the larger of nine times the window median absolute LF and the amplitude at
F−24 dB, spacing ≥10 ms (stronger wins). Exclude peaks <5 ms from any
raw sheet mark. Require BB level centered on this LF peak in [F−6, M−6]
dB where M is row median BB level. The IPI test accepts **any** local maximum
(find_peaks on the full nonnegative-lag correlation) in 1.8–5 ms at least
0.06 high and within ±0.20 ms of template. One hit per side per row at most.
This tests compatibility, not attribution.

## Part A | What could this study detect?

Use S07 channel one at 120 kHz. Among absolute BB peaks ≥20 times its
file median and spaced ≥40 ms, take the eight strongest in decreasing order.
Require 10 ms before, over 15 ms after. Correlate left [−120,120) samples
with right [−125,125) at all 11 valid shifts, divided by the product of
the two full window norms. Require maximum ≥0.60. Retain delays within one
sample of the strongest coherent peak's delay. Other delays flag possible
intrusions, equal delays do not prove identity or head movement. Require
four retained peaks. Hold out the strongest as donor and build the IPI
from the rest, using their median level M. Set a synthetic F = M−9.5,
motivated by #3258. Use the quietest (minimum BB maximum, earliest tie)
complete nonoverlapping 250 ms block from sample zero. Scan 10–240 ms
both unchanged and after addition at 125 ms, with no mark mask.

Center the mean-removed donor [−10,+15) ms on its BB peak. Multiply real
FFT coefficients by unity through 6 kHz, linearly falling in amplitude to
−6, −9 or −12 dB at 10 kHz and constant above. Rescale the resulting BB
peak to M minus 7, 10 or 14.5 dB before adding. Require localization within
1 ms and report tilt change against original donor. Proceed if ≥85% in
each cell, ≤5% unchanged-window alerts, median tilt within 0.5 dB of each
roll-off pooled over levels. This gate applies to strong donors on quiet
backgrounds only. During development a latest-in-time donor with only
the strongest IPI (≥0.08) gave 125–126/188, allowing local peaks gave
141–143/188, and the strong donor with local peaks gave 162–164/183.
Keep these failures visible. There is no validated power for arbitrary
terminal clicks, natural head angles, or masked tails.

## Part C | Receiver test after A

Rebuild [#3258](../s62r_end_level.py) in sorted filename and zero-based
sheet-one row order. Use nonblank numeric seconds, discard nonpositive gaps
after rounding to six decimals and later rows of equal count with every
rounded gap <2 ms different from an earlier retained row across files.
Use ≥4 marks, channel mean before filtering. Require each mark to support
the BB search plus 0.5 ms left and 8 ms right. Drop rows with either
endpoint <10 ms from any other raw mark in file excluding self and its
direct duplicates. F = linear fifth percentile of all remaining interior
levels per file, borrowing the group pool below 20 interior clicks,
abstaining if still below 20. Strip letter suffixes, chain same-year numbers
≤5 apart as in [T-1056](../remote_shortage.py). Expect 1,055 rows in 16
groups. These are proxies. Also combine groups touching 157 and 164,
203 through 225, and 232 and 239 respectively for date sensitivity
([partial dates](../remote_shortage_posthoc.py), conservatively binding
uncertain neighbors). No separate split of these dates.

H1 is median final minus first tilt beside median BB change on marked
centers. H2 uses all marks for template. Require nonempty band, both
windows inside file with 10 ms padding, and valid template. Use median raw
interclick gap g. Search [last+0.5g,last+2.5g] and [first−2.5g,first−0.5g]
(round absolute bounds). Record both sides also in the strict gap
[F, M+20 log10(0.5)] inside the search band, counting empty strict bands
separately. For the decoy use the same peaks with the template of another
date block: for eligible row index i (zero based in file order), index
i modulo the number of eligible rows outside its combined block into that
ordered outside list. Freeze decoys for resampling and omissions. Report
paired after minus before, foreign after minus before and their difference.

Transfer check on H2 rows with a valid template excluding the last mark:
repeat the −9 dB planting using the last BB peak as donor at last+g in the
real post window, targeting the midpoint of the broad search band. Use
the same real mark mask, re-filter raw audio from 30 ms before to 30 ms
after the window (trim at file limits), require donor support and full
addition inside that segment, compare localization against the prefix
template within 1 ms before and after. No retuning.

Report pooled, six/seven together and separately, and slowed (last gap
≥1.5 times median preceding gap), per group and each deletion including
221..225. Percentile 95% intervals from 10,000 resamples with replacement
of represented groups, row-weighted statistics, NumPy default_rng(420)
reset per panel and grouping, sorted groups, linear quantiles. Keep
templates and F fixed. Primary pooled, subsets exploratory. H1 practically
flat requires median within ±0.5 dB and interval containing zero inside that
band. Negative signal requires median <−0.5 and upper <0. H2 small requires
absolute excess ≤2 percentage points and interval inside ±5 points. Positive
signal requires >5 points (>10 in subsets), positive lower limits on both
net and decoy-adjusted excess. Reflect signs for reverse signals.
Require both groupings and same direction under every single deletion for
a positive joint signature. Require both flat/small criteria, transfer
≥85% with ≤5% baseline and H2 coverage ≥80% for a negative joint result.
Otherwise inconclusive. Even a positive joint signature cannot establish
a head turn. No multiple-testing claim.

## Part B | Does the original exclusion survive a finite tail?

Use [#3258 review V5](../s62r_end_level_review2.py) at 15% with zero
added drift and 10% with −1, −2 and −3 dB per click. Reproduce its
point experiment, Python Random seeds 3000–3009 per condition. In row
order if last ≥F and uniform <share, continue from last with uniform
pooled signed adjacent interior steps plus drift until first level <F.
Retry up to 1,000 paths of at most 30 steps. Append only pre-crossing
levels, hold F fixed, rebuild interior steps. Report added length and point
exclusions. Also replay the full rule at those shares (seeds 4000–4002,
Python Random bootstrap seeds 0–2).

For fixed lengths use 100 independent simulation seeds 6000–6099 per
condition (NumPy default_rng). Visit a random permutation of rows until
round(share times total rows) successes. For each row choose k uniformly
from 1–3. Anchor at original click immediately before the last k. Skip
anchors below F. Draw a 512 by (k+1) array of uniform indices into the
original signed step pool in row then click order. Use first path with
all k visible levels ≥F and next <F (cumulative sums including drift
added to anchor). Skip failures. Replace k levels, retain hidden only
for validation. Recompute F from changed interiors and count crossings
still valid (all replacements visible and hidden below updated F). No
post-selection on revised F. This conditions on feasible short crossings
and can favor low anchors. Check the complete length histogram. Report
failed quotas, replaced counts and survival. No added clicks.

End E is mean fraction of pooled interior drops (negative signed steps)
≥last−F, setting fraction to one at nonpositive margins. Start E uses
signed steps and first−F. Trend is the share with last plus the smaller
of zero and last−penultimate ≤F. Point exclusion requires E_end and trend
both ≤0.10. Full exclusion additionally requires bootstrap upper and
maximum deleted E_end ≤0.15. Recompute step pools for each deletion and
bootstrap, holding that simulation's floors fixed. Bootstrap 1,000 group
draws as in V5 (975th sorted value, Python Random seed = simulation index,
one sorted-group choice per group per draw). Report deletion-specific
point failures on those same plants. A hit means losing exclusion, not
affirming a fade. Demand ≥90/100 full-rule hits, ≥90/100 point failures
for every deletion, quotas met and ≥90% aggregate crossing survival to
call sensitivity robust for a condition. Compare unchanged data. This
is conditional stress testing, not a population prevalence bound.

Replay from repository root with Python 3.13, NumPy, SciPy, soundfile
and xlrd. Run `python3 -I experiments/s62r-offaxis-blindband/analyze.py dev "$S07"`,
then replace `dev "$S07"` with `remote "$REMOTE"` (flat directory),
then run `recount.py "$REMOTE"` in the same folder independently from
raw inputs. Keep misses and exclusions in local output. Next discriminant
would be synchronized independent bearings and blinded marks on new days.
