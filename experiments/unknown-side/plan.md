# Can we tell which way the movement forecast goes without a caller label?

25 December 2026 · @alexalexalex333000-ctrl with Codex · exploratory audit

[Closest #2885](https://github.com/DenisSergeevitch/whales2human/pull/2885)
found fewer strokes after jointly listed clicks on a Norwegian pair.
No encounter shared with that result or [#2888](https://github.com/DenisSergeevitch/whales2human/pull/2888).
All four dates here overlap [#1338](../../theories/current/click-maker.md)
and [#2648](../../discoveries/click-imprint.md). If lower oscillatory
movement is predictable regardless of which whale made the train,
the advantage over comparable moments should hold even under the
least favourable assignment. If it reverses with the names, the
recordings alone leave even that direction open.

## What could this study detect?

This is a finite ambiguity audit. Score every assignment on the same
paired cases, including counterexamples. These are other encounters
than Norway but spent in Dominica. Seen the Norwegian results, the
close-pair matches and #2648's inconsistent motion labels. Inventoried
the first edges (none names A), timing, wear, hashes and file layouts,
no event movement scores. No fit or holdout. Four dates give at most
16 date sign patterns (best one-sided sign test 1/16 under independent
fair signs), three groups if the consecutive days are bound. No claim
about absence of a response. We can determine whether a one-fifth
drop forecast helps on these exact data without choosing the names.
That is an illustrative sizeable change, not a calibrated stroke count.

## Records and clocks

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
clall.txt SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2
and [S06 v2](../../SOURCES.md#s06-depth-and-posture) TAGprh10.mat
([eight hashes](../behaviour-labels/inputs.sha256)). Verify bytes.
Copy [#2648's clocks](../click-imprint/plan.md) and
[S1821W](../../SOURCES.md#s1821w-wear-estimates) estimated wear below.
Use the four #1338 close pairs with both S06 devices. 078c/d lacks d,
140 and 215 lack these movement pairs. 078a/b is a different pair.

| Deployment date | First, second | Add to second tag seconds | Native wear in seconds |
| --- | --- | ---: | --- |
| 2014-04-29 | sw14_119a, sw14_119b | 1870.17 | 697–33363, 0–31572 |
| 2015-03-02 | sw15_061b, sw15_061c | 3833.84 | 0–26738, 0–21743 |
| 2015-03-31 | sw15_090a, sw15_090b | 1449.72 | 0–36851, 0–32423 |
| 2015-04-01 | sw15_091a, sw15_091b | 2011.47 | 0–31504, 5373–29500 |

All lists, sensors and other annotations including S01, S19A and
other tags of a date are one encounter. Individuals can recur.
Native time starts at index zero. Remove 11.23 s on 091a after
6443.23 s. Reject intervals touching [6432,6443.23] before removal.
Use 30 s inward wear buffers and require complete movement windows.
Use raw three-axis A and depth p. Exclude native windows touching
[1020,1023] or [2818,2821] on 119b. Initial depth faults lie
outside wear buffers. No compass correction, sum of squared amplitudes
is invariant to a fixed axis reversal ([#2428](../../tools/s06.md)).
Abort on wrong sample rate, nonfinite used values or zero amplitude.

## Train and forecast

Use #1338. Sort unique finite sss per tag, ignore z. Add the offset
to the second clock. For every first-list start match second starts in
[−3,+3) s relative to it, requiring four consecutive first gaps
>0.2 s, second gaps differing by <0.002 s each in absolute value.
Sort unique paired points from all five marks by first then second
time. Append to the most recently created compatible train (first
step ≤60 s, absolute delay step <0.020 s), else start another.
Keep ≥12 pairs. Repeat at additional ±60 s and ±120 s as clock
decoys. At first mark compare preceding gap to median next three,
absolute log ratio <0.1 against >0.2 provisionally names the first
of those two roles as maker, else unclear. Never select by role.

For each train issue at later twelfth mark +3 s on common clock.
Rebuild using only marks strictly before issue, require identical
first twelve and unchanged first-edge classification after adding
a mark at issue on both lists. For each possible B let t be its
first paired mark and k the issue on its own list clock. Score both
or neither. Use three 30 s windows starting t−65, t−35 and k.
Map a start to the nearest 10 Hz index (ties to even), take 300
samples starting there. Repeat with all movement window times moved
±1 s on both tags including controls. No alignment fitted to outcomes.

Within each window subtract the least-squares line on each A axis.
Take unwindowed discrete Fourier coefficients at bins 3 through 9
inclusive (0.10–0.30 Hz, following the [stroke band](../../theories/current/click-stroke.md)
at 30 s resolution). Amplitude is the square root of the sum of
squared magnitudes over bins and axes. This can include body turns,
tag wobble or mechanical pickup. It does not measure individual strokes.
Call the amplitudes E, H and Y in order. P = (H−E)/(H+E),
D = (Y−H)/(Y+H). Compare predicting Y by H versus 0.8 H, gain
= (|Y−H|−|Y−0.8 H|)/(Y+H). Verify predictions from history alone.

## Try to explain the change by the dive

For each B shift t and k together by 30 s steps within ±3 h on
the same device, absolute shift ≥120 s. Require identical coverage.
Exclude shifted [t−65,k+30] including any B mark of a five-mark
match. This does not certify silence. Minimize sum of absolute
differences in B depth at the final sample of H /100 m, depth change
from first to last H sample /20 m, log H /0.5, P /0.2 and number of
B marks in [t−30,t) /20. Tie by smaller absolute shift then earlier.
Allow reuse. Record all exclusions, losses and control mismatches.

For complete trains enumerate one B per train, average within date
then across dates equally. Show exact ranges of D, D minus control,
that contrast minus P contrast, gain and gain minus control. Require
≥3 dates and ≥6 trains. If the D contrast takes both signs call
direction assignment-dependent. Otherwise retain a robust decline
only if the largest D contrast and adjusted contrast are negative,
least gain and gain advantage positive, and largest D contrast stays
negative dropping each date, combining 090/091 into one equally
weighted group, and under both clock shifts. Missing support or a
failed guard leaves it unresolved. If even the largest gain is
nonpositive retire the lower forecast. Counts of assignments are
not probabilities. Include per-date ranges and independently rebuild
scores. No post-train naming for prediction. A third source, echo,
shared annotations, gaps and uncertain propagation remain possible.
Neither device is a verified listener.

Run `python -I experiments/unknown-side/run.py CLALL S06_DIR` from
root. Publish derived contrasts and locators, no original detections.

## Implementation conventions, 25 December before scoring

For each B use native list seconds, subtract the second-tag offset
from common-clock issue on that side. The ±1 s shifts change sensor
indices only. Check wear, skip and fault limits on the entire closed
span from the start of E through the end of Y after the sensor shift.
Evaluate control mark exclusions and counts on the unchanged acoustic
clock. Use double seconds and nearest-sample starts for all windows,
including Y (possible rounding by 0.05 s). The prediction only uses
E and H, both before the first mark. In the prefix check append a
simultaneous synthetic mark at issue after truncating both lists
strictly before issue, then check the first twelve again. If a
prefix cannot be confirmed drop the train and report why.
