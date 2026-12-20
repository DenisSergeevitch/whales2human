# Do extra peaks in one whale's click rate predict another whale's pitch variability?

@ildarshidullin-png · 2026-12-20 · exploratory · follows the
[recipient question](../theories/current/dive-intention.md).
[#101](https://github.com/DenisSergeevitch/whales2human/pull/101)
used peak **height** and body acceleration on these deployments.
Here the cue is **how often** the rate peaks and the outcome is variation in
body tilt. [#95](https://github.com/DenisSergeevitch/whales2human/pull/95)
and [#100](https://github.com/DenisSergeevitch/whales2human/pull/100)
used 2005 minute records. I have seen those PR summaries, #101's plan,
the source papers, clocks, dictionary, header and first 12 rows of
196a (outside this study). No paired movement outcomes inspected. The
two 2017 groups are reserved for this question only.

Before scoring, I considered heading variance. The cruise team's
[Appendix C](https://publications.tno.nl/publication/34627071/pohdo8/TNO-2018-R10958.pdf#page=63)
reports magnetometer problems in bench tests, including core 311 used
on 186b. That does not establish a faulty deployment. Use pitch instead
throughout. Pitch is low-pass filtered, so also check a 30 s guard
between P end and t for possible smoothing across the boundary.

## One forecast at a time

A buzz is a run of rapid clicks associated with a prey attempt. More rate
peaks in A's completed buzz might mark a hard-to-track prey patch. At
the audited onset t of B's buzz, expect **higher** square root of B's
angular pitch variance over that buzz. B's own behavior, A's depth,
duration, pace and movement may already capture the shared situation.
The target is conditional on a marked pursuit. We cannot predict its
onset, identify when tilt began, or establish reception or communication.

- [Isojunno & Miller (2018)](https://doi.org/10.3389/fevo.2018.00200),
  Data Sheet 1 ZIP SHA-256
  `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`,
  btab CSV and Table 2 supplement. Fit on 18 July 2005 only (sw05_199a/b/c,
  UTC 13:05:47, 14:43:15, 16:57:12,
  [Teloni et al., Table 1](https://doi.org/10.1016/j.jembe.2007.10.010)).
  Test once on **both** 1 and 5 July 2017 through midnight (sw17_182a/b
  at 17:00:35, 17:17:16 and 186a/b at 17:03:51, 23:08:53,
  [Lam et al., Tables 3.7–8](https://publications.tno.nl/publication/34627071/pohdo8/TNO-2018-R10958.pdf)).
  Stop B starts at first pair detachment in 2017. One deployment group
  per date. No launch data. Keep the two directions of each pair together.
- Add sfromtot to attachment time and duration to onset for end.
  Require the immediate preceding B buzz P ending in [t−600,t), then the
  latest buzz across other tags ending in [t−600,t−30] (seconds, ties
  by ascending row ID). This defines A. The buffer allows for timing and
  sound travel uncertainty. Use all tagged rows in chronology. Abstain
  on missing history or A, unclassified rows among the three (present
  buzztype marks coarse inclusion only), or invalid required measurements.
  No replacement. Require finite values, positive durations and rates,
  nonnegative variances and peak counts. B contributes only onset and
  identity to prediction. Its inclusion and outcome are scored retrospectively.
  The source boundaries are audited after the fact. No inference of silence.

## Locked comparisons

- Ridge regression on 2005 opportunities, one vote each, unpenalized
  intercept, population standardization on training only, drop constants,
  penalty 10 on slopes added to **sum** squared errors. Clip predictions
  to [0,1]. For P use square root of pitch variance,
  log(1 + ODBA), mean vertical velocity, mean depth and its square,
  log duration, maximum rate, fine flag, log(1 + age since end)
  and log(1 + repChange). All logs natural. Call this **history**.
- **Context** adds the same A features except repChange, plus the
  absolute depth difference A vs P. **Peaks** adds only log(1 + A
  repChange) to context. Also compare repeating P's target.
  Fit unrestricted so a wrong sign is visible. Report training fit
  separately. No retraining on test data.
- Primary gain is context minus peaks mean squared error, averaging
  within each recipient, then equally by recipient within date, then
  equally by date. Show per-date and per-recipient counts, unique A,
  exclusions, individual errors and win/loss counts. Delete each test
  date, recipient, UTC hour and the most reused A per date.
- Rotate log peak counts in time order among distinct selected A buzzes
  within tag, depth (<300, 300–<800, ≥800 m) and duration (<15, ≥15 s).
  Preserve reuse, B histories, context, fitted models and outcomes. Use
  999 independent draws of circular offsets including zero, NumPy
  default_rng(42), plus-one upper tail for test gain including ties.
  Descriptive uncertainty only. Also score the first B per A, A passing
  fine filtering, P **starting after** A ended (recent movement check),
  and excluding windows from the earlier of P and A onset through B end
  touching a reported 2017 experimental run. Reselect with other tag
  clocks shifted ±15 s against B at test time.
- Require ≥20 test cases and ≥10 distinct A per date, both directions.
  On supported dates, a nonpositive fitted peak coefficient or nonpositive
  gain on either date defeats the stated positive forecast. A candidate
  requires ≥2% MSE reduction vs context on each date, beating history and
  repeat, rotation tail ≤.05 and positive pooled gain on every challenge.
  Otherwise inconclusive. Keep all outcomes even if the slope fails.
  Independently check selections and scores. A next test needs synchronized
  tracks, received clicks, prior pitch traces and prey observations.

Replay from the root with Python 3.11+ and NumPy, external D.
Run training first, freeze the code, then reveal both test dates together.

```sh
python3 -I experiments/buzz_peaks.py "$D/buzz.zip" --details
python3 -I experiments/buzz_peaks.py "$D/buzz.zip" --test --details
```

## T-119 · After training and before either test date

[First plan](https://github.com/ildarshidullin-png/whales2human/commit/4bb69472620f8ab3737eb105eac16a072fcc002a)
· [PR #119](https://github.com/DenisSergeevitch/whales2human/pull/119).
The 294 training cases gave a **negative** standardized slope
(−.001794). Training error went from .01113279 to .01112226, an
in-sample comparison. Two implementations agreed. Keep the forecast
and failure rule exactly as written. Check whether learning the wrong
sign on a single group could hide a positive relationship on both
2017 dates.

As a diagnostic only, fit the extra log count from context with the
same ridge rule on training rows. Let R be observed minus fitted log
count. Before clipping, the two nested ridge predictions differ by
the raw peak coefficient times R (check this numerically). For each
test day print the weighted means of R times the context error
(outcome minus prediction) and R squared. For an **unclipped**
adjustment kR the gain is twice k times the first mean minus k squared
times the second. A nonpositive first mean would exclude a gain for
**any** positive k on that day under this linear rule. Report clipping,
and show the clipped forecast with the fitted sign reflected as a
separate check. No fitting on test outcomes or additional candidate.

## After scoring both dates at 604fecc

The locked run gave .02197680 → .02200525 and .01189250 → .01189227.
The unclipped diagnostic gave opposite signs. The ≥30 s P buffer
subset gained .00001233 overall. All encounters are now used.

One remaining objection is that the quadratic check ignores clipping.
Bound how much any **single scalar** adjustment to the frozen context
forecast along R could help on each date, even with hindsight. Include
both signs and clipping to [0,1]. Check every clipping breakpoint and
the minimum of the quadratic loss on each interval. Repeat for the
planned ≥30 s P buffer subset where both estimates improved. These
are optimistic bounds on the observed sample only. Do not select or
recommend a new coefficient from these outcomes.

## Chronology audit after the bound

The ceiling was .5821% on July 1 and .0034% on July 5. Two A series
tied for largest reuse on July 5 (13 each). Show both deletions.
The first eligible B for a source need not be the very next pursuit.
In 8 and 25 scored cases another A-tag buzz ended inside the 30 s
guard. As a stricter descriptive check, keep only cases where P ended
before A finished and **no** other A-tag series started after A's
onset and by B's onset, even if unclassified. Keep the original models.
This tests adjacency in the file. Gaps in annotations remain unknown.

The adjacency subset improved in 22/33 cases but used the negative
slope and had just 15 and 18 cases. Check the same rotation, individual
recipient scores and deletion of each single case on this fixed subset
to assess leverage. This last exploratory check cannot change the verdict.

## Review correction · recording origins

The [review](https://github.com/DenisSergeevitch/whales2human/pull/119#pullrequestreview-6431570861)
and [#148](https://github.com/DenisSergeevitch/whales2human/pull/148)
identified the wrong origin for elapsed time. The attachment-time
[run at 8887e30](https://github.com/ildarshidullin-png/whales2human/tree/8887e3012578096a57d7defc939191bed4618267)
is superseded. All dates, the [#101](https://github.com/DenisSergeevitch/whales2human/pull/101)
correction and a preliminary independent recount are already known.
This is a correction on used data, with no new hypothesis.

Check all seven origins against Isojunno's minute archive. From
attachment clocks subtract two hours on all three training tags,
subtract 282 s on 182a and add 5 s on 186b. Keep absolute run
and cutoff times fixed. Rebuild chronology and refit on 2005
only, retaining all models, thresholds and comparisons. Report
B rows with a different donor, lost and added rows, plus old
donors outside the window under corrected clocks. Compare predictions
against an independent reimplementation. Retain both replays.
