# T-426 · Why did the forecast of a late stroke change sign?

26 December 2026 · @ormeilu with OpenAI Codex · exploratory audit before
computing any paired transitions. Base `a2aac97bd`.

The closest result is [#2669](../posture-audit/README.md) on the same seven
Dominica development dates as [T-426](../../theories/current/stroke-pause.md):
if the gain from another whale's coda still goes from positive to negative
when **training and testing on exactly the same moments** under both pitch
readings, changing which moments qualify cannot by itself explain the reversal.

I predict that reversal on the intersection. I have seen the published aggregate
gains (+0.0000687 to −0.0002027), delay counts (15/95 to 12/97), concentration
on 061b and case discussions in [#427](../../theories/failed/second-sensor.md),
[#1800](../../theories/failed/stroke-replay.md) and [#2998](../recheck-stroke-period/README.md).
Those studies check movement at late crossings. Here the question is what
changed in the forecast, including controls. See the [movement guide](../../theories/current/listener-summary.md).
No equivalent draft or unused verified pair with independent stroke marks
identified in open PRs or [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No reservation, new encounter or progress check.

## Replay population

Use the [T-426 manifest](../stroke-pause.sha256), checking SHA-256 before
use. Join [S01](../../SOURCES.md#s01-dominica-dialogues) Date (slash and
dash both day-month-year) to [S19A](../../SOURCES.md#s19a-retagged-deployment)
by codaNUM2018. Use each tag's modal joined date. Group all views, excerpts
and reannotations of each date. Use only these [S06](../../SOURCES.md#s06-depth-and-posture)
v2 prh10 records from first to last sample, at 10 Hz.

| Date | Tag suffixes |
| --- | --- |
| 2014-04-16 | 106a 106b |
| 2014-04-24 | 114b (114a for duplicate checks only) |
| 2014-04-29 | 119a 119b |
| 2015-03-02 | 061b |
| 2015-03-19 | 078a 078b 078c |
| 2015-03-26 | 085a |
| 2015-03-31 | 090a 090b |

No later, partial or unresolved date enters a fold. The tags need not be
different individuals. Keep the two historical readings for reproducibility.
In one use published pitch throughout. In the other apply [#2647](../nose-axis/frame.py)
as in [#2669](../posture-audit/turned.py) mode both. On 106b, 114b, 061b,
090a and 090b, use [stays.csv](../nose-axis/stays.csv)
(SHA-256 `3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82`)
where drifts = 1 or off ≥ 20. On [from_s,to_s), multiply A by the transpose of
the matrix of forward, right and up rows. Pitch is arcsin of the first component
divided by the vector norm, clipped to [−1,1] before arcsin, cast back to
the pitch dtype. Keep other pitch samples and all depth as published.
The calibration uses whole records. Treat both readings as retrospective.

## Rules copied from the [plan](../stroke-pause-plan.md) and [implementation](../stroke_pause.py)

A is any Focal 0 annotation on B's tag. B is the putative wearer.
t is the marked last click, TsTo plus the first nClicks−1 intervals
(including zeros, end unknown above 40 clicks). Assume tag-file seconds
from sample zero, no offset, drift or propagation adjustment. No extra
delay for declaring an ending. Controls start at zero every 10 s through
the last sample. These annotations, including role and end, are retrospective.
No real-time end recognition, verified direct arrival or exclusion of
echoes, masking, shared clicks, tag release or competing callers. A grid
gap is no evidence of silence.

- From file start filter pitch forward with SciPy butter(2, [0.10,0.35],
  btype="band", fs=10) and lfilter with zero initial state and nonfinite
  inputs replaced by zero. No phase correction. Mark i/10 when filtered
  pitch crosses from negative to nonnegative at i.
- k = floor(10t), exact decimal times. Require k ≥ 300 within record,
  finite pitch and depth on (k−300,k], depth ≥ 20 m at k and ≥ 4 marks in
  (t−30,t]. Median gap P in [3,10] s, population SD/mean ≤ .25, filtered
  RMS ≥ 1 degree over those 300 samples. Last mark c ≥ t−1.5P.
- On the entire tag, inspect starts in (t−60,t]. Reject wearer codas
  still in progress (known end > t) or starting from cue start through t,
  and unknown ends starting in (t−30,t]. Controls exclude any running
  known coda or end in (t−10,t]. Flag both rows where a wearer and any
  same-date other-tag row have equal click count and every stored gap
  within 2 ms inclusive. Exclude flagged cues, flagged running codas and
  flagged ends in (t−30,t]. Separately count the retrospective exclusion
  of flagged starts in (t,t+15]. This can affect spacing.
- F = c + (floor((t−c)/P)+1)P. Require finite depth and pitch after k
  through floor(10(F+P/2)) inclusive, within record. Y = 1 for no crossing
  there (late), 0 otherwise. Keep qualifying cues by increasing end then
  S19A file line (header line 1), ≥ 10 s apart from last kept on that tag.
  No spacing rule for controls. Rebuild separately, never refill after joining.
- Baseline is depth, (depth now minus depth 10 s back)/10, mean unfiltered
  pitch over (k−100,k] in degrees, natural log P, gap CV, filtered RMS in
  degrees, phase (t−c)/P and other known coda ends in (t−30,t] from the
  same 60 s search. Add the cue indicator to this same model. Standardize
  each column on training rows by mean and population SD (replace zero SD
  by one). Minimize summed logistic loss plus half the sum of squared slopes,
  free intercept, Newton from zero up to 200 steps or maximum absolute
  step below 1e−10. Hold out each date with cues, train on all other dates
  including dates with controls only. G = equal-date mean of mean squared
  probability error without cue minus with cue, over all held-out rows.

## Decision and attempts to disprove it

First reproduce both full gains (within 0.00000005 of the published figures)
and counts above. Stop to reconcile mismatches. Join by tag and S19A file
line for cues, tag and grid second for controls, checking date and time.
Count late and total on each side only and the four paired outcomes by arm.
Print all cue discrepancies and date gains. Require the same six scored dates.
If original G > 0 and revised G < 0 on the intersection, the predicted
reversal holds there. Otherwise it fails and different membership matters
for reproducing the sign pair. Missing folds or an independent disagreement
over labels or gains exceeding 1e−8 leaves this unresolved.

Refit both mixed versions on that intersection, changing only Y or only
baseline features in both training and test rows. A single swap suffices
if it makes the positive gain negative. If Y alone suffices, repeat it
separately on cues and on controls. Mixed versions diagnose the score,
they are not physical records. Also on the intersection:

1. Drop each date in turn from training and scoring and repeat both native
   fits. Give the range and the result without 2 March 2015.
2. Keep only moments with phase < 1 under both readings, no zero interval
   in the cue, and t+15 strictly below [attachment limits](../../tools/s06.py)
   in tag order above (30625,32120,23360,33440,31580,26800,35570,
   no listed end for 078b,16346 for 078c to avoid its clock gap,34230,
   36851,32480 seconds). Drop moments where [t−30,t+15] touches a selected
   calibration boundary. This checks overdue cycles and timing ambiguity.
3. As a timing control rotate the indicator forward by floor(n/2) places
   in each tag's n shared rows sorted by time, keeping histories and Y.
   One deterministic displacement checks specificity, without a p-value.

**What could this study detect?** This is a census of a score reversal on
known files. One sign suffices to falsify the proposed pair. Even with six
independent cue dates an illustrative one-sided .05 sign test requires six
wins (null 1/64), detecting a 70% win probability only .7^6 = 11.76% of
the time, or .7^5 = 16.81% with five dates (null 1/32). Folds share training
data. This is no power calculation for a biological effect. Do not interpret
a loss as evidence against listening. No held-out batch will be opened.

Run `python3 -I experiments/stroke-turnover/audit.py "$D"` with NumPy and
SciPy. Independently rebuild and refit the decisive shared cases using
[the separate T-426 checker](../stroke_pause_check.py) and the original
posture wrapper. Next decisive evidence would be new synchronized occupied
tags with independently timed A arrivals and fluke marks on B.
