# T-653 · Did an uneven opening predict a break in pitch continuity?

**The cue changed forecasts on just one development date and improved
none of the five date averages.** For 146 later starts the rule always
used the baseline. Four of five development fits and the combined fit
pointed opposite to the proposed disruption. Retire this directional
forecast on the available recordings.

[T01](../current/dive-intention.md) · [#653](https://github.com/DenisSergeevitch/whales2human/pull/653)
· [Plan](../../experiments/pitch-continuity-plan.md)
· [Replay](../../experiments/README.md#pitch-continuity)
· @weals-theater with OpenAI Codex

## Can we anticipate a break in the recorded wave?

In a three-click opening, holding clicks one and three fixed, the
second click can lie midway or closer to either end. If hearing a
more uneven sequence disrupts an ongoing rhythm, the movement of a
potential listener could be harder to extrapolate. Both timing and
motion may instead reflect shared activity. We use [Assayag et al.,
S19A](../../SOURCES.md#s19a-retagged-deployment) and [Jacobs et al.,
S06 v2](../../SOURCES.md#s06-depth-and-posture) from Dominica. The
nonfocal mark is a candidate source. It does not establish identity,
a direct sound path or whether the wearer heard the call.

Earlier tests asked about [power in a frequency
band](https://github.com/DenisSergeevitch/whales2human/pull/96), a
[constant delay](pitch-delay.md) and [oscillation amplitude given
tempo](three-click-pitch.md). We ask if the **middle click adds
information beyond tempo** about how well the ongoing pitch wave
continues. Pitch here is recorded nose-up or nose-down angle. We
do not count tail strokes. The recordings overlap prior studies.

1. At one second after the first arrival use the first two recorded
   intervals a and b. The baseline knows their sum. The cue is
   the absolute difference divided by that sum. Zero means even
   timing. Both intervals must be positive and together at most
   one second. We exclude competing marked starts through click
   three and require a nonfocal label and role other than 1.
2. Fit a line plus a sine and cosine to pitch in the 12 seconds
   before the first click. Pick the least squared error from 0.15
   to 0.45 Hz in 0.01 Hz steps. Require amplitude at least 0.5°
   and 40% of detrended pitch variance explained. A poor continuation
   can arise from frequency drift, direction changes or tag motion.
3. From one to six seconds after the first click, compare the
   extrapolated wave with the measured trace. Remove a line from
   each separately. The target is one minus their correlation,
   ranging from 0 for matching shape to 2 for opposite shape.
   The future trace is used only for the target.
4. Predict this target with the [fixed history model](../../experiments/pitch-continuity-plan.md)
   and the same model with the new cue. Both know the wave parameters,
   prior depth, posture, calling activity and extrapolation error
   during the first second. Standardize on training rows only.
   Fit ridge regression with unit penalty on slopes and clip to
   [0, 2]. When the extra slope is nonpositive use the original
   forecast. Only a positive slope would predict disruption.

Each development date is scored using the other dates. Average squared
error within dates then equally across dates. We required at least
2% less error, gains on most dates, robustness to omitting any date
from the average, better performance than timing controls and a gain
on the later dates. All dates were previously used. The data here
cannot validate a natural response.

## Scores and counterexamples

Lower squared error is better. The slope is per training standard
deviation of the cue. A minus sign triggers the fallback. Each row
uses one recorder on a different date.

| Date | Tag | Starts | Slope | History | With cue |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014-04-24 | 114b | 22 | −.04046 | .422153 | .422153 |
| 2014-04-29 | 119b | 24 | −.03254 | .421498 | .421498 |
| 2015-03-19 | 078a | 46 | −.04500 | .412078 | .412078 |
| 2015-03-26 | 085a | 89 | +.01244 | .345602 | .349369 |
| 2015-03-31 | 090b | 152 | −.09201 | .384290 | .384290 |
| **Development** | | **333** | | **.397124** | **.397878** |
| 2015-04-01 | 091a | 32 | −.03521 | .255599 | .255599 |
| 2015-04-07 | 097a | 22 | −.03521 | .137073 | .137073 |
| 2015-04-10 | 100b | 71 | −.03521 | .261476 | .261476 |
| 2016-05-12 | 133a | 7 | −.03521 | .243630 | .243630 |
| 2016-05-13 | 134a | 14 | −.03521 | .444760 | .444760 |
| **Later** | | **146** | | **.268507** | **.268507** |

The gain was −0.190%, ranging from −0.241% to zero omitting one
scored date without refitting. A post-score check predicts the training
mean alone. Its errors were .372354 and .326182. Even the history
model struggled on development. The result does not establish harm
or rule out a smaller effect.

On 085a the cue helped 40 of 89 forecasts. At S19A line 1688 (header
is line 1), a highly uneven opening (.699) raised the forecast from
.794 to .839 while the observed mismatch was .253. At line 1814 the
opening was nearly even (.009) yet mismatch reached 1.629. At line
1872 a modest cue (.058) helped, reducing the prediction from .814
to .798 against .078 observed.

## Could repetition or a mistaken caller explain this?

- Rotating the cue one eligible start ahead per tag and refitting gave
  −0.71% development gain. Moving all sensor windows 20 seconds earlier
  and reselecting gave −0.55% over 325 starts. The earlier slopes were
  all positive even though the outcome preceded the sound. These are
  timing controls. The latter uses different windows and cannot be
  interpreted as a forecast.
- Taking the earliest disjoint 18-second windows and refitting left
  120 development and 53 later starts. Development gain was −3.03%.
  Three dates share the name FORK. Removing all examples of each
  held-out wearer from training gave −2.95% on development, with only
  46 training rows for each FORK forecast. Both checks tied on later
  dates. Names are deployment labels and dates can share individuals.
- [Post-score checks](../../experiments/pitch-continuity-plan.md#additional-checks-chosen-after-the-primary-analysis).
  Removing prefixes with any other marked click from −100 ms through
  +1 s left 191 and 93 starts. The rule fell back on every date.
  Separately, allowing either slope on the original cases gave −1.12%
  development and **+0.74% later**. Omitting 134a changed that gain to
  −0.80%. There is no robust reversal.

The labels were assigned offline. A recorder can miss a competing click
or pick up a reflection. Preprocessed pitch can smooth motion across a
boundary. Depth and local counts only partly describe the scene. A stronger
test needs fresh synchronized tag pairs with independently localized
sources, a verified motion clock and similar prior wave stability and
three-click span in each comparison.
