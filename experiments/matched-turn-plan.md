# Does hearing your own rhythm back predict a larger turn?

@Waland2 with OpenAI Codex · exploratory follow-up to
[shared rhythm](../theories/current/shared-rhythm.md),
[entry and motion](../theories/current/entry-motion.md),
[#13](https://github.com/DenisSergeevitch/whales2human/pull/13),
[#39](https://github.com/DenisSergeevitch/whales2human/pull/39) and
[#47](https://github.com/DenisSergeevitch/whales2human/pull/47).
I saw related turn, tempo, role and reply results, file schemas, hashes
and three 061b openings before this plan. No paired match and turn
outcomes examined. These are reused recordings.

## Freeze before scoring

When A's fourth click reaches B's tag, does a closer match to **B's
latest opening** predict a larger change of B's forward direction
over the next five seconds? The alternative is that both use a common
rhythm while B is already moving. A particular tempo could also predict
movement irrespective of the match. Direction to A and hearing are unknown.

- Use [S19A](../SOURCES.md#s19a-retagged-deployment) for timing and
  local assignments with [S06 v2](../SOURCES.md#s06-depth-and-posture)
  pressure, pitch, roll and heading. Use T-37 tags 106a, 114b, 119b,
  061b, 078a, 085a, 090b with its release buffers and **only** those
  [development dates](README.md#which-recordings-count). Check both
  prefixes against [S01](../SOURCES.md#s01-dominica-dialogues) by tag,
  start and first three gaps within 0.1 ms, requiring unique agreement
  on wearer status. Hold out whole dates. Freeze before applying once
  to 103a (12 Apr 2016, outside S01, no S01 check). No other dates.
- A is any annotated non-wearer. B is the latest preceding wearer
  start within 12 s in that REC. Require Focal and local role 1 to
  agree. Reject disputed wearer credits across same-day tags (equal
  length ≥4, all gaps within 2 ms, a retrospective attribution screen).
  Use only four-click prefixes with gaps ≥15 ms and span ≤2 s, B4 at
  least 100 ms before A1. Exclude another series' mark within 2 ms of
  any prefix click through A4 or a possible copy (same three gaps
  within 2 ms each, starts within 1 s, both prefixes available).
  Require complete finite sensor coverage, keep first eligible decision
  then space by ≥5 s per tag. Count all exclusions. No silence inferred.
- Similarity = minus the root mean square of the three log gap ratios
  A/B, maximal at zero. Use the 10 Hz sample at or before A4. Average
  the forward unit vectors from heading and pitch over the trailing
  second, normalize, compare with the equivalent vector 50 samples
  later. Target natural log of (1 + angle in degrees).
- Compare repeating B's last five-second angle, a movement and activity
  model, that model with **each opening separately**, and the latter
  plus similarity. Include B's last two five-second turns and most
  recent one-second turn on the same log scale, depth and its five-second
  change, pitch and its five-second change, sine and cosine of roll,
  counts of wearer and other starts in the ten seconds before A1 and
  B1 to A1 lag. Add the six log gaps for separate openings. Ridge on
  training rows, training population z scores, constant columns zero,
  intercept unpenalized, penalty 10 on summed squared error. No sign
  constraint. Fit all development dates for transfer.
- Primary gain = reduction in mean squared log error against separate
  openings, equal date weight. Report per-date gain, wins, all misses
  by line, slope, whole-date sign flips and delete each development
  date from fitting and scoring. Require ≥60 cases over ≥3 development
  dates with ≥5 each, and ≥5 transfer cases to judge transfer. Below
  support call that stage inconclusive. Require ≥2% less error in
  each supported set, beating both simpler models, positive full
  training slope and positive savings in every development deletion.
  Failure on an adequately supported stage retires this update here.
  Even success needs new observations.

## Challenges

Rotate the B prefixes together within REC among scored cases, leaving
both individual openings in the baseline intact. Recompute only the
match, keeping held-out fits fixed. Count at least as good among 999
draws including zero offsets (seed 3801, add one). Require tail ≤.05 in
development with ≥30 movable cases. Also substitute the preceding
eligible B opening before the real B within 30 s in that REC on a
common subset. Neither decoy is a deployable forecast.

Check gains on cases with ≤5° of movement over the five seconds up to
A1 and ≤5° from A1 to decision, and separately where prefix pulse
intervals support two sources (≥2 values in 1–8 ms per prefix, medians
differ by >0.10 ms). Recompute the motion comparison five seconds
**before A1**, predicting the turn up to A1 as a leakage diagnostic,
and shift the tag by ±0.5 s. A candidate must beat the older match,
improve on both restricted subsets, survive the shifts and outperform
the past-turn gain. Sparse challenges limit interpretation.

Run `python -I experiments/matched_turn.py "$D" --details` on the
hash-checked S19A CSV and S01 and S06 folders. Use `--development` to
defer 103a. Independently reconstruct eligibility and forecasts from
the originals with different time, angle and regression calculations.
Keep decisions here. New synchronized pairs with localized callers,
recipient bearings and continuous records would separate turning
toward a caller from merely changing direction.

## T-232 implementation decisions before development scores

The selected S19A development tags have 12 rows with zero or missing
intervals, including a 54-click row with only 40 gap columns. Stop
placing marks at the first unusable gap. Do not use a truncated
four-click prefix or fill missing times. Later missing gaps cannot
change a usable prefix. Add S01's marks to the competing-click screen
on development, excluding the unique corresponding row itself. Check
dual wearer credits in both annotations. Use all available tags on the
same day only for that screen. Test pulse intervals on clicks 1–4
([#71](https://github.com/DenisSergeevitch/whales2human/pull/71)).
Treat this as a sensitivity analysis since even the labels may use
pulse intervals.

Take sensor sample zero as the file origin and use depth, pitch and
roll at the decision sample. Require coverage for all clock checks
including the past control, with a shared set of cases. The earlier
decoy is the most recent additional valid wearer prefix in the REC
starting within 30 s before A1, with its fourth click at least 100 ms
before the real B start. Hold the primary predictions fixed for
subset and decoy checks, refit the two sensor shifts and past control.
For the latter move the motion features and target only, retaining
both acoustic prefixes so it deliberately looks ahead. Compare
absolute gains in squared log units. Print sign-flip tails for gains
at least as large as observed. Overlapping training folds limit
their interpretation.

## After development, before 103a

At `ab1ca34`, 245 forecasts on seven dates improved .43086919 →
.39816914 (7.59%), rotation tail .012, sign tail .0391. All date
deletions gained against separate openings, though without 061b both
models lost to movement. Pulse-separated gain was just 1.49% (160
cases). Of 210 cases with a second B, using that older match gave
.39146340 against .38940641 for the latest. The gain over the older
call is small compared with the apparent effect. Keep all rules.

Challenge specificity on those common cases. First flip whole REC
differences between the two fixed match errors (999 random sign
patterns, seed 3802, one-sided add-one tail). Then give the older
call equal opportunity to learn. On the common sample add its three
log gaps to the separate model. Compare that baseline with adding
the older similarity, adding the latest, or adding both, refitting
each on the same folds. A latest-specific interpretation should
improve on older alone by ≥2% with latest alone and have a positive
incremental effect in the joint fit. A tail above .05 limits evidence
for specificity. Show these exploratory challenges separately from
the original decision. No rescue by changing the horizon or threshold.

## Final development checks

At `a18263b` the original 245 forecasts repeated. Among 210 common
cases the fixed latest match won 114 times (whole-REC tail .320).
With equal refitting the latest gave .379235 vs older .380399,
a 0.31% saving below 2%. Joint .380056 vs individual .395429.
The specific link to the most recent call is weak. A second source
calculation agreed on all 245 lines, controls and forecasts.

Inspection of S19A Name shows one wearer on 078a, 085a and 090b.
Repeat the primary comparison holding out all deployments of the
test wearer together, group uncertainty by wearer and omit the
three repeated dates entirely as an influence check. If 103a's
wearer occurs in development, exclude that wearer from this
sensitivity fit for transfer too. Keep date averages for comparison.

Large improvements and losses include very unequal rhythms. A match
could encode an unusual single opening that a linear model misses.
Add six squared log gaps (in units of 100 ms) to **both** separate
and match fits, leaving the usual date folds and all other features
unchanged. Check whether this still improves by 2%. These are
exploratory challenges, specified before checking their outcomes.
No change to primary scores or verdict rules.

## Transfer lock

At `09544ef` the date-fold gain with squared gaps was 9.26%.
Holding out wearers gave 6.50% (five-wearer sign tail .0625).
Excluding the repeated wearer reduced the saving to 1.46% on 159
cases. Keep the original 2% requirement and all 245 development
cases. Apply this scorer to 103a once. The older-call challenge
already limits a latest-specific interpretation.

## After transfer

At the frozen `3006ba0`, 103a supplied 16 cases on seven REC labels.
Error .74266787 → .76522678, up 3.04% with seven wins. Retire the
update. The squared-gap comparison improved .84551084 → .76575900
but still lost to .74266787. S19A calls this wearer UNID, so holding
out the date cannot guarantee an unseen individual. A second
implementation matched all 261 forecasts. These encounters are used.

Report absolute error in degrees and delete each 103a REC from scoring
to check how sensitive this failure is. In development one abbreviated
REC, `sw061b00`, contains 87 forecasts spanning nearly three hours.
To check whether the original rotations broke local behavior, repeat
them within REC and fixed 60-second tag-clock blocks of A4, same seed
and fits. These diagnostics use the frozen predictions. They cannot
upgrade the result.

## Reading the misses

Deleting each transfer REC left losses of .01435–.03156. MAE rose
5.312° → 5.370°. Local rotation tails were .038 and .161. Inspecting
the transfer misses showed that row 3219 starts on the wearer
during the incoming opening at 3218. As a final descriptive check,
restrict the fixed forecasts to cases with no placed S19A wearer
click from A1 through A4 inclusive. This distinguishes an overlapping
marked action from a response still to come. An empty annotation
interval cannot establish silence.

At the end of the check 156 development cases remained (.37885 →
.34139) and eight transfer cases (1.30658 → 1.32649). No change to
the decision. See [all scores and limitations](../theories/failed/matched-turn.md).
