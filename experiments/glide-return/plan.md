# Does a first crossing after a coda mark a return to cycling?

27 December 2026 · T01 · @ormeilu with OpenAI Codex (design, code and recount).
Exploratory measurement audit for the [movement guide](../../theories/current/listener-summary.md).

Closest is [#76](../../theories/current/partner-fluke.md) on the same
Dominica pairs of 19 and 31 March and 1 April 2015. If the three positive
crossings on 31 March really pick out returning rhythm, two similar swings
should appear on both raw sensors after low motion, whereas an isolated
knock or smooth drift can raise a centred energy score without repeating.

I know the published 3/5 versus 1.17 expected, the
[30 s fraction](../../theories/failed/partner-strokes.md), [effort](../../theories/current/woken.md),
[late crossings during ongoing cycles](../../theories/current/stroke-pause.md),
[replay](../../theories/failed/stroke-replay.md) and [#3382](https://github.com/DenisSergeevitch/whales2human/pull/3382).
[#3408](https://github.com/DenisSergeevitch/whales2human/pull/3408)
flags prior joint ascent on other openings. [T-3252](../../theories/failed/search-before-strokes.md)
warns about unmatched activity on Norwegian hunts. No search trains here.
I have not scored the new windows. [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and open PRs supplied no fresh paired fluke truth.

## Inputs and retrospective replay

Use only the six sw15_*prh10.mat files below from [S06 v2](../../SOURCES.md#s06-depth-and-posture)
and [S19A](../../SOURCES.md#s19a-retagged-deployment), all pinned in
[stroke-pause.sha256](../stroke-pause.sha256). Group by [date](../../tools/encounters.csv),
including all S01, S19A and S06 alias views, other tags and excerpts.
No fit or holdout. Ignore other rows for scoring. No partial dates.
FORK repeats on both March days. One social unit.

| 2015 date | pair in file order | audit | S06 exclusive end seconds in that order |
| --- | --- | --- | --- |
| Mar 19 | 078a,c | reused development | 35570, 36143 |
| Mar 31 | 090a,b | reused development | 36851, 32480 |
| Apr 1 | 091a,b | spent F04, descriptive | 31520, 29540 |

Use [the #76 implementation](../partner_fluke.py), primary days, no
2014 sensitivity. For each pair, match equal click counts ≥3 with each
corresponding gap (up to 40) differing by <.002 s. In sorted second
minus first TsTo offsets find the first most populated inclusive 2 s
window (≥5), retain offsets within 1 s of its median. Greedy one-to-one
by smallest maximum gap error then absolute deviation from that median
then CSV order. Median positive IPI1–40 excluding 65535 per row, then
median of ≥10 such focal rows per tag excluding double-focal links.
A is focal (1.0), B nonfocal and B's row median within .10 ms of A's
signature and closer to A's than B's. Third candidates for control
exclusion are nonfocal on both and >.10 ms from each on B. Keep partner
starts ≥30 s after last kept per B, chronologically, first always.
This is a fixed audit cohort. The retrospective links and signatures
could not identify A live. No claim about who called or heard it.

Reproduce #76 unchanged. Zero-based nearest even 10 Hz index of B's
TsTo + Duration. Aw third axis (nonfinite to zero), second-order
Butterworth .1–1 Hz bandpass with scipy filtfilt defaults over file,
centred 51-sample RMS ≥ half usable 90th percentile. Finite p and all
Aw, stop 600 samples before final uninterrupted p<1 m if ≥6000 samples
else file length floored to seconds, cap release before subtracting
at 35600 s on 078a and 32485 on 090b. Require usable −30 through +32 s,
depth ≤30 m, no high level −30 through −2 s, <2 m depth increase in
last 10 s. Score any high sample +.1 through +30 s. Mean of ≥10
eligible moments on ±600 s grid every 5 s about index, excluding self
and within 30 s inclusive of any partner or third start (rounded).
Sum these probabilities. This deliberately retains future filtering,
uncorrected axes and release conventions solely to recover the five.

## Independent readout

For each of those five check raw cycles even if attribution fails.
Also screen **all** retained partner episodes at any depth for a
low-motion interval compatible with gliding. S06 index zero = 0 s,
10 Hz verified. Freeze at floor(10 × (B TsTo + Duration + 1 s)),
allowing one second after the listed end. This is an oracle landmark,
not an online end detector. Use the same rule locally on A. No
propagation correction since each row is at its own receiver. Repeat
B readout at ±5 samples as a stress test, not a drift bound.

Apply [known faults](../../tools/known-faults.md). Require finite p and
raw A,M (nonzero vectors) from −30 through +30 s on B and −30 through
decision on caller, within the ends above. Reject windows touching
first 3 s, 3998–4001 s on 078a, 16346 s or later on 078c or spanning
6432 s on 091a (S19A skips with S06, no external click clock).
No angle or whale-frame data in the new readout. Reject for the paired
comparison a link missing from [coda-pairs](../../tools/coda-pairs.md),
any extra focal credit in that connected component, a gap <15 ms or
>41 clicks in either row, and another row on the same tag sharing a
click within 2 ms on either side (TsTo plus cumulative gaps).
Screen entire rows retrospectively. Direct peaks, echoes, clipping,
missing clicks, attachment and inter-tag drift remain unverified.

Normalize each raw three-vector to unit length. For any block remove
a least-squares line per component. Strength = square root of mean
squared residual vector length. Low motion requires acceleration
strength <.02 in both consecutive 5 s blocks ending at decision
(last sample included), about 1.15 degrees for a pure tilt. Check
the same two blocks ending one sample before B's first listed click
and require both low too. Flag A high if either decision block fails.
A low score cannot exclude drift or a slowly developing turn.

Search starts +.1, +1.1, … within 30 s. At each try periods 3 to 8 s
in whole seconds (coarse within the [swing range](../../theories/current/swing.md)).
Require two adjacent complete periods within the horizon. For each
sensor require both strengths ≥.02 and cosine of flattened residuals
≥.5 between periods. Report earliest start, then shortest period.
This dates the first qualifying block, with up to two periods of
confirmation delay. No interpolation across the decision. For the
three #76 positives report how many show this pattern after low motion
and within one period either side of the old crossing (compare absolute
sample indices). Require all three to sustain that reading. Also count
repeats in the 30 s ending immediately before first click. Show both
negative cases. Repeat the post scan replacing each interior sample by
the componentwise median of itself and its two neighbors within the
future before normalization (impact check).

## Earlier matched prediction

On each paired survivor choose one same-tag past control. Shift both
tags and pre-click anchor back 60, 65, …, 600 s together. Require same
coverage, B low screens and A high flag. Exclude controls with a B row
start in (−5,0] s. This only tests listed activity. Require same B depth
side of 2 m and same direction (10 s depth slope from endpoints,
ascending <−.3, descending >.3 m/s, else level). Minimize sum of squared
differences of the following, breaking ties by shorter shift.

- Each tag's decision depth /20 m, current and previous consecutive
  10 s slopes /0.3 m/s, last two acceleration strengths /.02.
- For B include phase as real and imaginary parts on all three axes
  of the last 10 s normalized accelerometer after linear detrending,
  summed against exp(−2πij/50) for j=0…99, divided by 100 × .02.
  This matches amplitude and phase near a five-second cycle even
  where no prior stroke is resolved.
- Each tag's S19A starts in (−30,−5] s, divided by 3.

Abstain without support. Allow reuse and list control indices.
The earlier control's binary repeat is the history prediction. Move it
halfway toward 1 after the listed coda, leaving 1 unchanged. Compare
squared error (history minus updated), equal episodes within date,
then equal dates. Show all misses, repeated controls, omitting each
date, also excluding high A. For a useful lead require positive gain
on every contributing date with ≥2 dates including low A on both,
and positive overall after the median check. Otherwise record loss
or insufficient support. No independent negative inference.

## What could this study detect?

Even ignoring recurring whales, three independent day signs can do
no better than 1/8 one-sided, 1/4 without the largest. A 20 percentage
point rise (one extra crossing per five) cannot meet .05 even with
perfect signs. This audit can resolve the correspondence of individual
crossings, not the absence of a response. No Listener check is available.

On each of the five use the actual #76 threshold. Generate a 90 s
constant vertical trace with a single positive impulse 10 s after its
midpoint of 5, 10, 20 or 40 times that threshold. Count future #76
hits and dual repeats (apply same impulse on x of unit z for both
raw sensors). Also test raw linear drift x=.001 per sample from zero
over 30 s and positive controls x=.06 sin(2πj/P) for two periods
starting at +10.1 s, zero elsewhere, P=30,50,80 samples, both sensors.
These are challenges with known input, not animal false-positive rates.
Recount raw repeats independently with direct least squares.
Run python3 -I experiments/glide-return/run.py D with NumPy and SciPy,
where D contains the pinned S06 and S19A directories.
