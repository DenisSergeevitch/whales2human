# A deep coda's length does not tell how long its caller stays down

Stage 3 (Caller) · target check **held** · **failed** (planned test on
reused dates) · @aklto with Claude Code (Opus 5.5) ·
[plan](../experiments/caller-deep-stay-plan.md) ·
[scorer](../experiments/caller_deep_stay.py) ·
[recount](../experiments/caller_deep_stay_recount.py)

**Question.** A tagged sperm whale makes its own coda deeper than 100 m.
Does a property of that coda forecast how long the whale stays down,
measured as the log time until it next reaches 10 m or shallower? It
has to add to what its depth, vertical speed, pitch, horizontal-speed
proxy, time since the surface and maximum depth already say.

**Answer: no detectable gain.** The cue chosen on development dates was
the coda's length (ln of its duration). On the held-out dates its point
estimate made the forecast worse. The interval includes zero, and one
descent on sw103a carries most of the loss (see the post hoc checks
below).

## Design

- **Data.** Wearer codas (`Focal == 1`, at least 5 clicks) come from
  [S19A](../SOURCES.md#s19a-retagged-deployment). Depth and pitch come
  from [S06](../SOURCES.md#s06-depth-and-posture) prh files. Depth
  processing, window ends and both exclusion rules are those of #1937
  ([`caller_dive.py`](../experiments/caller_dive.py)).
- **Split.** The 7 development dates of W02 and the 7 later dates, the
  same split as #1937 (listed in the plan).
- **Candidates.** Three cues: the fast opening (W02), ln coda duration
  and click count. They were ranked by leave-one-date-out on
  development only. ln duration won (mean date gain +0.0117, 4 of 6
  dates). Its frozen coefficient is −0.171: a longer deep coda forecasts
  a shorter stay. The choice and coefficients were committed before the
  held-out run.
- **Model and score.** Ridge least squares. Each excursion (the
  interval between surface visits) counts once. The score is the
  excursion-mean squared error of ln(time to surface).

## Counts

- 407 wearer codas were eligible (deeper than 100 m, at least 5
  clicks). 65 were dropped as a shared click or a cross-tag double
  credit. None was censored.
- Development: 214 codas in 24 excursions on 6 dates. 2014-04-29 drops
  out because all 14 of its deep codas are double-credited between
  sw119a and sw119b, and the imported rule drops both copies.
- Held out: 128 codas in 18 excursions on 5 dates. sw115b and sw134a
  have no deep wearer codas.

## Held-out result (deciding)

| | Squared error of ln R |
|---|---:|
| Intercept only (development mean) | 1.68944 |
| Movement rival | 0.03430 |
| Rival + ln duration | 0.04832 |
| **Gain** | **−0.01402** |

| Date | Excursions | Codas | Gain |
|---|---:|---:|---:|
| 2015-04-01 | 6 | 45 | +0.01290 |
| 2015-04-07 | 1 | 6 | −0.00815 |
| 2015-04-10 | 4 | 30 | −0.01626 |
| 2016-04-12 | 4 | 26 | −0.07637 |
| 2016-05-12 | 3 | 21 | +0.01631 |

- **Uncertainty.** A bootstrap over 16 clusters of overlapping same-date
  excursions (2000 draws, seed 0) gives −0.04440 to +0.00804.
- **Dates.** 2 of 5 dates were positive.
- **Verdict: FAILED** (gain ≤ 0). The separately written recount
  reproduces every number above and the verdict.
- **Not deciding.**
  - Without 2015-04-01 the gain is −0.02748 (12 excursions).
  - On codas not ascending (vz ≥ −0.5 m/s): 100 codas, 13 excursions,
    gain −0.01900.
- **Counterexample.** The largest costs are five long codas on sw103a
  (2016-04-12, lines 3133–3145, 114–143 m), with ln duration +0.15 to
  +0.47, about 1.2–1.6 s. The whale was still descending at about
  +1 m/s and stayed down another ~46 min (2,772–2,801 s). The cue's
  "long coda, short stay" rule wrongly shortened the forecast. The
  largest gains are short codas (ln duration about −1.16, about 0.31 s)
  on sw091b and sw133a. They were also made while descending and were
  followed by long stays (3,014–3,563 s). (Corrected post hoc after
  review: the first version called the sw103a codas short and the
  others long.)

**Post hoc (added after the held-out result).** #1937's review found
that the S19A `TagOnTime` clock is about an hour off on 090a/b and 078a.
It replaced that clock with T-1229's shared-click offsets. With those
offsets for the double-credit rule, development falls to 210 codas.
ln duration is still chosen (+0.0102), and the held-out gain is
−0.01210 (−0.03971 to +0.00808, 2 of 5 dates). The verdict is
unchanged.

## Post hoc after independent review

The checks below were added after the review. Earlier output is
unchanged.

**Leave each held-out date out:**

| Date left out | Gain | Excursions | Dates positive |
|---|---:|---:|---:|
| 2015-04-01 | −0.02748 | 12 | 1/4 |
| 2015-04-07 | −0.01437 | 17 | 2/4 |
| 2015-04-10 | −0.01338 | 14 | 2/4 |
| 2016-04-12 | **+0.00380** | 14 | 2/4 |
| 2016-05-12 | −0.02009 | 15 | 1/4 |

- **Dominant date.** The negative headline depends on 2016-04-12 (sw103a,
  4 excursions). Without that date the gain is +0.0038, but only 2 of 4
  dates are positive, so the pass rule would still not be met.
  **"Worse" is a point estimate. The fair reading is no detectable
  gain.**
- **Same whale.** S19A `Name` shows two whales tagged in both splits:
  TBB (sw119b in development; sw091a and sw097a held out) and JOCASTA
  (sw114b in development; sw133a held out). sw119b contributes no
  development codas. Without the held-out tags of these whales, the gain
  is −0.02201 over 11 excursions. FORK is on development tags only. The
  earlier text claiming FORK spans both splits was wrong.
- **Effective sample.** The codas within an excursion share one outcome,
  so the effective sample is 18 excursions (16 clusters), not 128
  codas. Consecutive excursions of one tag are dives of the same whale
  and are treated as separate.
- **Recount scope.** The recount (written separately, added in the
  result commit after the held-out numbers were known) recomputes:
  - the cue choice;
  - the 214/24 and 128/18 counts;
  - the per-date gains;
  - the bootstrap 2.5th percentile;
  - the verdict of the planned run.

  It does not recount the `--corrected-clock` run, the subsets, the
  leave-one-date-out lines above or the funnel totals. It shares the
  scorer's tag lists and release constants, which come from the plan.
- **Clocks.** The planned run used the `TagOnTime` clock, which was
  already known to be off on 078 and 090. The plan should have used
  T-1229's offsets from the start. With them, `log_dur` is still chosen
  and the verdict is the same. The held-out pairs 091a/b and 100a/b
  were not rechecked. #1937's review found 091a/b agree within 60 s and
  could not check 100a/b. If 100a/b is off, the clusters may be too
  fine.
- **Dates in the plan.** The plan's "seven development dates" became
  six once 2014-04-29 dropped out.

## What this does and does not show

- **The rival left little room.** The movement rival alone leaves a
  squared error of 0.034 on ln R, a typical error of about 20% on the
  time left. A deep
  coda's stage of the dive is almost fixed by depth, vertical speed and
  time since the surface. Any acoustic cue has only a small residual to
  explain, and here ln duration did not explain it on later dates.
- **The dates are reused, so even a pass could not have moved the
  bar.** #876 printed the first call's return time in 18 of the 20
  excursions that #1937 scored on these later dates. The plan names the
  dates as reused but missed that point. Where an excursion is among
  them, a deep coda's time to surface follows from that printed return
  time and the coda's own timing. I did not check excursion by
  excursion how many of my 18 are covered. #1937 drew the same
  conclusion for its test on these dates. Stage 3 "held" was the target. It is not passed, and it
  could not have been on these recordings.
- **Few units.** There are only 18 held-out excursions in 16 clusters.
  Caller identity is not modelled. Two whales (TBB, JOCASTA) are tagged
  in both splits (see above).
- **Room to gain.** With a rival error of 0.034, the test cannot tell
  "the coda carries nothing" apart from "there was almost nothing left
  to forecast".
- **Coverage.** The outcome comes from depth, but annotation decides
  which deep codas exist. Dropping both copies of a double-credited coda
  removed a whole development date.

**Next decisive test.** Record a coda + depth rule in advance and run it
on unreleased tags, with movement as the baseline. #1576 (@egbred)
packages only W02's frozen test for a data holder. A deep-coda rule
would need its own package, or an addition to that one.
A coda cue for the time left at depth needs a rival that is weaker than
dive phase, or more excursions than S19A holds.
