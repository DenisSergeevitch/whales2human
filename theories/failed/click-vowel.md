# T-565 · Does another whale's click change the vowel of the tag wearer's next click?

**Verdict: refuted as frozen (exploratory, reused recordings).** Sometimes another whale's
annotated click fell in the gap before the tag wearer's next click, clear of both wearer
clicks by 20 ms. The wearer's next click was then not more likely to change its automated
spectral "vowel" (*a* ↔ *i*) than the wearer's own position in the coda, gap length and
recent label history predicted. The fitted odds ratio was **0.95** (date jackknife
**0.75–1.20**). Rotated wearer trains gave a value at least this large 41.5% of the time
(p 0.415 after a post hoc correction of the rotation's boundary handling; earlier version
0.42), and adding the cue did not improve held-out forecasts (−0.00014 nats per click). The
interval excludes the frozen 1.5 margin, so the reaction explanation is retired on these
tags. The raw difference (10.3% against 7.7% changes) is real in the counts. The wearer's own past-only
features are enough to account for it.

Owner @Takexito · [#565](https://github.com/DenisSergeevitch/whales2human/pull/565) ·
[frozen plan](../../experiments/click-vowel-plan.md) ·
[scorer](../../experiments/click_vowel.py) · [checker](../../experiments/click_vowel_check.py)

## Independent check

A separate agent wrote [`click_vowel_check.py`](../../experiments/click_vowel_check.py) from
the frozen plan alone, without reading the scorer. It has its own CSV reader, exact
times, selection loop, feature code and Newton solver for the **same** penalized logistic
objective and standardization, and the same rotation draws. It reproduced every count
(1,375 codas, 4,567 → 3,784 transitions and the flag removals), β_z −0.0542057921 and the
gain −0.0001362481 to 10 decimals. It also matched every per-date gain, the jackknife
interval, the dominant-date and guard refits, both rotation p values, the audit, the placebo
and the sensitivities. The verdict is the same. All 3,784 retained transitions agree
feature by feature with the scorer's table. This is a second calculation on the same data,
not a replication. The checker lists 19 points where the plan needed a reading. None
changed a number.

**Correction after review (post hoc, both scripts).** A rotated wearer coda whose start stays
before the cluster end can have later clicks past it. The first version then looked up those
windows on the ordinary time line, where nothing follows the cluster end, so they were coded as
having no other click. Both scripts now look these windows up on the cluster circle, so time
past the end continues at the cluster start. This changed 5.1% of rotated feature rows (971 of
18,920 in the first five rotations), and both scripts still agree on every rotated row. The
observed data are untouched. Rotation p_upper / p_lower went from 0.420 / 0.585 to
0.415 / 0.590, and the audit p_upper from 0.345 to 0.335. The verdict is the same. The rule in
the frozen plan is unchanged; `--noncircular` reproduces the earlier version.

## Question and explanations

Beguš and colleagues describe two spectral coda "vowels", *a* and *i*, and changes of
category inside some codas ([S2B](../../SOURCES.md#s2b-click-spectra),
[S58B](../../SOURCES.md#s58b-spectral-labels)). S58B's `codasp.csv` stores the automated
category of **every click** in 1,375 tagged-whale codas, for example `iiaaa`. We asked whether
a label change at click k follows another whale's click heard in the gap before it.

- **Reaction:** an incoming click in (t_{k−1} + 20 ms, t_k − 20 ms] raises the chance that click k
  changes label (β_z > 0).
- **Contamination:** another whale's click on top of the wearer's click distorts its measured
  spectrum. That predicts changes at *coinciding* clicks, not after clicks in the gap.
- **Context:** changes go with busy, overlapping exchanges in general, whatever the timing.

The wearer is the recipient. The callers are annotated non-wearer roles on the same tag, not
identified whales. Each case is one click transition inside a wearer coda. The prediction is
made at the click's emission time, with one inter-click interval as the horizon.

## Data and selection

[S19A](../../SOURCES.md#s19a-retagged-deployment) supplies click times and roles on 23 tag
views. [S58B](../../SOURCES.md#s58b-spectral-labels) supplies the per-click vowel strings,
joined on coda number. [S01](../../SOURCES.md#s01-dominica-dialogues) supplies only the date
of each tag, and sw115b, sw133b and sw134a are asserted to fall in 2016. Click times are exact
integers.

| Step | Count |
| --- | ---: |
| S58B coda strings (all wearer codas) | 1,375 |
| no unique S19A row | 6 |
| unknown end (more than 40 clicks) | 1 |
| string length ≠ click count | 11 |
| cross-view duplicate (flagged target) | 281 |
| retained codas | 1,076 |
| their transitions | 4,567 |
| history touches a flagged row (60 s) | 782 |
| an unstored other click could fall in the gap | 1 |
| **retained transitions** | **3,784** |

**Cross-view duplicates (rule 7).** A wearer row and a row of any role on another tag of the
same date are both flagged when they have the same click count and every gap is within 2 ms.
That flags 457 rows (281 of them wearer rows). The rule removes **281 codas (1,170
transitions)** as targets and a further **347 transitions** whose 60 s history touches a
flagged row. Another 27 other-voice rows share at least two clicks (within 1 ms) with the
wearer's own clicks, so they are possible double annotations. They are flagged too and block
435 more transitions. Flagged rows never count as cues.

## Result

| | Transitions | Label changes | Rate |
| --- | ---: | ---: | ---: |
| click in the gap (z = 1) | 956 | 98 | 10.3% |
| no click in the gap | 2,828 | 217 | 7.7% |

| Model quantity | Value |
| --- | --- |
| β_z, odds ratio | −0.0542, **0.947** |
| date jackknife 95% interval | 0.747–1.201 (approx. power at OR 1.5: 0.92) |
| held-out gain (leave one date out) | −0.00013625 nats per transition; positive on 3 of 7 scored dates |
| rotation p_upper / p_lower (199 within-cluster rotations of the wearer, windows on the cluster circle) | 0.415 / 0.590 (earlier version without the wrap: 0.420 / 0.585) |
| dominant date 2015-03-02 (sw061b, 410 of 956 cue transitions) removed and refitted | OR 1.019 |
| contamination guard (no other click within 20 ms of click k; 3,561 transitions) | OR 0.976 |
| verdict | **refuted** (β_z ≤ 0 and jackknife upper bound 1.20 < 1.5) |

Held-out gain by date (dates with ≥ 10 changes are scored):

| Date | Transitions | Changes | Cue | Gain (nats) |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 332 | 53 | 69 | −0.00044 |
| 2014-04-24 | 112 | 4 | 19 | +0.00014 (not scored) |
| 2014-04-29 | 16 | 4 | 0 | −0.00032 (not scored) |
| 2015-03-02 | 1,332 | 62 | 410 | −0.00004 |
| 2015-03-19 | 292 | 22 | 51 | −0.00066 |
| 2015-03-26 | 786 | 68 | 209 | −0.00022 |
| 2015-03-31 | 258 | 14 | 41 | +0.00011 |
| 2015-04-01 | 40 | 1 | 15 | −0.00180 (not scored) |
| 2015-04-07 | 53 | 0 | 8 | +0.00011 (not scored) |
| 2015-04-10 | 182 | 31 | 31 | +0.00016 |
| 2016-04-12 | 207 | 42 | 77 | +0.00014 |
| 2016-04-24 | 14 | 0 | 4 | −0.00019 (not scored) |
| 2016-05-12 | 88 | 6 | 8 | −0.00006 (not scored) |
| 2016-05-13 | 72 | 8 | 14 | +0.00040 (not scored) |

The scorer also prints change rates per tag. In several tags the raw rate is higher with the
cue, for example sw085a (28/209 against 40/577) and sw061b (24/410 against 38/922). The rates
differ several-fold between tags, and the cue is common exactly where changes are common.

**Rotation null.** Rotations keep the labels, the wearer's own features and the other voices'
clicks, and move only the wearer's codas within each activity cluster. Rotated β_z had a mean
of −0.129 (2.5–97.5%: −0.602 to 0.274), so the model's null is not centred at zero (earlier
version: −0.126, −0.597 to 0.295). Post hoc, relative to that mean the odds ratio is 1.08
(earlier version 1.07).

*Uncertainty of the centred effect (post hoc, corrected after review).* The earlier version
shifted the interval of the uncentred β_z and quoted an upper bound of 1.36 (1.37 after the
circular-window correction). That bound ignored that the rotation mean is estimated from the same
dates, so it was not a valid interval. Both scripts now refit every rotation without each date
(paired leave-date-out jackknife of β_z − rotation mean, 14 dates × 199 rotations). The centred
SE is 0.106 (uncentred β_z: 0.121; rotation mean alone: 0.065). The two move together across
dates, so the paired SE is smaller, and the centred odds ratio is **1.08 (0.88–1.33)**. Its upper
bound is still below 1.5. This centred interval is a post hoc description. The frozen verdict
uses the uncentred interval, 0.75–1.20, and is unchanged.

## Contamination audit and placebo (not used for the verdict)

| | No click in gap | Click in gap |
| --- | ---: | ---: |
| no other click within 20 ms of click k | 204/2,704 (7.5%) | 83/857 (9.7%) |
| other click within 20 ms of click k | 13/124 (10.5%) | 15/99 (15.2%) |

Coinciding clicks went with slightly more label changes: OR_a 1.15, rotation p_upper 0.335 (earlier version 0.345).
That is in the direction the contamination rival predicts, but it is not distinguishable from
chance with 223 coinciding transitions. So this audit neither shows nor excludes a
measurement artifact. Our per-date rates of label changes, broken down by both indicators, are in the
scorer output.

The **future-gap placebo** puts the *next* gap (after click k) into the model. Its odds ratio
was 1.26, while the real cue's odds ratio in the same model was 0.90. Changes went slightly more with
another whale clicking *after* the changed click than before it. This is consistent with the
context explanation (changes and overlap occur in the same busy stretches), not with a
reaction to an earlier click. It was not tested for significance.

Sensitivity: with the cue window ending 100 ms before the click, OR 0.97 (594 cue
transitions). With a 10 ms margin throughout, OR 0.95 (1,008 cue transitions).

**Post hoc absorption check** (after scoring): with no base, the cue's odds ratio is 1.37.
Adding gap length alone leaves 1.20. Adding the wearer's previous coda change rate alone
leaves 1.24, and the previous click's vowel alone 1.25. All base features except gap length
give 0.96, and all except the previous coda's change rate give 1.00. No single feature
explains it. The wearer's own recent label instability and gap length together account for
the raw difference.

## What this does and does not show

On these tags, an incoming click does not forecast a change in the automated vowel of the
wearer's next click beyond the wearer's own recent behavior. The odds ratio of 1.5 or
more that a strong reaction would need lies outside the interval. The rule was frozen before
any cue–outcome association was computed, but the recordings were used in many earlier
tests, so this is a re-analysis, not a replication.

Limits:

- The base includes the change rate of the wearer's previous coda. If overlap changed vowels
  in that coda too, part of a real, persistent effect would be absorbed. The test addresses
  a click-scale reaction, not slow drift.
- Other-voice annotation is partial. An unannotated click in the gap is coded as no cue, which
  dilutes an effect.
- The labels are automated spectral categories recorded on the wearer's own tag. They are not
  observed vocal gestures. A tag hearing a click does not show that the wearer attended to it.
- Transitions are not animals. 43% of the cue transitions come from one tag (sw061b), and
  without it the odds ratio is 1.02.

**Next decisive test:** per-click spectral labels for *non-wearer* codas, or for recordings with
independently localized callers. A reaction could then be checked from both sides. The
coinciding-click audit could also be repeated with enough overlaps to bound contamination of
the published within-coda vowel changes.

## Reproduce

```sh
python3 -I experiments/click_vowel.py --test
python3 -I experiments/click_vowel.py "$D" --rotations 199 --jobs 3 --steps /tmp/click-vowel-steps.csv
python3 -I experiments/click_vowel_check.py "$D" --rotations 199 --workers 3 --steps /tmp/click-vowel-check.csv
```

See [experiments/README.md](../../experiments/README.md#click-vowel-after-an-incoming-click)
for the expected output. The scorer prints every number on this page.
