# Does the five-click rule travel from caller to listener?

@Waland2 with OpenAI Codex · 20 December 2026 · [W02](../discoveries/dive.md)
and [T01](../theories/current/dive-intention.md)

**Exploratory.** I read the launch results, F02/F04/F05, the source methods,
earlier code and related PRs, including #14, #53, #71 and #94. I inspected
file inventories, headers and annotation counts. I have not joined incoming
calls to 20-minute outcomes. These encounters have been studied. I am
changing whose trip we predict, keeping W02's cutoffs. I expect fast openings
to predict more long absences, even given the wearer's own movement.
Both animals already being on a long dive could produce the raw association.

## Freeze before scoring

* Use [S01](../SOURCES.md#s01-dominica-dialogues) and [S06 v2](../SOURCES.md#s06-depth-and-posture)
  at the [launch hashes](inputs.sha256). Take F05's one tag per development
  date (106a, 114b, 119b, 061b, 078a, 085a, 090b). Never pool alternate
  views. Repeat substituting 106b, 119a, 078c and 090a together. Check the
  original 45 W02 events separately as a positive control.
* On the wearer's clock take a non-wearer (local role >1) opening of at
  least five clicks. Use only the first five arrivals. Reject other marked
  clicks within 2 ms of any of those five, and possible same-tag copies
  (onsets within 1 s, all four gaps within 2 ms), using marks through
  click five only. Apply F05's stricter no-interleaving screen separately.
  Arrival on the tag is observable. Hearing, unique paths and individual
  identity are not. Missing annotation cannot establish silence.
* Follow [dive.py](dive.py) for pressure, release flags, coverage and speed.
  Use the trailing five-sample median at 10 Hz, floor the fifth arrival
  to a sample, require depth >10 m there, 60 s prior history and 1,205 s
  follow-up. Take the earliest qualifying fifth (then file row) per
  excursion, separated by 50 consecutive samples at ≤10 m. Require such a
  visit before the excursion. Predict no **start** of another such visit
  in the next 12,000 samples if clicks one through five span <500 ms.
  Compare with predicting the same if downward speed from 6 to 1 s
  before click one was ≥0.9 m/s. Tabulate all errors and disagreements.
  This predicts remaining time, never the initiation of a descent.
* **Primary score** is accuracy of sound minus accuracy of movement,
  averaged equally across scored dates. Also compare the same history
  forecast with and without sound. Use the five nearest selected trips
  on other development dates (or all if fewer, ties by tag then row).
  Sum squared differences in speed, depth at five, trailing 1 s mean pitch
  at five, time since last completed shallow visit and counts of marked
  wearer and other starts in the minute before click one. Scale by
  0.5 m/s, 30 m, 15°, 120 s, 5 and 5. Use (long + 1)/(neighbors + 2).
  Double those odds for fast, halve for slow. Compare mean squared
  probability errors (Brier) giving dates equal weight.
* Require ≥12 trips, ≥3 dates and ≥3 of each tempo and outcome. Less
  support is inconclusive. Retire this prediction here if sound fails to
  save five percentage points of accuracy or the update fails to save
  .01 Brier. To retain a candidate also require positive gains after
  dropping each date and refitting, better than 95% of within-date
  circular tempo shifts, and a consistent direction on separate data.
  Enumerate whole-date sign flips for the accuracy gain. Also rotate
  within date and prior descent class to expose limited comparisons.
* Audit the selected calls against [S19A](../SOURCES.md#s19a-retagged-deployment)
  by tag, start and opening gaps at S01 precision. Report the subset
  agreeing on non-focal status. Check within-click pulse spacing where
  available as a separate challenge to wearer confusion. Keep uncertain
  cases visible. Do not tune to the audit.
* Freeze the code before applying once to the separate 12 April 2016
  S19A 103a deployment from [#37](../theories/current/entry-motion.md)
  (Focal = 0). Also report a descriptive check on the already spent
  F04 dates with S01 and 10 Hz files only, one tag per date by highest
  non-focal five-click count then tag name. No fitting or selection of
  rules on those dates. Use the seven primary dates for neighbors.
  Report all coverage limits and never call these fresh confirmations.

Run `python -I experiments/long_return.py "$D" --details` on the checked
files. Print call, click, exclusion, excursion and date counts, both
predictions, errors, controls and row locators. Rebuild key decisions
directly from source with a separate calculation. Next seek new paired
tags with independently verified sources and divergent prior motion.
