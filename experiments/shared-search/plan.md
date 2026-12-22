# After eight search clicks on both tags, will the other whale turn parallel?

2026-12-21 · @Waland2 with OpenAI Codex · exploratory ·
[T-90](../../theories/failed/alignment.md) ·
[#429](https://github.com/DenisSergeevitch/whales2human/pull/429) ·
[#480](https://github.com/DenisSergeevitch/whales2human/pull/480)

Test the very runs normally discarded as duplicate detections. Do
**not** count them as two whales clicking. Suppose A, one of the two
wearers, produced the sequence. Will B point more nearly along A's
present body axis five seconds later than its prior movement predicts?
A common dive or a turn already underway could explain apparent alignment.
Forecast B's own 3D direction, freezing A at issue time. Also ask whether
even choosing the better caller *after seeing each answer* could make the
forecast useful. This upper bound needs neither equal odds nor constant
roles. It cannot establish a caller, direct path or hearing.

## Before scoring

I know the related PRs, the clock disagreement on 091 and T-90's
negative coda result. I inspected documentation, hashes and development
click timing only, including earlier gaps and several match lengths
(5, 6, 8, 10) and tolerances (1–3 ms). Five at 3 ms gave many scattered
lags. Eight at 2 ms gave 461, 448, 0, 436 candidate starts grouped into
3, 4, 0, 3 stretches at 15 s. These choices are exploratory. No sensor
outcomes inspected for this test. No tuning on the later date.

- Use the [Marques supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd#L65-L69)
  `clall.txt` (S429C, SHA-256
  `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`)
  with [S06](../../SOURCES.md#s06-depth-and-posture) v2 prh10.mat
  files per tag, [pins](../inputs.sha256) plus 061c
  `be609b63d2a8ba9a4d7e23b41a7eacd070009fd6d3e4eaf0a24536f62df9caa2`.
  Use [#429's retrospective offsets](https://github.com/lazarevtill/whales2human/blob/bf7fda791578f0b717482478ec27681b58f63890/experiments/next_click.py#L18-L26).
  Add 1870.17, 3833.84, 2466.84, 1449.72 s to the second clock of
  2014-119ab, 2015-061bc, 078ac, 090ab respectively. One pair per
  development date. Freeze code then separately score the already spent
  2015-091ab (+2011.47 s, click clock). No fitting across dates or new
  biological replication.
- Sort distinct times rounded to nearest ns. Match eight consecutive
  marks per tag with starts within 3 s, each gap 0.2–1.5 s on both,
  corresponding gaps within 2 ms. Issue 1 s after the later eighth mark
  on the common clock. Reject a competing match for either start known
  by then. Order by issue, take first then require the next prefix to
  begin after the last issue on **both** tags and ≥5 s between issues.
  Group before thinning, starting a new bout after >15 s between
  successive candidate issues. Check spurious links by moving the second
  clock ±30, ±60, ±90, ±120, ±150 s. A missing match says nothing about
  silence. No rows or waveforms published.
- At each queried instant use the trailing ten 10 Hz samples through
  the floored index. Average depth and unit axes from pitch and heading,
  renormalizing the axis. Respect the [release cuts](../recipient_turn.py).
  Need finite data on both from −260 s to +5 s and one earlier second,
  counting absent follow-up separately. No selection for subsequent
  clicking, turning or depth.

## Compare opposite assignments

For each possible B use five similar earlier moments from 10 to 180 s
back on this pair in 5 s steps. Minimize squared standardized distance,
recent first on ties. Compare the two axes (Euclidean difference / 0.5
each), depths (/100 m), five-second depth changes (/5 m), five-second
axis differences (/0.2) and counts of marks in the last ten seconds
(/10), plus angle between axes (/30°). Add the mean of B's subsequent
five-second vector changes at those five moments to B's current axis
and normalize. Also score persistence.

On a match, rotate that history forecast toward A's current axis by
10% of their angular separation capped at 5° along the shortest arc,
following T-90's scale. No adjustment for parallel or antipodal vectors.
Save = history angular error minus adjusted angular error in degrees.
Report all errors and both choices. Min and max **saving** per event give
bounds under all possible assignments. Average events within bout, bouts
within date and contributing dates equally. Also bound one caller per
bout. Show each date, all date omissions and largest bout omission.

Require ≥3 dates with ≥2 bouts each and ≥20 decisions overall, else
inconclusive. Retire the proposed half-degree improvement if even the
upper bound is <0.5° on development. A candidate needs ≥0.5° at the
lower bound, improvement over persistence and both earlier controls
(shift issue back 15 and 30 s), and positive lower bound after each
date omission. Otherwise inconclusive. Check first per bout, earlier
turn toward A before the prefix, ±10° second heading, ±0.2 s second
sensor timing and the separate April result. None rescues a failure.
A third source or copied annotations could invalidate both assignments.

Run `python -I experiments/shared-search/score.py D` then add `--april`,
with external D holding clall.txt and S06/. Provide `--rows` for misses
by source lines. Independently rebuild matches and scores and keep a
record of decisions before requesting review.

## Implementation before movement scores

[T-610](https://github.com/DenisSergeevitch/whales2human/pull/610).
Use (t−10, t] for counts and the five seconds ending just before
the earlier first mark for the prior-turn check, with the other axis
fixed at that window's start. Turn the forecast toward A using their
forecast-to-A angle. Apply timing and heading checks one at a time.
Compare upper and lower bounds against history and persistence. The
equal-role mean is descriptive. Require the lower bound to beat the
earlier upper bounds for a candidate. No ranking by later turn.
Synthetic sequences checked ties, competing matches and a planted 5°
turn before inspecting any movement on the selected tags.

## Development decision and checks before April

[Frozen program](https://github.com/Waland2/whales2human/commit/223363ecdbf48d82d2821a9e26dbbb4eaabf4388).
158 decisions in ten bouts, three dates. Gain ranged from −1.530154°
to +0.733381° against history. **Inconclusive** because the interval
straddles +0.5°. Best with one caller per bout +0.110076°. Even the
flexible maximum against persistence was +0.339754°. Early by 30 s
gave a higher upper bound (+0.910663° vs history). Keep this verdict.

Additional descriptive checks chosen after those results, before
scoring 091. Apply the unchanged main test to 091 separately.

1. How many within-bout caller changes are needed to reach 0.5°?
   Optimize the weighted sum for every switch budget. Then require
   every qualifying eight, including those skipped for spacing, to
   be from one source each. Prefixes sharing a marked click then need
   the same source. Optimize within those connected sets. A real switch
   inside an unscored prefix can defeat this restriction.
2. Separately test a necessary condition for a switch using the delay
   between each retained eighth pair and the vertical gap at those
   two local marks. In a direct-path scenario put the source ≤12 m
   from its tag, use 1,500 m/s and allow 5 m error in the depth gap,
   2 ms in each measured delay and 50 ppm relative drift. These are
   sensitivity settings, not measured bounds. Check adjacent decisions
   in each bout and count transitions ruled out. Do not infer identity
   from a feasible assignment. Check click depths against sensor depths.
3. Recount with alternative math and locate misses under both roles.
   Check all single-bout deletions and the earlier turn among gains.
   Neither assignments chosen in hindsight nor revised assumptions
   are operational predictions.

Development recount matched all 158. The first budget reaching +0.5°
was 12 changes. The 20 connected sets allowed at most +0.150049°.
The adjacent delay check excluded no switch direction. Before April,
also count the minimum switches *inside* those sets if changes between
sets are free. Inspect individual matches and compare pressure tracks
over the full overlap to check the separate-device premise.

## After the separate April check

[Scorer and recount at replay](https://github.com/Waland2/whales2human/commit/60458bc).
61 decisions in six bouts, −0.491849° to +1.477137° against history.
Here a single assignment per bout could clear 0.5°. First per bout,
even the better assignment lost to persistence on average in each
panel. No change to the verdict. After scoring I checked deletion
effects on first opportunities and on the two equal-role means, and
counted exact copies of all seven gaps. Replays keep the rows and
forecasts fixed. The checker uses full overlapping file seconds for
the pressure contrast, including possible off-animal time.

## Diagnostic after both panels

Crossing two planned comparisons, the best one-caller-per-bout
assignment for the adjusted forecast against persistence still lost
on every date (by 0.487°, 0.557°, 0.509° and 0.137°). This comparison
changes the baseline as well as the adjustment. To isolate them, add
the same capped turn directly to persistence and calculate the same
bounds. Also check the original comparison on the heading and timing
perturbations and with one bout removed. Descriptive only, without new
encounters or a new pass decision.

Direct adjustment cost at least 0.506679° on development for a
constant caller per bout. April allowed a gain of up to 0.559666°.
Enumeration verified the bounds. No changes to the primary predictions.
