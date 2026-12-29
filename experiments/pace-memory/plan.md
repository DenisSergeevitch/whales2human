# Does one hunting track add to the last hour?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory T-1171
[listener forecast](../../theories/current/listener-summary.md).

Closest is [#3363](../../theories/failed/pace-cutoff.md) on the same
three S08 encounters as [#3728](https://github.com/DenisSergeevitch/whales2human/pull/3728).
On those encounters, if B specifically follows a nearby direction,
giving that track's **change** extra weight should beat pooling the
present and past, picking the farthest direction and picking a track
12–90 minutes earlier on exactly the same B decisions.

I read the parent scores, code and example table lines, including
6,758 scores and the loss of 1,119 with stricter detection. No new
comparison scored. Checked LOG, the open queue and
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
[#2574](../../theories/failed/hawaii-neighbour.md) tested spread.
[Shared hour](../../discoveries/shared-hour.md) and its
[correction](../../discoveries/accepted-again.md) motivate older history.
Their Atlantic stations and the Gulf pair in
[#3711](https://github.com/DenisSergeevitch/whales2human/pull/3711)
supply no rows. Even two receivers in one hour can pick up one animal.
Here the array moves. We can test information left after local survey
history, not estimate a fixed site's memory or count different whales.

## Frozen reconstruction

Only the derived data at e7d929b799. NOAA PIFSC HICEAS 2017, prepared for
DCLDE 2022 ([S08](../../SOURCES.md#s08-hawaiian-array)).
Group every channel, overlapping excerpt and annotation by encounter.
No fit, no pooling histories across dates, no July 31 or reserved data.

| UTC date | First minute | Minutes | Detections | Split |
| --- | --- | ---: | --- | --- |
| 2017-07-16 | 03:30 | 117 | 53 | reused |
| 2017-09-18 | 19:06 | 270 | 287, 291 | reused |
| 2017-10-28 | 17:38 | 277 | 264, 266 | reused |

Read @lemonleks's [tracks](../beat-pace-trains.txt), SHA-256
50112dd9cdfe65a34aca2519bd30174d4cd60285252052bb7b546ee0b44fc398.
Date, local integer ID, cumulative sum of 10 µs ticks divided by 100000
in double precision. After the bar, first bin then signed delays in
50 ns units (skip dashes). One array arrival clock, no shift or further
deduplication. Reconstruct @kateryna-che's [levels](../coda-loudness/levels.py)
in filename order per date (slash-separated time delta, delay, hundredths
of dB, cumulate time and divide level by 100 as float64). Verify NumPy
files against [these hashes](../coda-loudness/tables.sha256).
Full includes all marks. Strong keeps only unique exact date/tick level
matches ≥10 dB, retaining original delays and track IDs as in
[#3728](https://github.com/ormeilu/whales2human/blob/e4374afd0d6e6e0fbf824326f1b764e4e068a801/experiments/pace-noise/plan.md).

Use [#3363's prefix](../pace-cutoff/plan.md) in both versions.
For every boundary t = 10(j+1) seconds from table origin, bin j starts
at 10j, ends before t. Use clicks strictly before t. For each completed
gap g starting in j or j−1, take median m of itself and up to five gaps
either side within that prefix. Require .3 < m < 2 seconds and
|g/m − 1| < .25. P per bin is natural log median of ≥5 retained gaps
(average middle two when even). Require ≥18 prefix clicks, both delays
and paces, |D| ≤ .3 where D = P(j) − P(j−1). Verify unchanged history
replacing later clicks with one at t. Retain ordered peers for B whose
absolute mean signed delay difference from B over both bins is ≥.5 ms.
Veto a B-peer copy if at any index shift −25 through 25, ten or more
of twelve consecutive aligned prefix gaps differ by <1.5 ms.
Score y = P_B(j+1) from clicks strictly before t+10 minus P_B(j)
frozen at t. Require y measured and |y| ≤ .3 for the ordinary score.
Check full pair counts 1778/1531/3449 and of those strong survivors
1500/1358/2781, applying all gates again. Stop on mismatch.

## One forecast per B and t

Require ≥2 full peers. Sort by separation then integer ID ascending.
A is first, F last. For history use the above individual eligible tracks
(before pair gates), frozen at their own boundaries. Exclude all IDs
of B and its current peers. In each of two disjoint age bands
[120,720) and [720,5400] seconds before t take the mean of P(j)
over eligible track-boundaries in that band (j local to that boundary).
Require both means. In the older band also require a boundary with
≥2 remaining IDs. Use the latest such boundary and choose O with the
closest two-bin mean delay to B's current two-bin mean (tie smaller ID).
No future windows or centered date means. Old bearings may move with the
ship. O is a time control, not a reconstruction of physical position.

Use arithmetic means. C is mean current P of B's peers, H the average
of C and the two historical means. M is mean current peer D.
R is O's D less the mean D of all remaining IDs at O's boundary.
Forecast changes in natural log seconds as follows.

* Own = −D_B/2 (repeat the average of B's two paces).
* Scene = Own + .05(H − P_B) + .05 M.
* Near, Far = Scene + .05(D_A − M), or + .05(D_F − M).
* Old = Scene + .05 R.

Thus Near gives A the whole follow term instead of spreading it across
peers. Five percent probes the scale discussed in
[Side by side](../../theories/current/side-by-side.md), not a fitted
coefficient. The gap term is a common small adjustment for shared state.
Positive D means slowing. Test a directional prediction even if B
already changed, with the same own-history term throughout.

## Coverage, scores and limits

Keep all full forecasts before observing y. The common sample requires
a full score, every original B-peer pair still eligible with strong clicks
and a strong score. No replacement peers. On it score full and strong
versions separately (recompute current P, D and y, freeze earlier bands,
O and R to isolate current detection). Also score full on all ordinary
scores and on those lost to this filter. Count missing, jumps and losses
by sign of full D_A (<0 versus other). Print worse Near cases against
Scene and largest extra squared error per date, with every case on request.

Report date means of squared error, then weight dates equally.
Gain = Scene error minus Near error. Require mean gain ≥1% of mean
Scene error (a practical screen following #2574), Near lower than
Own, Far and Old overall and lower than Scene on each date, in full
ordinary and both common comparisons. Show one-date omissions.
Retire this rule on a miss, unsupported if a required date is empty.
For an unselected lead also require positive worst-case gain below.

Bound mean gains over **all issued** full forecasts for a target clipped
to [−.3,.3]. Keep measured jumps at the clipped endpoints. For missing
y take the smaller and larger of (y−Scene)² − (y−Near)² at the two
endpoints (linear in y). Repeat hiding even known outcomes for every
case outside common support, keeping full forecasts. These are sensitivity
ranges conditional on a bounded latent pace, never assigning silence.
Missingness can depend on masking or the response. No inference about
outcomes for histories that never qualified.

### What could this study detect?

This audits the ranking and whether coverage alone leaves its sign open.
Three independent fair signs would give at best 1/8 one-sided, 1/4
without the busiest date. No sample here can establish a population
absence. There is no power claim or fresh Listener check. Array delays
support different directions only. The 50 kHz analysis and archived
tracker may use later evidence for selection. The July front-phone
[fault](../../tools/known-faults.md) cannot be resolved from these
tables, so show the result without July. Splits, echoes, wrong species,
common noise, drifting delays, filter lag, B's earlier motion and travel
times are unresolved. No identified recipient or arrival order is scored.

Replay from root with Python 3.12 and NumPy 2.3.5:
`python3 -I experiments/pace-memory/score.py` (optional `--cases`)
and `python3 -I experiments/pace-memory/check.py` for an independent
reconstruction of full forecasts. No manual decisions.

### 27 December, after the first score

The [draft](https://github.com/DenisSergeevitch/whales2human/pull/3766)
lost 0.064549% on 1,882 outcomes but gained 0.021311% on 1,329 of
them without changing any measurements. The separate reconstruction
agrees on all five full errors. Keep the decision. Two descriptive
checks to interpret that sign change and the time control, no refitting:

1. Drop each single scored B time in turn, recompute its date's mean,
   then average dates. Report the range of gains for full, common and
   strong. This measures leverage, not independent sampling.
2. On the same 1,882 outcomes compare Scene with H replaced by C alone
   and with H replaced by the mean of C and the recent band, leaving
   M intact. Also give the median and maximum age of O and count O
   exactly 720 s back. Earlier individual tracks might mostly represent
   the edge of the window.

Run the same two commands. The first commit with code preserves the
original output. No change to eligibility, thresholds or interpretation.
