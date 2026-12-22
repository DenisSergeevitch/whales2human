# T-408 · Checks specified before joining marks to pitch

These decisions complete the [plan](plan.md). All times are tag seconds.
A date means the deployment start date, with every recorder kept together.

## Timing and selection

* Build each row's prefix by accumulating positive ICI values (at most
  40). Round each interval and TsTo separately to nanoseconds. Count
  incomplete trains. Order by start then CSV row, header 1. Count all
  starts in [t−30,t) on this tag. Apply the 2 ms guard at comparison
  times too. Reserve each eligible, spaced arrival even when matching
  fails, then reserve its closest acceptable comparison if found. Exclude
  any time less than eight seconds from a previously reserved time.
  Do not replace missing outcomes or rematch using future information.
* Sample k is the last strictly before t. Use 12 × fs samples through k.
  Speed is depth at k minus depth at the last sample strictly before
  t−5, divided by five. Use file pressure as depth. Stop at release
  minus 30 s on the seven development dates, at file end elsewhere.
  Require finite pitch throughout [t+.5,t+.5+1/f). No sampling between
  ticks. Fit a separate intercept and slope in each window.
* Report weak future cycles (<1°), end frequencies, distances and
  recent-call balance. Check nearer matches (≤30° and ≤.02 Hz difference)
  and interior fits (both strictly inside the grid) without changing the
  primary sample. For any scored pair a mark can occur **after** its
  decision, including during a comparison outcome. Count such starts.

## Falsification

* **Too early.** Shift both decision times back 8 s. Rebuild both histories
  and targets there, requiring finite coverage and the same rhythm gates.
  Keep original pairs without rematching. Apply the original training
  fold's H and d. Every shifted target ends before the real decision.
  Selection on the later history makes this a diagnostic only.
* **Known pull.** Replace every arrival target by .6 Y + .4 (1,0) in both
  training and evaluation. Refit and check detection. Leave comparisons
  alone. This is a strong synthetic mixture of vectors. Also test pure
  continuing waves and a known phase jump on the two sampling grids.
* **Hindsight bound.** For a held date let m be the mean difference
  between the two residuals in each pair. The paired gain from any
  vector v is m·v − |v|². Even knowing the answers, the best common
  adjustment gains at most |mean m|²/4 across dates. If a convex
  combination of date vectors is zero, every nonzero vector loses on at
  least one date. Check this for paired forecasts and separately for
  arrivals (replace m by twice the mean arrival residual). H stays fixed.
* Give equal weight to dates throughout. Refit after omitting each
  development date, check each test deletion and the largest scored
  recording (REC, lexical tie break). For matched subsets keep original
  forecasts. Count strictly positive gains as wins. Count exact date
  label swaps at least as good including ties to 1e−12. No claim that
  earlier times are exchangeable with later ones.

## Source challenge after selection

* Look for competing marks through +.5 s, a focal start within ±5 s,
  or an identical-length train within 2 s on B with every interval
  differing by <2 ms. Check the subset free of these flags. Compare
  rows with ≥3 interpulse intervals in (0,10) ms whose median differs
  by >.10 ms from the median of ≥10 such focal medians on B, as in
  [T-132](../../theories/failed/pitch-delay.md). A pulse difference
  alone does not establish a different animal.
* Compare complete trains of ≥3 clicks against other tags on that date.
  Require the same length and every interval within <2 ms. Per partner,
  use the median offset of the densest closed 2 s span of onset
  differences, earliest tie, at least five pairs. Require reciprocal
  uniqueness within ±1 s of it and exactly one focal partner for credit.
  Check both ±30 s decoys and count conflicting assignments. A blank
  role is unknown. Show results with and without corroboration. Do not
  add detections as trials, infer distance from offsets or allow these
  retrospective checks into either forecast.
