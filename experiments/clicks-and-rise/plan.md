# Does a warning of the last click also warn of a rise?

27 December 2026 · @khakhulin with OpenAI Codex · exploratory

[Waland2’s T-3348](../../theories/failed/paired-hunt-pace.md) scored 777
predictions of a click run ending. A speedup on A saved 0.84% of the
two-tag forecast error for B. B's own history did better. On the same
eight dates [@ormeilu](../../theories/failed/within-hunt-warning.md)
attributed 37% of that small saving to timing within paired runs.
**On the five shared Dominica dates I will hold the forecasts fixed
and replace the click-list ending with a rise measured by pressure.**
A warning of a physical change should still help. A warning tied to
list boundaries, common dive stage or movement already underway may fail.

I know both results and their clock and movement reversals. I also read
[#3357](../gaps-before-climb/plan.md) on long gaps and two-minute
depth change, [#3468](../../theories/failed/click-pace-climb.md) on the
wearer's own climb already starting and [#3716](https://github.com/DenisSergeevitch/whales2human/pull/3716)
on return to search after pursuit. None tests the same end forecasts
against continuous pressure. See [listener guide](../../theories/current/listener-summary.md),
[own clock](../../theories/current/own-clock.md) and
[companion stop](../../theories/current/companion-stop.md). I checked
source hashes, field shapes, published scores and prior uses before
this plan. No new pressure labels or scores inspected. No reservation.
All dates and all views reused. This can distinguish two recorded
outcomes on exactly the same predictions, never exclude a response.

## Sources and split

[Inputs](inputs.sha256) relative to the private input directory and
[program, plan and metadata](repo.sha256) relative to the repo at
[2286cbf4](https://github.com/DenisSergeevitch/whales2human/tree/2286cbf46985e95128e7d046feb58d9ac61e2336).
Credit Tiago A. Marques and the original SWSS, Dominica Sperm Whale
Project, Azores and other field and annotation teams for the
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
click lists, supplement f35af43, `clall.txt`. Licence unclear. Keep
rows and individual predictions local. [S06](../../SOURCES.md#s06-depth-and-posture)
is Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen,
Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen (2024),
[Mendeley v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0.
Use only pressure and sample rate. These are the same tags and dives.
Pressure is recorded through gaps in the list. The list's depths and
the continuous trace can share a sensor.

| Date | Prefix | Suffix, seconds added to local click time and inclusive local list screen in seconds | Use |
| --- | --- | --- | --- |
| 2002-09-11 | sw02_254 | a 40164, b 37731, c 38055. Keep common ≥55200 | Earlier forecast only, [S174G](../../SOURCES.md#s174g-gulf-trio) clock |
| 2014-04-29 | sw14_119 | a 0 [697,33363], b 1870.17 [0,31572] | Pressure pair |
| 2015-03-02 | sw15_061 | b 0 [0,26738], c 3833.84 [0,21743] | Pressure pair |
| 2015-03-19 | sw15_078 | a 0 [0,35538], b 1224.22 [642,18930] | Pressure pair. Omit c/d for clock uncertainty |
| 2015-03-31 | sw15_090 | a 0 [0,36851], b 1449.72 [0,32423] | Pressure pair |
| 2015-04-01 | sw15_091 | a 0 [0,31504], b 2011.47 [5373,29500] | Pressure pair, same block as March 31 |
| 2018-05-20 | sw18_140 | a 0, b 2093.46 | Earlier forecast only, overlaps S04 |
| 2021-08-03 | sw21_215 | a 0, b 13570.05 | Earlier forecast only |

Otherwise use whole lists. Use [T-1632 wear screens](../behaviour-labels/deployments.csv)
and [T-429 clocks](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off)
as in [T-3348](../paired-hunt-pace/plan.md). All views of a date
including S01 and S19A stay together. Group March 31 and April 1
through midnight. Leave out whole blocks. Seven original blocks,
four pressure blocks. Whales can recur. There is no new deployment.

## Reissue the forecasts

Follow the [pinned T-3348 rules](../paired-hunt-pace/plan.md) unchanged.

1. Read sss as double seconds, round to integer microseconds ties to
   even. Trim, add offsets and sort. Keep first depth at each time
   including missing. New run at gap ≥480 s. Omit first run per tag.
   Try every ordered A and B within day. In each B run, at each minute
   10 through 60 from its start up to its last mark, take the first B
   mark t within 0 to 5 s inclusive after the tick. Issue then. The
   trigger supplies no depth.
2. For B at r=t, A at r=t−90 s, use the run of the last mark strictly
   before r. For B it must contain t. Require ≥302 earlier marks in
   that run, age r minus start 600 to 3605 s inclusive, last ≤15 s old.
   Let d(j), j=0…5, be depth at the last mark in that run at or before
   r−20−60j s, finite and ≤30 s stale. D is the largest finite depth
   in the run by r−20. Both d(0) ≥200 m. On B require d(0) ≥0.8D and
   d(2)−d(0) <50 m. Require ≥25 m difference between A d(0) and B
   sampled at t−110 by the same rule.
3. L1…L4 are natural logs of median seconds between adjacent marks in
   four consecutive minutes [r−240,r), oldest first. Both ends in
   each bin, retain intervals in [0.25,2.50] s, ≥10 per bin. Reject
   if any five consecutive A marks inside those four minutes with
   four such gaps match five consecutive pre-t B marks in B's run,
   starts within ±2.5 s and each gap within ±2 ms. For grading only
   require the trimmed B list to reach t+1080 s. End E=1 if B's run
   ends by t+600 s. This brackets an absence in the list only.
4. Score probability by mean squared error, lower is better. Weight
   each block one, split equally across unique B tag/run/minute issues,
   and each issue equally across A tags. For each held block fit on
   all other blocks with weighted training means and population SDs
   floored at 1e−9. Logistic loss summed with these weights plus 0.05
   times sum of squared standardized slopes, intercept free. Abstain
   if a training class is missing. No tuning.
5. Own uses B age m in minutes, max(0,m−k) for k=10,20,…,60, d(0),
   D, d(0)/D, d(j)−d(0) for j=1…5, mean seconds from first to last
   in earlier completed runs except first with ≥302 marks (zero if
   none, plus missing indicator) and L1…L4. Both adds A's corresponding
   features, replacing its four logs by their mean. Recent adds A's
   speedup L3−L4 to Both. Displaced instead adds L1−L2.
   Before proceeding require 777 pairs, 708 issues, 194 positives and
   respective losses 0.096694, 0.108139, 0.107229 and 0.108130 within
   0.000001. Keep the held-out predictions, including their signs.

## Follow movement without requiring a later click

Use [#3357's timing and masking](../gaps-before-climb/plan.md),
[#1927's fault list](../pressure-faults/faults.csv) and
[known faults](../../tools/known-faults.md). For the ten pressure tags
read p positive down, fs=10 Hz, first sample at zero. Add 11.23 s to
091a sample times at sensor second 6432 and later. Keep the original
list features including its z as published. No adjustment to click
times. Exclude sensor time outside [on+30,off−30) using the table above,
nonfinite samples and every known pressure fault from one second
before to one second after inclusive. No interpolation or posture.
Work in integer microseconds. At B issue and A reference require full
pressure in the previous 360 seconds on each, then at B only in
[t,t+600). A half-open interval of n seconds must contain 10n valid
samples. Reject windows spanning the 091a gap. Report first loss
and losses by cue sign. Never select by future A clicks or movement.

Let P be median B depth in [t−30,t). Set R=1 if median B depth in
**both** [t+540,t+570) and [t+570,t+600) is at least 100 m shallower
than P. This asks for a substantial net rise that lasts across two
readings by the same horizon, well above the parent's 50 m recent
rise screen. It neither dates an onset nor requires surfacing.
Do not search other depths or horizons.

## Decision and attempts to disprove it

* On identical covered rows reweight as above. Compare all four fixed
  probabilities against E and R. This is a transfer check, with
  possible miscalibration for R. Primary gain is Both minus Recent
  mean squared error. Report all four E/R cells. The change in gain
  is the weighted mean of 2 × (pRecent − pBoth) × (R − E). Identify
  which disagreements matter. Give errors at probability ≥0.5,
  largest losses, date means, leave-one-block-out averages at fixed
  fits and the full distribution of four-block resampled means
  (all 256 ordered samples, central percentile range). Fixed fits
  ignore training uncertainty.
* Fit the **same** four models directly to R on the other pressure
  blocks. Add continuous history to each corresponding tag in its
  model. Use the latest 30 s median depth and the prior eleven
  consecutive 30 s medians minus it, computed before its reference.
  Add absolute difference between the two latest medians to Both
  and its extensions. Compare recent with displaced and own again.
  Test whether B's climb was already underway by restricting evaluation
  at fixed fits to B whose six previous one-minute median depths have
  no step shallower by ≥20 m, including before A's two cue minutes.
* Check assignment by dropping the parent's wide copies (±65 s).
  Repeat at fixed fits without April 1 and with the 091a skip
  correction removed for pressure, comparing common rows. Repeat the
  parent's earlier and later A clocks (±3 s, Gulf ±60 s) with selection,
  A pressure reference and end fits recomputed. Intersect by B tag,
  run, minute and A tag across all three, keeping each original fit.
  Report changed speedup signs. Use the largest block omission too.
* Expect positive fixed gain for R. A nonpositive gain defeats this
  prediction. Require ≥3% relative saving over Both as in #3348,
  better than Own and Displaced, positive gain in every block and
  in the direct movement fit and under the guards above for a useful
  warning. With fewer than three pressure blocks or fewer than ten
  distinct B runs showing R, call the comparison inconclusive.
  Keep the full denominator and report unsupported fits and subsets.
  This audit cannot interpret a negative as evidence of no effect.
* Check issue and pressure cutoffs with synthetic boundary changes.
  Separately reconstruct issue times, past pace contrasts, E and R
  from source, check the frozen gains and fit arithmetic independently.
  Keep detailed ledgers outside git. Replay from this directory with
  `python3 -IB rise.py DATA NEW_OUT` and `python3 -IB audit.py DATA NEW_OUT`.

Separate pressure traces are evidence about tag movement. Click lists
mix detection conventions and can include shared clicks or omit buzzes.
Tags, producers and listeners are distinct. Clocks partly use common
sounds. No waveform sample rate, drift bound, propagation path,
filter delay, masking, clipping, echo separation, exact attachment,
prey or arrival at B can be certified by these tables. The 90 s gap
sets ordering of listed marks under the tested clocks, not hearing.
