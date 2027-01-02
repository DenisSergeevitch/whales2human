# S62R endings lose some high-frequency energy, but a hidden continuation remains unresolved

27 December 2026, @antonakulov with OpenAI Codex. T03, Stage 1 Hear.
[Question guide](../../theories/current/endings.md#do-marked-calls-end-where-the-clicks-fade)
and [frozen plan](plan.md), commit `950298890b6e07e3e91fe11e4f3000c246aaebe5`.

**Joint verdict — inconclusive.** Final versus first high/low energy fell
0.55 dB, alongside a 0.53 dB broadband decline. Compatible faint pulses
occurred after 122 of 687 rows and before 127. Even at a known location,
only 361 of 606 simulated endings were recovered on these backgrounds.
A head turn, caller identity and a true stop cannot be inferred. The
separate **finite fade sensitivity check passed** for the four specified
models.

The last-step test (`trend > 0.10`) triggered in every run that lost
exclusion. It was the sole trigger in 97/98 such runs without added drift
and in 100/100, 98/100 and 99/100 at −1, −2 and −3 dB per click,
respectively. Across the four conditions, mean `E_end` ranged from 0.0916
to 0.0939. Only 0–2 runs per 100 crossed the `E_end > 0.10` threshold.
Neither the bootstrap upper bound nor the leave-one-group-out maximum
exceeded 0.15 in any run.

The generator required a crossing below F within four steps. Compared with
#3258 V5, planted rows in each condition had a steeper median last visible
drop and a larger median margin above F at the last visible click. The
first favors the trend test, while the second makes an ordinary drop less
likely to cross F. The comparison also changes row selection and floor
estimation, so it cannot isolate the effect of the step limit.

## Inputs, prior use and limits

This is a new measurement on previously examined recordings. No new
encounters were reserved. The analyst knew the published results of
[#3258](../s62r-end-level-results.md), [#1592](../../theories/current/seven-ceiling.md)
and [#3236](../id-bandcopy-impostor.md). Development ended before remote
scoring. The first commit contains only the plan. The scorer, independent
recount and report follow together. The local open-draft snapshot could
miss concurrent work. No discovery or progress change is proposed.

- [S07](../../SOURCES.md#s07-wham-clips), DSWP audio, Paradise et al.,
  WhAM (2025), revision `a2e5d6dd02fc60343e1288c33314e14e8b7aa5be`,
  CC BY 4.0. All 219 stereo clips 1204–1422 verified against the
  [S07 entries](../stereo-caller-label.sha256). One reused development
  pool with overlapping excerpts, mostly linked to 2 March 2015, clip
  1390 uncertain. These counts measure detector behavior on clips.
- [S62R](../../SOURCES.md#s62r-remote-codas), Project CETI, Dominica
  Sperm Whale Project and University of Haifa annotation team, shared
  through Gubnitsky and Diamant (2024). All 33 WAVs and 33 first-sheet
  XLS inputs verified against the [Remote entries](../paired-opening.sha256).
  No separate license identified, link only. The unrelated S19A CSVs
  in the manifests are unused. No recordings or annotation rows included.
  Recordings cover July 2022 and February–March 2023. Channel means are
  used at 96 kHz. Multiple tracks give no independent bearings here.

## A. What could this study detect?

From 1,732 coherent S07 peaks, 1,487 were within one sample of the
strongest coherent peak's interchannel delay. The other 245 could include
other sources or propagation paths. Six clips lacked four delay-compatible
peaks. Another 30 failed the other-click IPI template, leaving 183/219.
A similar delay is insufficient to separate two nearby whales. There is
no measured beam angle. The roll-offs are synthetic spectral perturbations.

Each cell is localizations within 1 ms out of 183, using one held strongest
donor in the quietest 250 ms block per clip. M is median anchor level.
F was set to M minus 9.5 dB on development data only.

| HF loss | M minus 7 | M minus 10 | M minus 14.5 | Measured median tilt shift over 549 additions |
|---|---:|---:|---:|---:|
| 6 dB | 164 | 163 | 162 | −5.94 dB |
| 9 dB | 164 | 164 | 162 | −8.89 dB |
| 12 dB | 164 | 164 | 162 | −11.83 dB |

The weakest cell reached 88.5%. Unchanged windows produced 0/183 alerts.
This passed the frozen conditional gate, with gains chosen on S07.
The earlier latest-in-time donor gave 125–126/188 using the strongest
IPI peak, then 141–143/188 using local peaks. Both failed. Choosing a
strong donor changes the target and template population. Neither quiet
windows nor delay agreement validates specificity under natural masking.
[#3236](../id-bandnull-impostor.md) found recovery even for substitutes.

## C. Frozen remote measurements

Of 1,184 rows, 85 later matching gap patterns were removed (including
two cross-encounter matches retained as exclusions for comparability).
No bad order, two short rows, zero unsupported mark windows, 36 crowded
endpoints and six rows without a floor (CETI23-131) leave 1,055 rows
in 32 files and 16 groups. Counts at lengths 4, 5, 6, 7, 9, 10 were
146, 652, 105, 148, 3, 1 (5,547 marked clicks). F is an empirical fifth percentile of marked
interiors, not an observed annotation threshold. Slowed means a last
gap at least 1.5 times the earlier median. These are W01-like rows,
not a W01 forecast.

### H1. Final minus first

Tilt is 10 log10 of energy at 10–22 kHz divided by energy at 2–6 kHz.
Broadband is peak level at 2–24 kHz. Each difference uses the same
nominal −2 to +4 ms mark windows. Values in dB, median differences
and percentile 95% intervals over represented encounter groups.

| Panel | Rows | Tilt [95%] | Broadband [95%] | Tilt range omitting one group |
|---|---:|---:|---:|---:|
| All | 1,055 | −0.554 [−0.95, −0.26] | −0.531 [−0.81, −0.41] | −0.65 to −0.47 |
| Six or seven | 253 | −0.046 [−1.32, +0.64] | −0.53 [−1.50, −0.33] | −0.41 to +0.35 |
| Six | 105 | −0.64 [−2.04, +0.59] | −0.39 [−1.52, −0.06] | −0.76 to −0.59 |
| Seven | 148 | +0.40 [−1.03, +0.84] | −0.54 [−1.86, −0.25] | −0.09 to +0.68 |
| Slowed | 64 | −0.63 [−2.57, +0.35] | −0.24 [−1.26, +0.27] | −1.35 to −0.44 |

The pooled H1 negative criterion passed. Tilt declined in 12/16 group
medians, broadband in 14/16. One omission moves tilt inside 0.5 dB.
The tilt CI excludes zero but includes effects smaller than 0.5 dB.
Independent changes in emitted spectrum, path or recording conditions
remain possible. The two dB measures do not estimate a head angle.

### H2. Matched windows

At 0.5–2.5 median gaps on either side we searched for unmarked LF peaks
with compatible envelope pulse intervals. BB levels had to lie from
F minus 6 through M minus 6 dB. In order, 50 rows had empty bands,
one lacked paired coverage, 317 lacked a stable template. The remaining
687/1,055 (65.1%) contributed both sides. A hit indicates at least one
compatible candidate. A foreign template comes from outside the combined
date block. Each pair below is after / before, with the same eligible
denominator. Net and adjusted net are percentage points. The latter
subtracts the foreign net.

| Panel | Eligible | Own | Foreign | Net [95%] | Adjusted [95%] | Net range omitting one group |
|---|---:|---:|---:|---:|---:|---:|
| All | 687 | 122/127 | 79/98 | −0.73 [−4.25, +2.06] | +2.04 [−2.58, +3.60] | −1.19 to −0.30 |
| Six or seven | 172 | 32/32 | 18/19 | 0 [−8.25, +4.82] | +0.58 [−13.51, +5.34] | −2.41 to +1.20 |
| Six | 70 | 6/10 | 7/6 | −5.71 [−15.87, +10.00] | −7.14 [−22.95, +1.59] | −9.09 to −2.33 |
| Seven | 102 | 26/22 | 11/13 | +3.92 [−11.54, +8.28] | +5.88 [−11.63, +10.31] | −2.50 to +5.10 |
| Slowed | 38 | 4/5 | 1/5 | −2.63 [−7.41, +14.29] | +7.89 [0, +10.39] | −5.41 to 0 |

There were 80 after-only, 85 before-only, 42 both and 480 neither.
The foreign net was −19/687 (−2.77 points, 95% −4.48 to +2.01).
The pooled raw contrast met the small-excess criterion. No panel met
the joint positive rule. Cluster intervals condition on observed floors,
templates and foreign assignments. A shared pulse interval or a delayed
copy can pass and cut starts can mask cut ends.

**The narrower historical gap matters.** M plus 20 log10(0.5) exceeded
F in 737/1,055 rows, median signed width 3.473 dB over all rows. Among
687 paired tests, 500 had a nonempty strict gap and 187 could not
contribute a strict hit. Restricting the same candidates to this gap
gave 70 after and 55 before (+15/687, +2.18 points, 95% −2.62 to +4.39).
Counting just the 500 opportunities gives +3.00 points descriptively.
Six/seven had 23/15 (123 nonempty of 172), slowed 4/0 (25 of 38).
CETI23-037:12 matched only after, CETI23-203c:7 only before, neither
with a foreign match. These are zero-based examples, not source labels.

**Transfer failed.** Of 687 eligible rows, 606 allowed the prefix-only
template and injection test. A −9 dB HF roll-off of the last marked
pulse at the band midpoint was located in 361/606 (59.6%), against
2/606 at that location without addition. There were 360 gains, one
loss, one persistent hit and 244 misses in both. Six/seven yielded
85/161 against 1/161 (six 40/62 against 0, seven 45/99 against 1).
Slowed gave 17/36 against 0. Coverage and transfer miss the required
80% and 85%. Natural background, eligibility and donor strength differ
from A. This experiment does not isolate which caused the shortfall.

### Dependence and influence

Each interval uses 10,000 cluster draws. Combining uncertain same-day
neighbors as [planned](plan.md) leaves 12 blocks. Pooled tilt CI is
[−0.91, −0.25] dB, H2 net [−4.11, +2.97] and adjusted [−2.68, +3.23]
points. Strict-gap net spans [−1.01, +5.67]. For six/seven the strict
secondary interval becomes positive [+1.41, +9.80], versus [−5.16,
+8.43] with original groups. This sensitivity, multiple slices and the
weak transfer preclude a truncation claim.

Each line below gives group counts and medians, then pooled estimates
after dropping that group. B0 is the number of 100 finite driftless
plants failing point exclusion after that deletion. All three drifting
conditions gave 100/100 under every deletion.

| Group | Rows | Tilt | BB | Paired | Own | Foreign | Omit tilt | Omit net (points) | B0 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CETI22-027 | 89 | -0.66 | -0.80 | 37 | 1/0 | 1/1 | -0.53 | -0.92 | 97 |
| CETI23-037..038 | 85 | -0.88 | -0.69 | 46 | 9/9 | 3/3 | -0.47 | -0.78 | 96 |
| CETI23-070 | 7 | -1.89 | -1.04 | 6 | 0/0 | 0/0 | -0.54 | -0.73 | 98 |
| CETI23-086 | 7 | +0.33 | +0.91 | 6 | 1/1 | 1/1 | -0.56 | -0.73 | 98 |
| CETI23-093 | 16 | -2.89 | -1.41 | 16 | 1/2 | 0/2 | -0.51 | -0.60 | 99 |
| CETI23-104..109 | 33 | -1.12 | -0.77 | 16 | 3/0 | 2/1 | -0.55 | -1.19 | 96 |
| CETI23-116 | 8 | +1.57 | +0.54 | 2 | 0/0 | 0/0 | -0.56 | -0.73 | 98 |
| CETI23-157 | 17 | -1.92 | -0.64 | 13 | 3/0 | 4/0 | -0.52 | -1.19 | 98 |
| CETI23-163..164 | 40 | +1.17 | -0.36 | 27 | 0/2 | 0/2 | -0.59 | -0.45 | 98 |
| CETI23-181..184 | 17 | +0.78 | -1.07 | 14 | 2/1 | 2/0 | -0.56 | -0.89 | 92 |
| CETI23-190..192 | 20 | -0.004 | -0.88 | 10 | 2/5 | 2/4 | -0.56 | -0.30 | 98 |
| CETI23-203..205 | 169 | -0.41 | -0.50 | 105 | 11/11 | 10/13 | -0.61 | -0.86 | 97 |
| CETI23-213 | 33 | -2.22 | -0.27 | 28 | 6/9 | 3/4 | -0.52 | -0.30 | 97 |
| CETI23-221..225 | 472 | -0.41 | -0.34 | 325 | 83/84 | 51/66 | -0.65 | -1.10 | 96 |
| CETI23-232 | 10 | -1.41 | -2.85 | 9 | 0/0 | 0/0 | -0.55 | -0.74 | 96 |
| CETI23-239 | 32 | -1.43 | -0.95 | 27 | 0/3 | 0/1 | -0.53 | -0.30 | 98 |

Removing CETI23-221..225 leaves 583 rows, broadband −0.70 dB, 39/362
after versus 43/362 before, foreign 28 versus 32, strict 20 versus 17
and transfer 194/310 versus 1/310. Six/seven remaining had 6 versus
8 of 83, slowed 1 versus 1 of 21. The largest group alone contributes
83/122 after matches and 84/127 before matches.

## B. Does preserving recorded length break fade sensitivity?

The unchanged score is E_end = 0.07594, E_start = 0.06303 on 2,382
interior steps, trend 82/1,055 = 0.07773. E_end averages the fraction
of interior drops that would cross F. Trend asks if one repetition of
the last downward step would suffice. The original exclusion holds
(1,000-draw upper 0.09018, deletion E_end 0.07405–0.08061).

**Replay of [review V5](../s62r_end_level_review2.py).** At the target
shares all four walks broke exclusion in 10/10 point and 3/3 full runs
per condition. Counts of long rows below pool the ten point runs.
Drift is added dB per click. A zero drift still samples empirical steps.

| Share | Drift | Mean E_end | Mean trend | Median added | Over 10 / successful plants |
|---|---:|---:|---:|---:|---:|
| 15% | 0 | 0.1036 | 0.1186 | 15 | 1,291/1,546 |
| 10% | −1 | 0.1071 | 0.1278 | 8 | 682/1,035 |
| 10% | −2 | 0.1057 | 0.1394 | 4 | 392/1,042 |
| 10% | −3 | 0.0998 | 0.1400 | 3 | 193/992 |

**Finite alternative.** Replace the last one to three visible levels
and simulate the next hidden click, preserving earlier levels, count and
timing. Recompute every floor and step distribution. The original used
Bernoulli selection among ends at or above F. This alternative enforces
rounded quotas among feasible anchors, so several assumptions change
together. In every one of 400 runs the complete length histogram was
unchanged, maximum 10. No failed quotas. Survival counts require every
replaced level to remain visible and the hidden click still below the
updated threshold. Failed crossings remain in the simulation.

| Share | Drift | Survived / planted | Mean E_end | Mean trend | E_end >0.10 | Trend >0.10 | Lost full exclusion | Point hits after any one deletion |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 15% | 0 | 15,390/15,800 | 0.0919 | 0.1125 | 1/100 | 98/100 | 98/100 | 92–99/100 |
| 10% | −1 | 10,380/10,600 | 0.0916 | 0.1180 | 0/100 | 100/100 | 100/100 | 100/100 |
| 10% | −2 | 10,437/10,600 | 0.0937 | 0.1319 | 2/100 | 100/100 | 100/100 | 100/100 |
| 10% | −3 | 10,447/10,600 | 0.0939 | 0.1400 | 1/100 | 100/100 | 100/100 | 100/100 |

Driftless seeds 6045 and 6078 retained exclusion (E_end 0.0871 and
0.0859, trend 0.0948 and 0.0986). All four conditions met the planned
robustness thresholds. The effect is specific to the simulated crossing
rule. Conditioning on a crossing within four steps favors feasible
anchors and terminal declines. A threshold crossing hidden behind an
unchanged final mark could evade the trend criterion entirely. Losing
exclusion does not mean meeting the original support criterion. These
rates describe repeated injections into one fixed sample, without a
population false-positive estimate. They do not bound prevalence or
settle the 64 slowed endings.

## Replay and verification

Use Python 3.13.15, NumPy 2.5.5, SciPy 1.18.1, soundfile 0.14.0 and
xlrd 2.0.2. Set S07 and REMOTE to the flat source directories above and
OUT to a private output directory outside the repository. From the root
run the following commands.

```sh
X=experiments/s62r-offaxis-blindband
python3 -I "$X/analyze.py" dev "$S07" > "$OUT/dev.log"
python3 -I "$X/analyze.py" latest-single "$S07" > "$OUT/first.log"
python3 -I "$X/analyze.py" latest-multi "$S07" > "$OUT/second.log"
python3 -I "$X/analyze.py" remote "$REMOTE" > "$OUT/main.log"
python3 -I "$X/recount.py" "$REMOTE" > "$OUT/check.log"
```

The two latest-donor commands reproduce the failed development variants.
Run remote only after checking the dev gate. Local output includes miss
locators, row exclusions and one line per scored row. Row flags give
own, foreign and strict pairs in after/before order, followed by baseline
and injected localization. JSON lines contain all five panels, deletions,
group tables, base, 52 original walks and 400 finite runs. Simulation
index zero is seed 6000 for the finite series. Deletion vectors follow
the table order above.

[Analysis](analyze.py) uses the prior row/level reader and original
walk, then counts row/drop pairs by group. [Recount](recount.py)
independently checks hashes, parses XLS, reads PCM via SciPy, constructs
groups and floors, uses direct LF autocorrelation, an independent
spectral addition, separate bootstrap and simulations, and counts
margins crossed by each drop. It imports no project modules and sees
no analysis output. SciPy skips non-audio WAV metadata. The same
analyst wrote both programs. Comparison after both runs matched all
1,055 row decisions exactly and all 554 named records recursively to
absolute tolerance 1e-10. S07 was rerun with the development program
only. No remote thresholds changed. This checks computation on the
same inputs. Independent validation needs new recordings, independently
localized sources, angle or orientation measurements and blind marks
under realistic competing sound.
