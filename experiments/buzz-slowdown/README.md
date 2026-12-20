# T-402 | Reproduce the two-whale slowdown test

[Verdict and examples](../../theories/failed/buzz-slowdown.md) ·
[First plan](plan.md) · [Decision record](decisions.md) ·
[Parent comparison](../../theories/current/buzz-ends.md)

## Run from the repository root

Use a fresh directory outside the checkout. The commands below use a
POSIX shell. Python 3.13.13 and the versions below were used in the
analysis. Keep assertions enabled. Use [the original sources](../../SOURCES.md#s402p-buzz-ending-comparisons)
under their own terms. All six downloads are checked by SHA-256.
No manual selection or original R or MATLAB code is required.

```sh
set -eu
D=$(mktemp -d)
python3.13 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -I -m pip install numpy==2.4.6 scipy==1.17.1 pandas==3.1.2 rdata==1.1.0 xarray==2026.12.0 pypdf==6.10.1
F=https://public-pages-files-2025.frontiersin.org/articles/417124/file
curl -fLsS --retry 2 "$F/Data_Sheet_1.ZIP/417124_supplementary-materials_datasheets_1_zip/1" -o "$D/sheet.zip"
curl -fLsS --retry 2 "$F/data_sheet_2.zip/417124_supplementary-materials_datasheets_2_zip/1" -o "$D/oldclicks.zip"
curl -fLsS --retry 2 "$F/data_sheet_3.zip/417124_supplementary-materials_datasheets_3_zip/1" -o "$D/clicks.zip"
curl -fLsS --retry 2 https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/mtab.Rd"
curl -fLsS --retry 2 https://raw.githubusercontent.com/Saana-I/MaskingIndicators/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv -o "$D/trains.csv"
curl -fLsS --retry 2 https://publications.tno.nl/publication/34627071/pohdo8/TNO-2018-R10958.pdf -o "$D/S101T.pdf"

E=experiments/buzz-slowdown
"$P" -I "$E/test_prefix.py"
"$P" -I "$E/score.py" "$D" --dev --rows > "$D/dev.txt"
"$P" -I "$E/check.py" "$D" "$D/dev.txt" --dev
"$P" -I "$E/score.py" "$D" --rows > "$D/frozen.txt"
grep -v '^case ' "$D/frozen.txt"
"$P" -I "$E/check.py" "$D" "$D/frozen.txt"
"$P" -I "$E/phase.py" "$D/sheet.zip" --all --clicks "$D"
"$P" -I "$E/timing.py" "$D" "$D/frozen.txt"
"$P" -I "$E/challenge.py" "$D" "$D/frozen.txt"
```

[score.py](score.py) needs the first four inputs. [check.py](check.py)
rebuilds the cases forward from A using separate readers, minute-derived
clocks, penalized score equations and augmented least squares. Expect
221, 82 and 125 verified rows, maximum absolute difference below
`1e-7` (observed below `6e-13`). [test_prefix.py](test_prefix.py) uses
invented boundary, censoring, eligibility, timing and history cases.

### Inspect every miss

A `case` line gives B and A keys in the first column of `btab`, lag in
ms, B and A detection counts, outcome, B and A slowdown, predicted A
slowdown, probabilities for B alone, context without B slowdown, full
context and full context plus A slowdown, then log loss saved. Show
all 90 worse test updates, then all 43 wrong yes/no decisions at 0.5.

```sh
awk '$1=="case" && $2 ~ /^sw17/ && $15 < 0' "$D/frozen.txt"
awk '$1=="case" && $2 ~ /^sw17/ && $7 != ($14 >= .5)' "$D/frozen.txt"
```

No 0.5 classification changed. Context and update had 4 false alarms
and 11 missed ends on July 1, 25 and 3 on July 5. This threshold is
descriptive. The score uses each probability.

## Construct one forecast per B buzz

Use all assigned [S101B](../../SOURCES.md#s101b-buzz-tables) marks,
including unclassified ones, and [S243C](../../SOURCES.md#s243c-individual-buzz-clicks)
detections. The field teams identified different tag wearers. A and B
are roles within a deployment. We rely on the authors' acoustic audits
and automated detections. No overlapping same-tag marks, repeated keys
or unordered detection times on these tags. We cannot resolve echoes,
other sources or detector errors from these tables. Hearing is unknown.

Use the [T-119 recording origins](../../theories/failed/buzz-peaks.md#which-buzzes-were-actually-in-the-past),
verified on every [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
minute. Follow [T-246](../buzz_ends.py) for joint windows. Times in UTC
span midnight. The 2005 cutoff uses the corrected 199b origin plus
13.5 hours from [S95T](../../SOURCES.md#s95t-norway-deployment-clocks).
Use later attachment to earlier detachment for 2017
([S101T](../../SOURCES.md#s101t-paired-tag-times), Table 3.7).

| Group | Tags | Joint window | Use |
| --- | --- | --- | --- |
| 199 | sw05_199a/b/c | July 18–19, 2005, 14:57:12–02:13:15 | Fit only |
| 182 | sw17_182a/b | July 1–2, 2017, 17:17:16–06:00:52 | Test |
| 186 | sw17_186a/b | July 5–6, 2017, 23:08:53–11:46:32 | Test |

1. Round starts and durations to ms. Require B onset through age 10 s
   inside the joint window. B must last **more than five seconds**.
   Score 1 if it ends by ten. Every scored B has an audited end.
   These are retrospective risk sets. The audit can use a subsequent
   pause or click spacing to place an endpoint. This is conditional on
   that marking process and cannot demonstrate a live end detector.
2. Select the most recent A on a different tag lasting over five seconds
   with onset inside coverage and age five reached 60–600 s before B
   onset. Abstain on ties or unusable histories. Never replace a failed
   selection. Multiple uses of an A stay together in the controls.
3. For each whale use detections in [0,5) s from its own onset. Round
   elapsed times to ns for arithmetic only. Keep consecutive gaps of
   2–200 ms with both clicks in [1,3) or both in [3,5). Require five
   gaps per interval and a last detection at or after 4.75 s. Take
   `x = log2(late median gap / early median gap)`, clipped to [−1,1].
4. Each history has first depth at the last minute boundary at or
   before onset, two preceding minute-to-minute depth changes, age of
   that boundary, mean pitch, stroke rate and regular and buzz fractions
   in the last complete minute, number of buzz starts over the last two,
   log(1 + prefix detections), log pooled median accepted gap in ms and
   seconds since last detection at age five. B alone adds B's x. Full
   context adds A's history, absolute depth difference, log lag and log
   A duration censored at B onset minus 60 s (times in seconds). Also
   refit context omitting only B's x. Movement may miss a recent turn.
5. Standardize by training means and population deviations. Fit ridge
   logistic models with summed loss plus 5 times squared coefficient
   norm, intercept exempt. Regress A's x on full context by ridge
   (penalty 10 in normal equations) and clip the prediction q to [−1,1].
   Add `ln(1.5) × (A's x − q)` to the context log odds. Fit once per
   model using equal training cases. Evaluate mean negative natural
   log probability with equal B wearers, then equal deployments.

### Coverage

Input counts before selection. Count detections and within-window gaps
in the first five seconds of every buzz lasting longer than five seconds.
Parentheses give clipped detections or gaps outside 2–200 ms, respectively.

| Group | Marks | Over 5 s | Detections (clipped) | Gaps (rejected) | Usable prefixes |
| --- | ---: | ---: | ---: | ---: | ---: |
| 199 | 586 | 483 | 65,033 (8) | 58,479 (30) | 437 |
| 182 | 230 | 225 | 41,773 (0) | 36,008 (11) | 205 |
| 186 | 466 | 388 | 47,475 (0) | 40,438 (171) | 343 |

First exclusion only. Triples give few gaps / stale last click /
missing movement. No ties. Missing A means no qualifying annotation.

| Group | Outside incl. horizon | Ended by 5 | B invalid | No A | A invalid | Ended / scored | Distinct A |
| --- | ---: | ---: | --- | ---: | --- | ---: | ---: |
| 199 | 107 | 98 | 3 / 1 / 15 | 132 | 1 / 1 / 7 | 155 / 221 | 109 |
| 182 | 64 | 5 | 10 / 4 / 1 | 60 | 2 / 2 / 0 | 12 / 82 | 43 |
| 186 | 63 | 75 | 22 / 8 / 0 | 154 | 11 / 8 / 0 | 82 / 125 | 58 |

One A supports up to 13, 6 and 11 predictions respectively. The number
of marks used as both A and B is 88, 24 and 37. There are just
**two test deployments**, both previously studied. Treating clicks or
forecasts as independent trials would understate uncertainty.

## Results and checks

Both pairs cleared the prespecified minimum of two recipients, 20
decisions, three of each outcome, eight distinct A marks and both
signs of A's x. A tie or loss on either retires the rule. A lead
would also require 1% improvement over context, beating B alone,
survival after single-donor deletions and ±1 s shifts, and beating
95% of rotations. Other outcomes were inconclusive. The primary loss
on 182 settles this. See the [failure report](../../theories/failed/buzz-slowdown.md).

| Group | B alone | Omit B's x from context | Context | Add A's x | Saved | Slope of saving at 0 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 in sample | .255478 | .244007 | .242612 | .243093 | −.000480 | −.000724 |
| 182 | .477520 | .487929 | .494935 | .497617 | −.002681 | −.004941 |
| 186 | .576171 | .421166 | .547722 | .529249 | +.018473 | +.049245 |

The slope is the weighted mean of `(y − p_context) × (x_A − q)`.
The second derivative is the negative weighted mean of
`p × (1 − p) × (x_A − q)²` at the chosen weight. This explains why
no positive multiplier can rescue 182 with the other inputs fixed.

| Recipient | Ended / scored | Saved | Slowing / distinct A | Loss saved using that caller's mean x |
| --- | ---: | ---: | ---: | ---: |
| 182a | 6 / 44 | +.002704 | 1 / 22 | +.008568 |
| 182b | 6 / 38 | −.008066 | 1 / 21 | +.008717 |
| 186a | 9 / 49 | +.017392 | 5 / 33 | +.009445 |
| 186b | 73 / 76 | +.019553 | 13 / 25 | +.014101 |

The last column substitutes one mean x per caller, counting each
selected A mark once. That mean uses the whole deployment in hindsight.
Context and q still describe the particular A buzz paired with B.

| Change, same trained models | 182 saved | 186 saved |
| --- | ---: | ---: |
| Drop each A as donor, including all its uses | −.004315 to +.000230 | +.014993 to +.019905 |
| Drop each UTC decision hour (9 and 13 hours) | −.004083 to −.000770 | +.015166 to +.020555 |
| Shift tag a in both roles −1 / +1 s and reselect | −.002681 / −.002788 (82 each) | +.018639 / +.018706 (124 each) |
| First B per A | −.003513 (43) | +.012857 (58) |
| B already slowing | +.012136 (7) | +.025039 (34) |
| B steady or faster | −.003836 (75) | +.014427 (91) |
| B horizon ends before first no-sonar approach | −.003604 (53) | +.003617 (48) |
| Drop conflicting labels, session overlaps and stale outcomes | −.002302 (79) | +.015223 (98) |

Rotate x among unique selected A marks in time order within caller
and deployment, independently for each direction. Keep B, context, q
and every repeated use fixed. In 1,999 seeded shifts, 1,962 and 147
matched or beat the respective savings. Combined, 1,210/1,999 reached
+.007896. The middle 95% ran from +.001670 to +.016626. Exact enumeration
including identity after scoring gave 453/462, 71/825 and 233,253/381,150
combined (mean +.009071). Shifts preserve the caller and sequence around
a circle but can mix pursuit stages and break correlations with context.
The spread describes the timing controls only.

How demanding is 1%? If the updated probabilities were exactly right,
the expected savings would be only 0.125% and 0.328% of expected context
loss. In 10,000 simulated outcomes per deployment, 1,240 and 2,595 met
the 1% bar with independent uniform draws, 2,556 and 4,294 using one draw
per donor. This is a sensitivity illustration under assumed calibration.

### Conflicting labels and coverage

The study's baseline analysis filtered exposures. Our selection uses
all assigned rows. [S101T Table 3.8](../../SOURCES.md#s101t-paired-tag-times)
places 3 and 13 cases across active sessions, 0 and 8 across control
approaches. Check overlap of A's first five or B's first ten seconds
with a listed run. This does not isolate actual received exposure.
All scored test onsets matched [S299R](../../SOURCES.md#s299r-regular-search-trains)
by tag and elapsed start. Durations differed for three selected marks
used in ten forecasts, all on 186. Each contained a second S299R start.
Only `186b_47` (18.9 → 6.6 s) changed the B outcome. `186a_72` and
`186a_90` remained over ten seconds. These are alternative segmentations
of the same recordings.

No B detections from age five to marked end for `199c_32`, `199c_55`,
`186b_100`, `186b_109` and `186b_231`. Removing the last three,
conflicts and session overlaps together gives the final row above.
As a separate sensitivity, using B's last detection inside the marked
interval as its endpoint on eligible test rows changes one outcome
(`186a_57`, 10.2 → 9.766 s). The signs of both savings survive.
Gaps in detection cannot establish silence.

## Could the sound arrive?

[timing.py](timing.py) runs the [T-246 code](../buzz_ends.py) at the
published clocks. To see the parent rows and matches directly run
`"$P" -I experiments/buzz_ends.py "$D/sheet.zip" --rows`. Expect 45,
12 and 34 decisions including 19, 2 and 10 positive cues. The 30, 3
and 15 matched comparisons include 5, 0 and 1 discordant pairs.

**Position checks.** Use S299R retrospectively. Among 2,930 trains on
the four 2017 tags, remove 43 empty records (zero ms, zero clicks), 11
repeats with identical timing and position fields and 152 with missing
fixes. Check UTC against elapsed starts at printed second precision.
Compare all 2,724 remaining positions with attachment and neighboring
points using the movement allowances below. Use the 694 buzz positions
for start matches. The [study](../../SOURCES.md#s299r-regular-search-trains)
describes track modeling with position fixes and interpolation where
needed. We treat these as train-start estimates. Later fixes can inform
them. No positions enter selection, prediction or fitting.

Of 1,282 marks on these seven tags, 1,220 starts fell within S148M
minutes with counts. All fit those counts. The nearest minute boundary within 30 s
had coordinates for 87 and 270 S299R buzzes on 182b and 186b, maximum
horizontal differences 310 and 669 m. Neither 182a nor 186a nor any
2005 tag supplied this comparison. The archives can share tracking inputs.
This checks consistency only. It cannot certify subsecond alignment
or bound position errors.

**Assumptions.** Use a straight chord between start positions at
initial depth on a sphere of radius 6,371 km, nominally at 1,500 m/s.
For a generous test subtract 1 km per endpoint and allow 10 m/s
motion for each elapsed time since its corresponding mark started,
plus two extra seconds of motion at each end. Give sound 1,600 m/s
and an extra two seconds of lead. We chose these allowances as a stress
test. Actual errors are unknown. The new cue had 65 s or more to reach the
decision, with nominal travel of 3.56–41.43 s and 27.19–45.34 s on
the two test pairs. All 221 training paths are unresolved.

**Earlier forecast.** T-246 requires A active at t−5 and ended by
t−2. Of 12 positive decisions in 2017, none allowed A's marked end
or last detected click to reach B by t, even with those allowances.
Minimum stressed shortfalls at t for last detections were 5.64 and
37.70 km by deployment. At the two hits even the onset fell short
by 18.92 and 11.54 km at B's marked end. [challenge.py](challenge.py)
works forward from A ends, joins by exact decimal elapsed starts and
uses a haversine computation of chord length. Both hits have the same
durations in the two releases. One non-hit involves disputed `186a_90`.

Could a different clock help? Try all opposite-tag A and B marks
with B over five seconds, even outside joint coverage. Hold positions
tied to the marks. A T-246 hit gives less than ten seconds between
ends. First allow ten plus A's last-detection-to-end time, the stress
allowances above and full movement throughout both marks. Even this
loose check excludes many combinations. For the ±60 s check pick the
one B age on the five-second grid with B ending in (t,t+5]. Solve
`t−5−A_end < shift ≤ min(t−2−A_end, t−5−A_start)` separately for each
pair. Test the earliest possible A against B's marked end. Two
implementations agree. No positions or A detections were missing
within this range.

| Day | All combinations | Unknown | Not ruled out at onset / last detection / marked end under loose check | Last detection possible / candidates within ±60 s |
| --- | ---: | ---: | --- | ---: |
| 182 | 24,552 | 453 | 16,100 / 4,307 / 4,247 | 11 / 39 |
| 186 | 86,354 | 2,585 | 25,972 / 414 / 331 | 0 / 143 |

These combinations include hypothetical matches. They are neither
independent encounters nor estimates of clock accuracy.

## Why avoid published half-second bins?

[phase.py](phase.py) joins the first bin in `ltab` to the `btab` start.
Across 28 tags there were 3,715 assigned marks and 99,579 empty rows.
At ms precision 637 marks had no first bin, 6 had ambiguous ones and
32 lacked a following full bin in the allowed window. The initial
rule `first width = 10 + duration mod 500` in ms agreed for 533/533
training, 1,925/1,933 other and 574/574 test marks. It failed in eight
cases. On those 21 other tags at age 9.9 s, using a 10 ms first bin
as a sign of ending by ten caught just 4/8 with 133 false alarms
versus 0/8 with 123 after rotation.

Without rounding or requiring a following full bin, **duration +
.010 s − first width** was within one microsecond of a multiple
of .5 s for all 3,072 unique exact matches. Assigning the next width
cyclically within tag gave 438 matches. The [revised check](decisions.md)
was set before testing on 2017 (575/575 vs 119). At age 9.9 s on
tenth-grid durations in those test tags, 3/3 hits with 46 false
alarms vs 0/3 with 50 rotated. This uses hindsight.

The schedule affects measurements. On the seven paired tags the
first full bin count differed from the fixed [0,.5) count for
734/1,107 marks. Direct counts at the published offsets agreed with
all 1,107 rates. The schedule can encode part of an ending even
if the chosen bins have already finished. This is why the
[pre-score change](decisions.md#before-forecasts) retained individual
detections and substituted earlier minute measurements for movement.
