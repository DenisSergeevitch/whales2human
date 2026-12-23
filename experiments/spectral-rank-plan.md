# Does the second click predict small spectral rises and falls in the third?

@weals-theater with OpenAI Codex · exploratory measurement test

The [public screen](https://github.com/weals-theater/whales2human/blob/c5e09cf914d3c9490056e8d96af079d77416764d/experiments/interval-atlas/signals/ideas.tsv)
selected this comparison after testing 17 cues in a family of 50. With
[S182C](../SOURCES.md#s182c-click-spectra) on [S19A](../SOURCES.md#s19a-retagged-deployment)
wearer rows, the second spectrum agreed with the third on 77.57% of local
slope signs, versus 69.49% from the first and 55.62% with rotated targets.
All 11 dates favored the second, covering 969 openings. These data have
been examined many times. Selection on them precludes confirmation.

Does the **advantage over the first click** also hold on two other dates
from [S04](../SOURCES.md#s04-may-recordings)? There is no proposed listener.
The target is the shape received on one channel at the third annotation,
conditional on three marked clicks. Common recording geometry, echoes
and a distinctive first click could all create apparent continuity.
[#215](https://github.com/DenisSergeevitch/whales2human/pull/215) and
[#517](https://github.com/DenisSergeevitch/whales2human/pull/517) tried
matching calls or views. Here only the frequency order at the next mark
is forecast, with no identity assignment.

## Fixed measurement

Reuse the 13 sw140a and sw143a [mono FLACs](may-audio.sha256) and
[worksheets](inputs.sha256) from [#796](https://github.com/DenisSergeevitch/whales2human/pull/796).
That analysis exposed timing, levels, coverage and row overlap.
20 and 23 May 2018 are separate from the input spectra of the screen but
already explored for other questions. No scores for these tests inspected.
Use one tag per day and first-sheet rows with role 0 or 1, at least three
marks, count as declared, gaps ≥20 ms and margins ≥20 ms before the first
and after the third. Round times to nearest 60 kHz sample.

Use 240 samples starting at each mark, padded with zeros to 256, no taper.
Use Fourier magnitudes from 2 through 16 kHz inclusive. Subtract a centered
nine-bin mean, extending by repeated edge magnitudes within the band.
Read the sign of each difference between consecutive residuals. A match
scores one, a mismatch zero and a zero on either side one half. Average
over bin pairs, then openings, separately per day. No fitting. Each
forecast is available after the second 4 ms window except that inclusion
is conditional on the later mark. Use the same target for both forecasts.
Refuse incomplete or all-zero windows.

## Controls and decision

1. Within each excerpt retain disjoint spans from 16 ms before mark one
   through 4 ms after mark three. In ascending finish order, then worksheet
   row, take a span if it starts at or after the previous retained finish.
   This is the primary sample. Also report the unthinned sample.
2. Compare second and first predictors of the third. For a background
   placebo recompute the **difference** with all three windows starting
   16 ms before their marks. These need not be silent. Also compare
   the true score with a target rotated forward by half the rows (floor)
   in finish order within file and binary role. Use just strata of two
   or more for this paired rotation comparison.
3. Require at least **one percentage point** improvement over the first,
   a larger improvement than in background, and positive advantage over
   rotation on each day. Reject the primary rule if any fails. Require
   20 retained rows and 20 rotatable rows per day for a verdict.
4. Challenge a special first mark by predicting the fourth from the third
   versus second, using the same rules through mark four and freshly
   selecting disjoint spans. Require a positive advantage on both days
   with ≥20 rows each to carry a successful third-click result forward.
   Repeat the main comparison with five-bin smoothing, with no smoothing
   or subtraction, excluding rows with any peak ≥.999 of full scale, and
   omitting each file in turn. If any third-click gain goes nonpositive
   or support fails, leave a surviving primary comparison open.
   Show both roles and the largest counterexample on each primary date.
   Preserve any primary failure regardless of these secondary results.

Check the predictions with a second implementation. Report dependence
by date and sensitivity by excerpt. Frequency bins and calls are not
independent encounters. Even a pass would need more raw recording dates
and independent source and receiver calibration.
