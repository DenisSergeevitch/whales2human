# Does a speed-up at click four predict a lull in a young whale's movement?

20 December 2026 · @Waland2 with OpenAI Codex · exploratory

[W04](../discoveries/fourth-click.md) uses a change in spacing to anticipate
more clicks from A. A young B might briefly reduce movement when that change
occurs. Shared activity, including a lull already underway that makes clicks
easier to detect, could produce the same association. Test the next two
seconds of B's tag motion even when B makes no marked call. This extends
[T-37](../theories/current/entry-motion.md) and
[T-18](../theories/failed/acceleration.md). [#238](https://github.com/DenisSergeevitch/whales2human/pull/238)
and [#287](https://github.com/DenisSergeevitch/whales2human/pull/287) asked
about depth and pitch on overlapping tags.

## What is known

I read earlier reports, inspected roles, pulse fields, opening distributions
(including ratios below .5 and .75) and cross-tag coverage in S19A.
Only two four-click matches on 078a/c and none near the clock offset on
133a/b had neither wearer credited. A same-call age test has too little
support. No motion outcomes computed. No inference of age from sounds.

Use [S-T18 Table 1](../SOURCES.md#s-t18-tag-wearers) for stages and one
[S06 v2](../SOURCES.md#s06-depth-and-posture) tag per date. Five adult females
(114b Jocasta and 119b TBB in 2014, 061b Atwood, 085a Fork and 090a Pinchy
in 2015) supply reference fits, holding out whole dates when testing adults.
Score juvenile male Tweak (078c, 19 March 2015) in development. Freeze code
before a separate replay on presumed first-year female calf J (133b, 12 May
2016, JONAH by date and roster). This date is [spent](README.md#which-recordings-count).
Never tune on it. Exclude all other spent dates. No biological replication or
separation of age from individual, sex, gear and encounter.

## Freeze before scoring

- Use local [S01](../SOURCES.md#s01-dominica-dialogues) arrival times.
  A is a marked non-wearer (Whale >1), B the wearer. Require a unique
  [S19A](../SOURCES.md#s19a-retagged-deployment) counterpart by tag, start
  and first three gaps within 0.01 ms each, also non-wearer with IDN 0
  and Focal 0 (accept known blanks only on 133b). These overlapping
  assignments are retrospective. At least 15 ms per gap, at most 2 s total.
  At arrival four reject any competing mark within 2 ms of any prefix click
  already observed on the tag, or an earlier similar opening (start within
  1 s, all three gaps within 2 ms). Order by decision, then row. Require
  2.6 s between accepted decisions. No inferences from unmarked intervals.
- At click four set x = max(0, 1 − 2g3/(g1+g2)). Half the earlier average
  spacing gives x=.5. Use all such openings, without W04's long-gap screen
  or sharp/mild cut. Stronger shortening predicts less movement in young B.
  On B's file clock take k=floor(time × fs). Read actual fs (12.5 Hz on
  133b). Movement is log RMS Euclidean change between consecutive three-axis
  acceleration samples over two seconds (floor RMS at 1e−6), as in T-37.
  Use differences starting at k+round(.5 fs), for 2 fs steps. Target the
  change from the two seconds ending at k. Check finite history and follow-up,
  stop 30 s before known release flags, keep 133b inside file seconds
  2343–16309 per #238. Count all exclusions and missing outcomes.
- Fit adult ridge regressions with unpenalized intercept, per-training-set
  z scores (constant scale 1), equal adult date weights summing to one,
  penalty .1 on sum of squared slopes. History uses log movement in the
  last three disjoint 2 s windows, depth, pitch, their changes over 2 s
  and 6 s, wearer and other marked starts 10 s before onset, log g1 and
  log g2. Common adds x. Neither fit uses a young outcome. Stage adds
  x log(.8) to Common for young B only. This tests an additional roughly
  10% reduction at x=.5. Compare also no change from recent movement and
  applying the same adjustment on held-out adults.
- Primary score is Common minus Stage mean squared error on log change,
  per date, then equally across the two young dates. At least ten forecasts,
  five with x>0 per young date, and three adult dates with ten forecasts
  each. If covered, nonpositive gain for either young wearer retires this
  rule. A candidate needs ≥2% reduction on average, lower error than History
  and persistence, larger gain than applying the adjustment to adults, and
  the checks below. Otherwise inconclusive. No species-level test.
- Rotate x cyclically within five-minute blocks on each young tag, keeping
  Common fixed to test just the extra adjustment. Enumerate or sample
  9,999 shifts with seed 4104 and add one. Require upper tail ≤.05, positive
  gains after deleting each occupied block, and more gain than using the
  same cue to forecast motion 10 s earlier (diagnostic only). Check the
  age contrast without each adult date. Also report ±.5 s sensor shifts,
  prior movement not already falling, no interleaved marks and plausible
  pulse spacings (all first four in (2,5] ms, no proof of caller).
- Could the size alone defeat this idea? Bound the saving possible in
  hindsight for **any** extra reduction nondecreasing in x, zero at x=0.
  Fit nonnegative isotonic least squares to Common minus actual on each
  young date, pooling ties. Check prefixes of largest x for counterexamples.
  Never substitute this bound for a forecast.

## Recount

From the root, with pinned originals outside the checkout, run
`python -I experiments/stage_lull.py "$D" --cases`, then add `--calf`
for the separate date. Print source rows, contributions and misses.
Independently rebuild decisive scores from the originals and test that
replacing future samples cannot change forecasts. Log any changes here.
A tag arrival does not establish a direct path or hearing. Vibration,
rotation, annotation, clock error and different sample rates all matter.
The next decisive sample needs identified callers and multiple age classes
recorded together with independent movement and clock checks.

## Implementation decisions before motion scoring

Plan [418a3ec](https://github.com/Waland2/whales2human/commit/418a3ec7d3480b99f41acac228959a9335da1289).
The click-only screen left 28 juvenile and 108 calf openings before checking
sensors, with x>0 on 19 and 101. Because almost all calf forecasts change,
also apply the same flat reduction at x=.5 everywhere. Compare with this
simple calibration adjustment before attributing any gain to timing. This
is an additional challenge, no change to the primary decision.

Use nanoseconds rounded per input field, population scales with the same
weights as the loss, S01 starts across the tag, release flags from
[dive.py](dive.py) where available. Exclude earlier copies among valid
non-wearer prefixes completed by decision. Test sensor shifts on the
young tags with the adult fits frozen. For the earlier placebo shift both
motion and prior start counts back 10 s, retaining the acoustic inputs.
Report rotations separately per young date. Also show control performance
on openings linked to a second recorder where attribution can be checked.
For this retrospective check use S19A times on both tags (#295), require
valid first three gaps within 1 ms each, unique modal rounded second of
offset with ≥5 links and a unique focal match both ways in that bin. Count
links at ±1 through ±10 s for comparison. The second tag never adds a trial.

## After development, before the calf

[Scorer](https://github.com/Waland2/whales2human/commit/916c636f69c2201b001aab76b2d1247725f1a647)
and [checker](https://github.com/Waland2/whales2human/commit/fc95f8e8a6f99fba16f0b90a08eac9764b196a0d)
agreed on 983 adult and 28 juvenile cases. Tweak lost .049785 vs Common,
3 wins and 16 losses. All four block deletions lost. The best increasing
reduction saved .003271 in hindsight, entirely at the largest x (1493).
Persistence beat Common (.249254 vs .323492), whose mean prediction
minus outcome was −.339442. Applying the same reduction to persistence
still cost .005724 in a check of the printed cases.

Keep the primary rule. Add that persistence calculation, the bound without
the largest x and a diagnostic for calibration to both dates. Subtract the
mean error separately from Common and the adjusted forecast using each
date's outcomes. This compares residual variances with both intercepts
optimally corrected in hindsight. A benefit here alone cannot be used
prospectively. No tuning, new cutoff or claim of fresh confirmation.

## After both dates

At [5f215ff](https://github.com/Waland2/whales2human/commit/5f215ff94b7f41408fc66ecc2cc430a565153a2e)
the calf replay lost .102205 (15 wins, 86 losses). Even optimal monotone
reductions saved zero. The independent calculation agreed. The rule
failed on both young dates. Keep that verdict. But on the calf applying
the correction to **persistence** saved .007227. On Tweak it cost .005724.

Challenge that apparent rescue on these used cases. Compare to the same
flat x=.5 change on persistence and rotate the correction as before.
Compare residual variances after separate centering and show deletion of
five-minute blocks, also the 10 s earlier windows. Check for sampling-rate
effects on adult-to-young transfer by repeating the fits and scores with
both rates reduced to one step every .4 s. Anchor those steps at k and start
the outcome one such step later. Direct subsampling can alias faster motion.
These are post hoc diagnostics only. Verify forecast inputs against future
sensor replacement. Stop with this test.

## Precision of the rotation check

The persistence comparison gave .316086 vs .323313 for the calf and
.319370 with a flat reduction. The 9,999 draws plus observation gave
522/10,000 at least as good. Keep the simulation. To remove sampling
error near .05, also count **every** shift combination for both calf
comparisons, adding block scores in two halves. This refines the same
diagnostic on one date. The .05 candidate gate applies to the primary
comparison, with no selection decision on the persistence check.

Both implementations found 391,293,632/8,001,504,000 (.04890) on calf
persistence, just below .05, and .05946 for the failed primary adjustment.
Check how stable that descriptive fraction is when each block is omitted,
plus the same ±.5 s shifts and adult comparison for persistence as for
Common. These are robustness checks on the same correction, with no new
prediction or change in verdict.

## Source audit

No primary cue credits a call to a wearer. The history counts nevertheless
distinguish role 1 marks. Following [#5](../theories/failed/latest-gap.md#checking-both-tags),
screen same-date S01 role 1 credits on different tags (equal length ≥2,
every gap within 2 ms). Of 90 disputed rows, some supplied starts for
three 090a training histories. Remove every affected example without replacement
and refit. Keep original scores for comparison. Use whole calls for this
retrospective audit only.

Removing S01 histories at 2095, 2097 and 2262 left 980 adult cases.
Error still rose on both young dates. The persistence check helped each
adult more than the calf. The calf saving reversed with a +.5 s shift.
Retire the extra reduction. The [report](../theories/failed/stage-lull.md)
retains both comparisons, the exact counts and the limits on age.
