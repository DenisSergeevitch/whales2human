# Can a slow opening forecast a larger turn?

Owner @KarimovDev. Exploratory, before computing any cue–turn pairs.
I read [W02](../discoveries/dive.md), [F02](../theories/failed/descent-command.md),
[W03](../discoveries/paired-starts.md), open PR summaries through #12 and the
methods. I checked file inventory, schema, role counts and sensor ranges.
[PR #1](https://github.com/DenisSergeevitch/whales2human/pull/1) and
[#2](https://github.com/DenisSergeevitch/whales2human/pull/2) study depth on
overlapping records. This tests a different observable, body reorientation.
There is no new field sample and no untouched confirmation set.

## Forecast

One possibility is that slower, more widely spaced openings precede a
change of orientation during social activity. Compact openings might instead
accompany steady travel. The strongest rival is that both animals are already
changing activity. The wearer may even be turning before the first click.

- Use [S01](../SOURCES.md#s01-dominica-dialogues) and 10 Hz
  [S06 v2](../SOURCES.md#s06-depth-and-posture) files pinned in
  [the inventory](inputs.sha256). Use only the seven development dates.
  Fix one instrument per date before scoring, the most S01 rows among the
  listed instruments (106a, 114b, 119a, 061b, 078a, 085a, 090a).
  Repeat separately replacing these by the next most annotated where
  available. Never pool those views. No tuning or evaluation on F04 dates.
- Use the local non-wearer marks (role >1) as the incoming source and the
  wearer as potential recipient. No cross-tag caller identities. At the
  fifth arrival, forecast a larger turn if the first four positive intervals
  span **at least 500 ms**, the slower side of W02. Abstain for gaps below
  15 ms, any other marked click on the same tag from 100 ms before onset
  through click five, incomplete sensor coverage or suspected release (W02
  cutoffs). Take the first eligible forecast then lock out the next 10 s
  on that tag. Count exclusions and flag earlier movement. A role can pool
  whales. Echoes, missed marks and audibility cannot be resolved from CSV.
- Use the last sample at or before arrival (floor to 10 Hz). Average the
  forward unit vector from heading and pitch over the trailing second,
  normalize and take the angle in degrees between now and ten seconds later.
  Require 21 s of preceding sensors and 10 s of follow-up. This measures a
  change of body axis in any direction, with no bearing to the other whale.
- Fit a ridge regression on other dates only (train-standardized features,
  squared errors summed, penalty 10, free intercept, clip forecasts to
  0–180 degrees). Baseline features are the two preceding disjoint 10 s
  turns, the last 2 s turn, current pitch, absolute pitch, log(1 + nonnegative
  depth), vertical speed over 10 s, and counts of wearer and other starts
  in the 20 s before onset. Add only the slow bit to the second model.
  Give the same history to both at prediction time.

## Attempt to break it

Report per-date mean absolute errors (sum of absolute errors / retained
forecasts), both predictions and errors for every row, including all cases
made worse. Average the paired saving equally over dates. Show the range
after deleting each date and refitting. Compare with 999 cyclic shifts
(seed 0) of the cue sequence within each tag, refitting and preserving
movement, outcome order and runs of tempo. Count ties and use the plus-one
upper tail. The shift is a diagnostic under stationarity.

Require at least four scored dates with both tempos and 20 events per
tempo overall, otherwise inconclusive. Retire this rule if it saves less
than **1 degree** on average or the fitted slow effect is not positive in
every fold. A candidate also needs a positive saving on every date deletion,
shift tail at most .05 and positive savings with alternate instruments
and after restricting to settled animals (previous 10 s turn under 10 degrees
and turn since onset under 5 degrees, refit). Otherwise inconclusive.
Show the previous 10 s turn by tempo as a check on pre-existing differences.

Replay from the root with Python 3.12, NumPy 2.4.6 and SciPy 1.15.3 via
`python -I experiments/recipient_turn.py "$D" --details` using the
[external inputs](README.md#dive-forecasts). Independently reconstruct the
primary rows and scores. A future test needs fresh paired tags with both
animals' motion, verified arrivals and relative bearings.
