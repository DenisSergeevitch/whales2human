# Can the beat predict a later click?

@storozhukkk with OpenAI Codex · 2026-12-22 · [T02](../../theories/current/shared-rhythm.md)

[T-1171](../../theories/current/side-by-side.md) reported a fragile
2.2 ms beat in search clicks. Its phase uses the next A click and its
score squares a fit on the same minute. If the offset is stable for
even a minute, the phase that went with longer gaps on B in the first
half should predict longer gaps on B in the second. The rival is two
independently drifting clocks, with an apparent fit that expires.
[#74](../../theories/current/hawaii-pace.md) tested pace, [#22](../../theories/failed/click-separation.md)
a fixed step in codas and [#1255](https://github.com/DenisSergeevitch/whales2human/pull/1255)
different landers. Here we learn the signed adjustment anew in each minute.

## Previously seen

Exploratory. I have read the prior scores and inspected the manifest,
detector and tracker, without scoring this rule. Use only the three
already scored [S08](../../SOURCES.md#s08-hawaiian-array) encounter tables
by @lemonleks, [digests](../beat-pace.sha256), [files](../beat-clicks.md5).
One group per complete date, including all channels, tracks and views in
F01, #55, #74, #433, #1090 and #1171 where they overlap.

| UTC in 2017, first to last file start | Survey / detections | Minutes | Use |
| --- | --- | ---: | --- |
| July 16 03:30–05:26 | 1706 / 53 | 117 | score |
| September 18 19:06–23:35 | 1706 / 287, 291 | 270 | score |
| October 28 17:38–22:15 | 1705 / 264, 266 | 277 | score |
| July 31–August 1 | 1706 / 121, 123 | 235 | exclude #1171 development encounter together |

No undated files, mixes or reserved encounters. Drop both files around
each non-60 s step on the whole-second table clock, before tracking.
Restart [follow](../beat_pace.py) on every file. This costs history
but avoids joins. No cross-date training or tuning. Repeated whales
unknown. Direction uses array delays independently of the beat. It cannot
prove distinct whales, attachment, direct paths, reception or order at B.
This forecasts **published marks**. Filtering and noise estimation in
the 50 kHz detector use surrounding audio. No live audio claim.

## One forecast per eligible B mark

Use table ticks (10 µs), retain the first mark and those >30 ms from
the preceding raw mark on each track. At second 30 consider tracks
with ≥18 retained marks strictly before 30. Drop pairs whose median
delays then differ by <0.5 ms or where ≥10 of any 12 consecutive gaps
agree within 1.5 ms at any index offset in those histories (echo risk).

* Decide at B mark t. The last five completed gaps of B and of A
  through t must each be within 25% of their respective median, each
  median 300–1200 ms inclusive. Require latest A age 30 ms to 1.25
  A medians and current absolute delay separation ≥0.5 ms. Phase is
  2π times that age divided by A's median. No future A mark.
* Fit on eligible t < 28 s only. At 30 s nominate for each B the
  qualifying A with most fit rows (minimum 12, ties by earliest first
  retained input row). Freeze A, fit and controls. Test at eligible
  t in [30,58) s. Keep both directions but group by date. No substitution.
* Predict time to B's next retained mark, capped at B median + 50 ms
  and floored at median − 50 ms to limit the cost of missed or extra
  detections. No mark by the cap scores at the cap, never as animal
  silence. All horizons fit inside the file and the chosen half.
  Count no mark within 1.5 s separately. No future quality cuts.
* Let y be that time minus B median in ms. Baseline predicts y by
  ridge on an intercept and two past trends (last gap minus own
  median, divided by 20 ms, for A and B). Minimize sum of squared
  errors + 10 times sum of squared slopes. Same pair and local conditions.
  Add a correction fitted to training residuals on centred cos and sin
  of phase, same ridge with penalty 50 and no intercept. Centre future
  predictors at training means. No clipping of predictions.

## Challenge and decision

Compare identical rows. Report mean squared error in ms² by date,
equal-date gain (base minus update), date deletions and wins/losses.
Report the largest gain possible in hindsight by scaling the update
by one common nonnegative number (diagnostic only).

1. Replace A phase throughout by a metronome with A's median gap
   before 30 s and origin at its first mark. Refit the correction,
   keeping eligibility and baseline. Also rotate the fitted phase
   by a uniform angle at test time per pair-minute, 999 draws,
   NumPy default_rng(20261222). Keep centring at the original training
   mean. This breaks orientation across halves while preserving rhythm.
2. Subset test rows separately without refitting or replacing A.
   Check ≥1 ms current and prior separation, ≥100 ms A age, removing
   the most prolific minute across dates (earliest tie), and scoring only next marks within
   ±50 ms with no A mark within 15 ms of that next mark (retrospective).
   Test that deleting later marks leaves decisions unchanged.
3. Plant +10 ms × cos(phase) in y on both halves and refit both models
   on the same rows. This checks sensitivity on the design, not acoustics.

Require ≥100 forecasts from ≥10 distinct minutes on **each** date
and ≥1 ms² equal-date gain on the plant or call it inconclusive.
Keep a candidate only at ≥1 ms² saved on real data (about half the
variance of a 2 ms sinusoid), positive on every date, beating the
metronome and 95th percentile of rotations and positive in each
sensitivity. Otherwise retire this adjustment. Three dates cannot
establish population precision. Recount independently from source
locators. Stop without tuning. Replay with
`python3 -I experiments/past-phase/score.py D` on D/S08K as in
[the parent guide](../README.md#side-by-side), with `--cases` for
all errors. No raw data in the branch.
