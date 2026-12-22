# Does a change in stereo click delay predict a bigger turn?

[T-1348](https://github.com/DenisSergeevitch/whales2human/pull/1348) · T01 · @SergeyRolich with Codex · 2026-12-22 · exploratory

**Retire the fixed 2° increase.** On 85 forecasts the tag wearer turned
more after large changes in delay between the microphones (6.14° vs
5.00°). The difference was larger *before* the current call (6.45° vs
4.69°). Movement of the tag itself can change which microphone receives
a click first. Using the sound increased mean absolute error from 2.940°
to 3.077°. This tests a particular forecast on one recording date.

[Plan and follow-up](../../experiments/stereo-swing-plan.md) ·
[Reproduce](../../experiments/README.md#t-1348-stereo-swing) ·
[Parent listener question](../current/heard-call.md) ·
[Related turn test](turn-excess.md)

## What was measured

I found no fresh independent pair with verified direct arrivals and
calibrated motion clocks in the accessible sources. See the
[availability audit](../../experiments/buzz-history/availability.md).
Use one Dominica Sperm Whale Project deployment, sw061b, 2015-03-02.
Keep sw061c, S01, reannotations and all excerpts together. No partial
dates, training or holdout. This differs from
[#1163](https://github.com/DenisSergeevitch/whales2human/pull/1163)
but the date appeared in training for
[#1153](https://github.com/DenisSergeevitch/whales2human/pull/1153).
The eight recording sections (REC) share a whale and a date.

Take the [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
nonwearer label (Focal 0) for a possible caller and the tag wearer as
possible recipient. The preceding call can be from another source.
Labels are retrospective and may reflect signal level. Use local TsTo
and successive click intervals. Follow the [stereo study](../current/stereo-caller-label.md)
and [join audit](../../experiments/s07-join-audit/README.md) to pair lines
2–219 in REC first appearance, numeric Whale and line order with
[Paradise et al. S07](../../SOURCES.md#s07-wham-clips) clips 1204–1422,
skipping 1390. This inferred ordering and half-second leading pad
lack an original clock manifest. Assume the crop and labels available
by 0.6 s after the last click. The independent check initially stopped
on late crops. It now skips lines 110, 156 and 182 and verifies none
entered either side of any scored pair.

On both 120 kHz channels use the 2–45 kHz filtered peak within 2 ms
of each mark. Reject competing marks within 3 ms, clipping, weak
peaks and unreliable correlation (1 ms Hann window, 32-fold
interpolation, interior maximum within ±40 µs, correlation ≥0.7).
Of 1,310 marks, 16 collided, 13 clipped, eight failed correlation,
one was weak and 1,272 passed. Use the median of ≥3 accepted delays.
The collision check ends well before issue. At the tag these are
candidate received pulses. Reflections, unmarked clicks and source
motion remain possible. No emission time, range or travel correction
can establish the direct arrival, caller identity or hearing here.

Pair each of 110 nonwearer calls with the latest earlier such start in
the same REC within 10 s. Lose 19 without one, one incomplete or
overlapping pair and two without delays. Keep the earliest forecast
in each successive two-second exclusion window, dropping three of
88. No history, release or follow-up losses in either class. Gaps in
annotations say nothing about silence.

Use [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture)
continuous depth and orientation, ending eligibility 30 s before
the 26,830 s release flag used in [the dive analysis](../../experiments/dive.py).
This and continuous movement support assumed attachment, with no
independent slip check. Round issue down to the last 10 Hz sample
(up to 0.1 s of the interval may already have elapsed). Measure the
angle between body axes from heading and pitch two seconds apart.
Predict the next such angle from the mean of the last two, checked
with later samples removed. Add 2° only for an absolute median delay
change over 4 µs, capped at 180°. Processed attitude and annotations
could incorporate later information, so this is a retrospective replay.

## Attempts to break the prediction

| REC suffix | Cases | Large changes | History error ° | With sound ° |
| --- | ---: | ---: | ---: | ---: |
| 124 | 21 | 6 | 5.064 | 5.064 |
| 513 | 10 | 6 | 2.233 | 3.033 |
| 629 | 1 | 0 | 0.301 | 0.301 |
| 3872 | 17 | 7 | 2.638 | 2.579 |
| 4333 | 4 | 2 | 1.477 | 1.751 |
| 4421 | 1 | 0 | 2.747 | 2.747 |
| 7071 | 16 | 5 | 2.142 | 2.301 |
| 7223 | 15 | 2 | 2.213 | 2.280 |

Only 12 of 28 updates improved error. The other 57 forecasts stayed
fixed. S19A lines 11→13 improved from a prediction of 15.73° to 17.73°
against 24.54°. On 13→15 the whale had already swung 30.12° before
the call. A 5.34 µs change raised 26.27° to 28.27° against just 6.84°.

The required 0.25° saving failed. Moving flags forward one case
cyclically within REC kept local prevalence and scored 3.095°.
Applying the cue backward to the two seconds just before onset
raised error from 2.818° to 2.958°. Neither control excludes shared
activity or partner motion. Removing any one REC increased error
with sound by 0.049–0.186° (0.182° without the largest). These are
sensitivity bounds. One date cannot give between-date uncertainty.

Restricting the reference to ≤2 µs left 77 cases (2.948° → 3.099°).
Moving sensor times by −1, −0.5, +0.5 and +1 s gave respectively
2.704 → 2.967, 2.565 → 2.760, 3.192 → 3.189 and 2.672 → 2.763°.
Even half a second reversed six and three individual win decisions.
As a post-score clock check, [Marques supplement S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
depths at 22,781 of 22,812 sw15_061b click rows with depth and
offset margins before the cutoff gave median absolute discrepancies
5.494, 0.534, 0.360, 0.850 and 6.021 m at −10, −1, 0, +1 and +10 s.
These can share a sensor and cannot validate S19A synchronization.

At +25 ms, retaining the original collision mask, 825 windows still
passed and 138 calls yielded delays. Nearby echoes or other signals
make coherence alone poor evidence for localization. In the recorded
follow-up require peaks at least twice both nearby peaks at ±25 ms
and estimate delay by parabolic interpolation of time-domain
correlation. This retained 1,229 clicks, 204 codas and 73 original
pairs with both delays. Three flags changed (lines 27, 40, 175).
On these pairs history scored 2.813°, original flags 2.890° and
recomputed flags 2.910°. Codex implemented both analyses and rebuilt
all 85 errors from the case locators with a separate vector-angle
calculation. This checks arithmetic on the same data.

Next use new dates with both animals tagged, synchronized continuous
audio and attitude, known microphone geometry and independently
matched direct paths. Correct for the wearer's rotation before
testing a change of incoming direction against prior turns and
matched shared activity.
