# Do loud adult clicks predict contact with a first-year calf?

@Waland2 with OpenAI Codex · 20 December 2026 · exploratory
· [listener question](../theories/current/dive-intention.md)
· [S-T18](../SOURCES.md#s-t18-tag-wearers), Tønnesen et al. (2018),
[Fig. 1a–c, PDF p. 4](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/09/tonnesen-et-al-2018.pdf#page=4),
SHA-256 `01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf`.

**Prediction.** A nearby adult's loud echolocation picked up on a
presumed first-year calf's tag raises the chance of a new sign of
physical contact there in the next two minutes. A calf might follow an
adult by sound. Alternatively, depth, phase of the dive, recent contact
and group activity already predict proximity. The visible endpoint is
a plotted rubbing mark. Neither who moved first nor partner identity,
hearing, intent or an age effect relative to adults can be inferred.
Test the direction adult → calf using field classes, never assign an
age by the response. Use the authors' retrospective source distinction
(including within-click pulse spacing and direction/level cues), not
synchrony. No raw paths to check for echoes or missed sources.

**Seen.** Paper methods and summaries including the association with
Calf A's ascents. Checked PDF format, axes, numbers and sizes of drawing
elements and depth sampling gaps, without comparing click and rub
times. [#238](https://github.com/DenisSergeevitch/whales2human/pull/238)
used J's date for a different coda and depth forecast. [#237](https://github.com/DenisSergeevitch/whales2human/pull/237)
used filmed contacts around a different newborn. This test uses the
adult echolocation overlay and acoustic signs of contact, not ascents
or coda pace. These plots summarize the same observations as the paper.

## Decisions and comparison

- Use J (12 May 2016, spent launch date) for reference only. Freeze
  the analysis before scoring R (22 March 2015) and A (24 April 2016)
  once each. Distinct calves, units and dates. This is transfer across
  recordings, not prospective calendar order. No refit or pooling tags.
- Use the PDF centerlines, not ink thickness. Convert x from the common
  hour ticks. Use yellow circle centers, light blue adult intervals and
  the black depth curve's end vertices. Red and magenta indicate calf
  clicks and coda activity. No tracing by eye or interpolation through
  future points. Retrospective editing of the paths remains a limitation.
- At t = 120, 240, ... seconds from tag-on with complete plotted depth
  through t+120, predict any yellow center in (t, t+120]. Abstain if
  any occurred in (t−120, t] to avoid counting continuing contact.
  Use only marks shown. Unmarked means no plotted evidence, never
  silence or proof of no contact. No partial final horizon.
- Cue if any blue interval intersects (t−120, t−15], allowing a
  15 s lead (one inspection window). A positive cue adds **0.10** to
  history probability, capped at 1. One extra contact per ten
  alerts would be material. No change on other windows.
- Estimate history from the ten nearest eligible J decisions. Use
  the latest plotted depth at or before t and t−60, clamped at zero,
  and their signed change. Sum absolute depth and change differences
  divided by 100 m and 30 m respectively, plus one per mismatch in
  depth >50 m, any yellow in (t−600, t−120], red activity and magenta
  activity (each in the same window as blue). Truncate at tag start.
  Ties to earlier time. Use (hits + 0.5)/11. Also show J's overall rate
  and a within-calf comparison against the closest unexposed decisions
  by the same distance, descriptive only. Do not fit on R or A.

## Disproof and verification

Compare Brier loss (mean squared probability error) on **the same
alerted decisions**, averaging R and A equally. Report all-window
scores and denominators too. Require ≥4 alerted and ≥20 unalerted
decisions per test calf and ≥1 eligible outcome per test calf for
adequate support. At that coverage, nonpositive gain on either date
retires the across-calf rule. A candidate needs ≥.005 saved on each,
more hits than matched controls, positive savings after deleting each
ten-minute block and changing grid phase by 60 s, and a joint upper
tail ≤.05 rotating the alert sequence cyclically among eligible
decisions within each date (all shift pairs, include identity).
Otherwise inconclusive. With just two test calves, use deletion ranges
and shifts as sensitivity measures, no population significance.

Check the time direction by scoring future blue marks as a placebo.
Shift the blue track ±15 s and compare using the calf's own clicks.
Bound the gain of any common positive increment in hindsight. Inspect
misses, close calls and recent movement. Repeat decisive counts and
scores by a separate calculation from the original PDF. No independent
biological replication claimed.

From the root with Python 3.14 and PyMuPDF, after downloading the
linked PDF outside the checkout, run
`python -I experiments/calf_contact.py T18.pdf --reference` then
`python -I experiments/calf_contact.py T18.pdf --cases`.
Report counts of paths, marks, excluded windows and misses by animal,
with decision seconds, forecast, outcome and errors. Record any changes
before running the transfer. Keep this revision.

## After J, before R and A

[Reference run](https://github.com/Waland2/whales2human/commit/4734810)
from [the first plan](https://github.com/Waland2/whales2human/commit/9338790).
J gave 16 positives in 90 eligible windows. Both blue paths overlapped
alert windows with prior marks (t = 360, 480), leaving **zero** eligible
alerts. J supplies only the movement and context baseline. There is no
fitted blue effect. The +.10 and all decision criteria stay fixed.

The grid could hide early events. As diagnostics, show all 120 integer
grid origins with the original J reference, then replace the grid with
a decision 15 s after the start of a blue path preceded by 120 s without
blue. Require complete history through the start, the same recent-mark
gate at decision and full follow-up. This contrasts starts with ongoing
bouts and allows direct inspection of lost cases. Repeated phases are
the same data. No selection among them.

Use 0–4 h ticks x = 217.895–421.761 pt, time rounded to 0.1 s and
depth to 0.1 m for bookkeeping. These decimals do not imply field
precision. Shift the yellow centers ±15 s as a separate check of both
the gate and target on test dates. Future blue placebo uses
(t+15, t+120]. The nearest within-calf control is one per alert with
replacement, ties earlier. Ten-minute blocks use floor(t/600).
Report how much baseline support comes from far shallower observations
and how old the last plotted depth was. A failure at adequate coverage
retires only this fixed update on the two test dates.

## After transfer

[Frozen score](https://github.com/Waland2/whales2human/commit/f3abcad):
R 2/7 and A 2/12. Brier loss rose .231110 → .247603 and
.159091 → .202424. Retire the rule. But nearest comparisons gave only
one and zero marks, reusing controls, and all 12 A alerts were deeper
than J's reference. Two diagnostics on these same outcomes follow.

1. Show the baseline probability at which +.10 breaks even. Compare
   adding it to J's constant rate and, as a descriptive bound on
   calibration, the fraction in that calf's unalerted windows. The
   latter uses future data. Never treat it as a forecast.
2. Remove reuse and require close controls. Keep identical binary
   histories and the original depth and change scales as maximum
   differences (100 m and 30 m). Across all maximum one-to-one
   matchings, bound the excess of alert hits over control hits.
   Report the time order at the four successes and whether the water
   depth was already changing. This asks how well the comparison
   separates the cue from dive phase. No new holdout or rescue test.

### Pressure check after the matching audit

The closest A control for the hit at 3000 s was 146 m shallower.
The last depth vertex can also be stale. S06 v2 lists both 115 tags
for A's date and 133b for J, but no 081 tag for R. Saw file shapes,
not pressure on A. Check the charts against measured pressure as a
sensitivity analysis, not as independent encounters. Follow #238 on J.
For each candidate align the first 2400 s (before A's first alert)
by minimizing mean absolute error on depth vertices >10 m, using
whole-second file offsets then tenths within one second. Require a
unique date candidate with full coverage and <5 m mean error on
both calibration and remaining deep vertices. Report failures.
If supported, replace just the depth and change features at J and A
decisions with the latest pressure samples. Recompute the A comparison,
including offsets ±1 s. Do not change the mark times, training day,
update or published verdict.

**Pressure result and one diagnostic.** At the calibration offsets
(J +2343.6, A 115a +9.3 s), treating p numerically as depth gave
early / remaining errors 1.195 / 0.775 and 3.238 / **5.253**.
115b was short and missed early by 141.358. No qualified A pressure
replay. On 115a the later signed mean difference was +5.202,
nearly the absolute error. A diagnostic will allow one multiplicative
factor per profile by least squares through zero on the same early
vertices at the fixed offsets. Report remaining errors and conditional
A scores with that factor. This is a scale sensitivity, not a claim
about units or an amendment to the 5 m gate.
