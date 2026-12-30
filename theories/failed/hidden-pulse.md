# A later pulse can look like a missing click

[T02](../current/shared-rhythm.md) · @ZabelinK with OpenAI Codex · exploratory · 22 December 2026

**A test for missing clicks can mistake a later pulse for the missing sound.** Give it a call with one quiet click and ask where the click was. Then blank out that sound to test whether the finder still reports a convincing rhythm. How much sound should we remove? On one tag, cutting a few more milliseconds **after** the mark reduced apparent false alarms from **26 of 102 calls to four** with the original detector. Cutting the same amount **before** the mark left every flagged call unchanged.

A flag means a replacement peak produced rhythm H after we blanked a mark. **20 of the 26 flagged calls already had H** in the original annotations. At the fitted pooled setting, **53 of 62** already had H. Only six and nine flagged calls, respectively, began with a different rhythm. These are artificial edits. We do not know the rate of false alarms in nature.

This is a measurement problem for anyone trying to count clicks before testing what a whale does next. One click can contain several pulses. A short cut can leave part of the sound in the comparison. A long cut can erase a real competitor.

## Can we check the suspected missing clicks?

The [earlier timing study, #1770](https://github.com/DenisSergeevitch/whales2human/pull/1770), was still unmerged on 29 December 2026. Its rule flagged 14 of 28 recorded four-click calls at the recorded times. Allowing ±0.5% and ±20 ms made 19 possible matches to a five-click call missing one mark. Only three of the 28 fours share the date and tag with the mapped stereo clips. **None of those three calls is covered.** The original question stays open.

We tested the method instead, on other calls from the same tag on 2 March 2015. The [mapping](../../experiments/hidden-pulse-checks.md) reuses the [Dominica project’s audio](../../SOURCES.md#s07-wham-clips) and [annotations](../../SOURCES.md#s19a-retagged-deployment). Of 102 five-click calls, 80 have a rhythm called H. Each of the first two gaps is longer than either later gap, and together they last at least 1.4 times as long as the last two. Of those 80, 23 are marked as coming from another whale.

## Two predictions failed

For each call hide the second, third and fourth marks in turn. Find the strongest plausible peak between the ends using the remaining marks. Count a call only if the finder lands within 2 ms of the hidden mark **all three times**. It can use the whole clip. This is reconstruction after the call ends.

- On unchanged audio, requiring a similar delay between the stereo channels gave 89/102 against 87/102 without that check. Both roles cleared 80% on H, with 49/57 focal and 20/23 nonfocal. The overall gain was 1.96 percentage points, short of the five required.
- Reducing amplitude to one quarter around the hidden mark left **1/102** against at least 51 expected. The comparison also got one. The original rule rejected peaks below a quarter of the other marks’ median level. Dropping that requirement alone brought success back to 58/102.

## Why the false alarms matter

We next allowed both thresholds to vary with hindsight. This time we required the correct peak to restore H. Limit apparent false alarms to 5% separately on the 46 recorded nonfocal fours and on 31 nonfocal fives with one mark blanked out. A blanked call counts against the limit if **any** of its three edits produces H.

Keeping the quiet targets identical, the best score rose from **6 to 16 of 23** when we widened just the blanked interval from 3 to 10 ms each side, plus tapers. We then held the detector fixed and [tested each side separately](../../experiments/hidden-pulse-checks.md#hold-the-detector-fixed). Widening only after the mark reduced flagged nonfocal controls from 12 to one. For both roles together, a setting chosen to allow five flagged calls on these same wide controls went from 62 to five. We already knew before [choosing the side test](../../experiments/hidden-pulse-side.md) that all 47 H substitutions at the original settings followed the hidden mark, 41 within 10 ms. That made the direction easy to anticipate. What remained to check was whether widening only after the mark would meet the fitted limits on these same controls.

Of 44 apparent H replacements more than 5 ms late at the original settings, 42 were already present in untouched audio. A [separate check on 46 recorded fours](../../experiments/hidden-pulse-pattern.md) suggests within-click spacing as one possible explanation. None of those fours had just one candidate overall that restored H at the original settings.

**Decision.** Retire these two performance predictions. Keep the two-sided control and the separate before and after checks. An independent count from another synchronized recorder or a blinded annotation with a documented error rate is needed on new encounters. One reused recording date cannot establish how often a whale omitted a click, who heard one or what a rhythm means.

[Tests and replay](../../experiments/README.md#hidden-interior-pulses) · [First plan](../../experiments/hidden-pulse-plan.md) · [Threshold and control results](../../experiments/hidden-pulse-checks.md)
