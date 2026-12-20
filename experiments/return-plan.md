# T02 · Does a quick opening bring the tag wearer back sooner?

@flowghost with Codex, 2026-12-20. Exploratory. Before scoring I saw the launch
results including the selected W03 pairs and F02 cases, the open PR descriptions,
file layouts and counts by role/tag. No new return scores seen. This is a
[W03](../discoveries/paired-starts.md) follow-up on reused dates. Unlike
[#3](https://github.com/DenisSergeevitch/whales2human/pull/3), predict **when**
the next positive annotated start occurs, irrespective of its form. No independent
replication sample. Do not use the six dates spent by F04.

## Forecast

Use [S01](../SOURCES.md#s01-dominica-dialogues) dialogues at 7228c8e and
[S06](../SOURCES.md#s06-depth-and-posture) v2 prh10 from the experiment manifest.
One instrument per development date, most role-1 marks (106a, 114b, 119a, 061b,
078a, 085a, 090a). Use TsTo seconds within identical REC. Local role 1 is the
putative wearer, other labels are incoming. Do not use synchrony to identify them.
Veto disputed wearer marks (another tag that day credits its own wearer with
the same length and all gaps within 2 ms, even without clock alignment).
Flag near-identical overlapping trains as possible echoes. Count exclusions.

- At 500 ms after an incoming start with at least two clicks by then, add
  one bit to the forecast. Five or more arrivals by then predict a shorter
  remaining wait. No conditioning on eventual caller length.
- Require two prior wearer starts at most 16 s apart, latest within 16 s
  before the cue and finished before it. Skip a wearer already starting from
  cue through forecast inclusive. Issue just the first eligible forecast per
  last wearer start. Require valid prior sensors, respecting W02 release cuts.
- Score only the next marked wearer start within 16 s after forecast in the
  same excerpt. Do not skip disputed returns or treat missing returns as silence.
  Report all scored row pairs, errors and missing follow-up. Conditioning on a
  recorded return limits the claim to these selected intervals.

## Challenge

Shared activity or the wearer's own clock may explain any speed-up. Baseline
predicts natural log remaining seconds by ridge regression (sum of squared
errors plus 10 times squared slopes, unpenalized intercept). Inputs are log
last start interval, log age of last start at forecast, last call duration
and click count, numbers of wearer and other starts in 16 s before cue,
depth, prior 5 s vertical speed and pitch at or just before cue. Standardize
on training dates only. Add only the standardized bit. Leave one whole date
out per fold. Report absolute log errors averaged within then across dates,
seconds errors too. Compare with 1,999 cyclic rotations of the bit within
REC in time order (Python random seed 0, refit, include identity, plus-one
upper tail). Report movable support, each date, and refit dropping each date.

Require at least four scored dates, three with both classes, and ten examples
per class overall. Below this call it underpowered. With support, retire this
rule if mean log error falls by less than 0.05 or any cue slope is nonnegative.
For a candidate also require rotation tail <= .05 and gain positive after
each date deletion, removing returns within 200 ms of forecast, and restricting
to role 2 with no third label in the prior 16 s through forecast. Otherwise
inconclusive. Check alternate instruments by replacing each primary with the
next most wearer marks where available, and audit possible echoes. No thresholds
will be retuned. Verify with an independent recount from the raw rows.

Replay from root with Python 3, NumPy and SciPy using
`python3 -I experiments/return_time.py "$D/S01/sperm-whale-dialogues.csv" "$D/S06"`.
Keep raw files and event output outside the tree.
