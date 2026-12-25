# Plan · Does a whale time its next dive by another whale's dive rhythm?

@ildarshidullin-png · agent Claude Code (Claude Fable 5.2) · frozen 2026-12-21,
before any cycle length was compared with the other whale's timing. Parent
tracks [T01](../theories/current/dive-intention.md) and T-339
([#339](https://github.com/DenisSergeevitch/whales2human/pull/339), open).
The PR number replaces `NEW` once the draft exists. It is now [#373](https://github.com/DenisSergeevitch/whales2human/pull/373), track T-373.

## Why this question

T-339 scored feeding buzzes minute by minute on the Norwegian paired tags
and found a link that ran equally forward and backward in time. Its
post hoc section pointed at the dive itself: two pairs dived in step and
one pair stayed half a cycle apart for seven dives. That report named the
next test and did not run it: forecast one whale's next dive start from
the other's rhythm and compare with its own clock.

Two explanations make different predictions.

- **Independent clocks.** Each whale runs its own dive cycle. Two cycles
  of similar length can stay in step for a while and then drift. How far
  ahead or behind the other whale is tells nothing about the length of
  the next cycle.
- **Coupling.** A whale shortens or lengthens its next cycle depending on
  where it stands relative to the other, so that the gap between them is
  held. This is what "diving together" or "taking turns" would require.

## The prediction

| Item | Frozen choice |
| --- | --- |
| Distinction | The time since the other whale's latest dive start, as a fraction of that whale's own recent cycle. This is a movement record. On the tags with click records, the start of a dive is also when regular clicking resumes, which is checked below. No sound is measured at the recipient. |
| Caller and recipient | A is the other separately tagged whale. B is the whale whose next dive start is forecast. Every ordered pair is scored. |
| Prediction time | The start `u` of one of B's dives. |
| Behavior | The length of B's cycle that begins at `u`: minutes until B starts its next dive. |
| Horizon | One dive cycle, typically 30 to 65 minutes. |
| Baseline | B's own clock: the median of its last three cycle lengths, at least two. The outcome `y` is the cycle length minus that value. |
| Expected direction | Under attraction to diving together, a whale that started after the other shortens its cycle and one that started just before the other lengthens it. The fitted form allows any shared shape, so opposite phase is not excluded in advance. |
| Unit of comparison | The deployment date. Cycles within a date are never treated as independent trials. |
| Strongest competing explanation | Independent clocks of similar length, plus slow changes that both whales share, such as a common switch between shallow and deep diving. |

## Who qualifies

Sources, unchanged files, checked by SHA-256 before reading:
[S148M](../SOURCES.md#s148m-norwegian-minute-records)
`Manuscript_mtab_etab.Rd` (`Tag_ID`, `Start_UTC`, `depth_first`, `Session`,
`RC_prop`) and [S160W](../SOURCES.md#s160w-norway-2019-paired-tags)
`Supplementary_data.Rdata` (`datetime`, `ind`, `depth_first`,
`fitBool_baseline`). Baseline means `Session == "Baseline"` or the
baseline mask.

The seven dates with separately tagged whales are 2005-07-18 (sw05_199a,
b, c), 2017-07-01 (sw17_182a, b), 2017-07-05 (sw17_186a, b), 2019-08-29
(sw19_241a, b), 2019-09-02 (sw19_244a, sw19_245a), 2019-09-12 (sw19_254a,
sw19_255b, sw19_255c) and 2019-09-16 (sw19_259a, b). sw19_255d is left out
because its depth sensor failed. The two double deployments are not used.

Definitions, one row per minute on each tag's own grid:

- **Submergence.** A run of consecutive rows with `depth_first ≥ 20 m`
  that follows a row with known depth below 20 m. Its start is the start
  time of its first row.
- **Dive.** A submergence of at least ten rows.
- **B's cycle** `n` runs from dive start `d[n]` to `d[n+1]`. Its length is
  `C[n]` in minutes. It is clean if no depth is missing from the start of
  cycle `n − 2` to `d[n+1]`.
- **A's reference at time `u`.** The latest A submergence start `a ≤ u`
  that either lasted at least ten rows or is still under way at `u`. Both
  conditions can be known at `u`.
- **A's period `T`.** The median of the last three gaps, at least one,
  between A's dive starts that were at least ten minutes old at `u`, so
  that each was already known to be a dive.
- **Phase.** `φ = 2π (u − a) / T`.

A case is eligible when B's cycle `n` is clean with `n ≥ 2`, a reference
and a period exist for A, `u − a ≤ 1.5 T`, and, in the primary analysis,
every row of B's cycle and A's reference row are baseline. A longer gap
means A has left its rhythm or its record has ended, and the case
abstains.

Counted before freezing, from depth and labels only: 144 eligible cases
in the primary analysis (66, 11, 6, 24, 4, 28 and 5 by date in the order
above) and 215 without the baseline requirement.

## Score

Forecast `y` with `c + a sin φ + b cos φ`. Fit `c`, `a` and `b` by least
squares on six dates and predict the seventh. The comparison forecast is
`c` alone, fitted on the same six dates. This keeps any general bias of
the own clock out of the score.

**Skill** = 1 − (sum of squared errors with phase) / (sum of squared
errors without), over all held-out cases. Zero means the other whale's
timing adds nothing. Mean absolute errors and win and loss counts are
reported beside it.

## Comparisons

1. **Shared day (null).** Rotate the caller's whole record by `k` rows,
   `k` uniform on `[30, n − 30]`, one draw per tag, and rebuild every
   case. Each whale keeps its own cycles and both keep the day. Only the
   alignment breaks. 2,000 draws, seed 20261221. One-sided
   `p = (1 + #{null ≥ observed}) / 2001`.
2. **Strangers.** Pair each recipient with every tag of the same file
   recorded at least two days away, moved by whole days to keep clock
   time. Same rules, same held-out-date fit. Report the pooled skill.
3. **Planted coupling (positive control and bound).** Start from a
   shared-day draw. Rebuild B's dive starts one by one with
   `C'[n] = C[n] − k sin φ'[n]`, where `φ'` comes from the rotated caller
   and B's rebuilt start. That is attraction to diving together with a
   largest shift of `k` minutes per cycle. Use `k` in {0, 1, 2, 3, 5, 8,
   12}, 500 draws each. Report mean skill, the detection rate (share above
   the 95th percentile of the null) and the **95% upper bound** `k_up`:
   the smallest grid value such that for it and every larger value the
   observed skill lies below the 5th percentile of the planted skill.

## Decision, fixed now

A date scores if it has at least eight eligible cases.

- **Coupling supported** only if all hold: skill above zero with
  shared-day `p ≤ .01`; at least four dates score and at least two thirds
  of them have positive held-out skill; with each scoring date removed
  the pooled skill stays positive with `p ≤ .05`; the stranger skill is
  below the 95th percentile of the shared-day null.
- **Refuted at 3 minutes** if `k_up ≤ 3` and the detection rate at
  `k = 3` is at least .80. If detection at 3 is lower, the smallest grid
  value with detection ≥ .80 is the sensitivity limit and the refutation
  is stated at that value when `k_up` does not exceed it.
- **Inconclusive** otherwise.

No threshold will be moved after scoring. Any later change is recorded
below with its reason and the earlier score kept.

## Listed in advance, never used for the verdict

- All rows, including sonar and post-exposure periods. A sonar pass can
  reset both whales at once.
- Without the 2005 trio, which supplies 66 of the 144 cases.
- **At surfacing.** Prediction at the first shallow row after one of B's
  dives. Outcome: minutes until B's next dive start minus the median of
  its last three such waits. Same phase, fit and null.
- **Following within three minutes.** For each of B's shallow rows
  between a dive and the next, ask whether B's next dive starts at the
  following row. Compare rows where A's reference began in the last three
  minutes with rows where it did not, within bands of minutes since B
  surfaced (0–1, 2–3, 4–5, 6–8, 9–12, 13–20, over 20), by the
  Mantel–Haenszel risk difference. Also with A's next start in the three
  minutes after B's row, which B cannot have followed.
- Own clock taken as B's last cycle length.
- The fitted `a` and `b` on all cases, as a largest shift in minutes and
  the phase at which the cycle is shortest.
- **Phase locking by pair.** The mean resultant length of `φ` over B's
  dive starts with its shared-day tail. Descriptive.
- **Clicks at the dive start.** On the 2005 and 2017 tags, the share of
  dive starts with `RC_prop > 0` in the start row or the next. This shows
  whether a dive start is audible in principle. It does not show that any
  whale heard it.

## Guards

- All views of one date stay together and each date is held out whole.
- Missing depth is unknown, never shallow.
- Distance between the whales is unknown. T-339 found one 2019 pair more
  than 22 km apart at the moments it could bound. No claim about hearing,
  intent or causation will follow from a positive score.
- A planted shift uses one shape, attraction to diving together. The
  bound holds for that shape only.
- Rotating a record joins its end to its start and can create one odd
  cycle per draw. This affects the null slightly and equally for every
  draw.

## Already seen

For T-339 I saw, on these same recordings: the depth correlation of every
overlapping pair with its rotation tail; for sw19_241a/b, sw19_259a/b and
sw19_254a with sw19_255b the gaps between nearest dive starts, the median
dive length and the median start-to-start time; and every buzz result in
that report. For this plan I counted dives, submergences and eligible
cases by ordered pair and reason, and the number of dive starts with a
known click value. I have not compared any cycle length with the other
whale's phase or timing.

The lag lists already show that the three notable pairs drift by several
minutes from dive to dive. I expect a null or a small effect. The test
is still worth running because it uses every pair instead of the three
that looked interesting, has a stated bound and a positive control, and
holds each date out. All seven dates have been scored for other
forecasts. This is a reanalysis of used recordings and adds no encounter.

## Verify

```sh
python3 -I experiments/dive_phase.py "$D"           # primary and all controls
python3 -I experiments/dive_phase_check.py "$D"     # independent recount
```

`$D` holds the two unchanged source files. The first command prints the
inventory of B's cycles by the first failed check, a table by date
(cases, squared and absolute error with and without phase, wins and
losses, skill), the pooled skill, each comparison and the verdict. The
second is a separate implementation that must reproduce every case count
and both error sums at the primary setting.

## Decision log

1. **Before scoring, with the code written and tested on synthetic clocks
   only.** No real cycle length had been compared with the other whale's
   timing. The draft is [#373](https://github.com/DenisSergeevitch/whales2human/pull/373),
   so the track is T-373.
   - **Coverage rule made explicit.** A case also needs the caller's
     record to cover the prediction time. The plan relied on the
     1.5-period rule to catch a record that had ended, but for a short
     while after the end a stale reference would have passed. The count
     of eligible cases is printed by the scorer and may fall below the
     144 counted for the plan.
   - The following check uses B's rows that are shallower than 20 m and
     requires baseline for B's row and the next. It does not screen the
     caller's rows for baseline.
   - On two synthetic independent clocks the skill was +0.003 with a sine
     coefficient of −0.6 minutes. With a built-in pull of 3 and 8 minutes
     the skill was +0.109 and +0.429 and the sine coefficient −3.1 and
     −9.3. A pull of 5 minutes planted afterwards on independent clocks
     gave +0.218 and −5.2.
   - The caller's reference was checked to ignore the caller's future:
     removing all of its later dives left the reference and the period
     unchanged.

2. **First score, commit `9a93a15`, full draws, nothing changed.**
   137 eligible cases on seven dates (59, 11, 6, 24, 4, 28 and 5), seven
   fewer than the plan's count because of the coverage rule in entry 1.
   Pooled skill −0.0037 against a shared-day null of −0.0141 (SD 0.0215),
   one-sided p = .33. Phase brought the forecast closer in 53 cases and
   took it farther in 84. Four dates score and one has positive held-out
   skill (+0.0005). Strangers −0.0001. The planted pull was detected in
   9.8% of draws at 3 minutes, 18.8% at 5, 44.6% at 8 and 71.2% at 12, so
   no grid value reaches .80 and the upper bound is above the grid. By the
   frozen rule the verdict is **inconclusive**: nothing points to
   coupling, and the test as frozen could not have shown a pull of even
   12 minutes. The reason is visible in the date table. The outcome has a
   standard deviation of 31 minutes overall, and the 2005 date alone has
   a root mean squared error of 47.7 minutes against 5.6 to 14.0 on the
   other six. With squared error pooled over cases, 2005 carries almost
   all of the score. I did not foresee that when freezing the plan.

3. **Independent recount.** [dive_phase_check.py](dive_phase_check.py) was
   written from this plan without reusing the scorer. It walks the rows
   in plain loops and solves its own normal equations. It reproduces the
   inventory by reason on every date, the case counts, both squared-error
   sums, the skill by date and pooled, and the counts of the following
   check (11 of 207 and 202 of 3,222). This checks arithmetic on the same
   recordings.

4. **Post hoc checks, exploratory, behind `--explore`.** Added after the
   first score to learn what the recordings could have shown. None
   changes the frozen verdict.
   - **Size of the outcome by date.** 2005-07-18 carries 96.5% of the
     pooled squared error. Its cycles differ from the own clock by a
     median of 6 minutes but by 97 minutes at the 90th percentile and up
     to 164, because whales there sometimes stopped diving for hours.
   - **Each scoring date weighted equally.** Mean held-out skill −0.128
     against a shared-day null of −0.328 (SD 0.367), p = .35. A planted
     pull is detected in 11.8% of draws at 3 minutes and 74.2% at 12. No
     grid value reaches .80.
   - **Without 2005-07-18** (the subset was listed in advance, its bound
     is new). Skill −0.063 against −0.072 (SD 0.070), p = .50. Detection
     20.8% at 3 minutes, 45.4% at 5, 76.4% at 8 and 93.2% at 12. Upper
     bound 12 minutes.
   - **Planted following for the listed three-minute check.** Remove
     surface rows so that, with a chosen probability, B dives one to
     three minutes after a rotated caller's dive start that falls in its
     time at the surface. Detected in 13.8% of draws at a probability of
     .05, 28.8% at .10, 68.8% at .20, 90.6% at .30 and 100% at .50. The
     observed +0.0004 gives an upper bound of .20.

   Code changes after scoring: the `--explore` section, storage of the
   per-date error sums of each draw, the planted-following function, and
   a guard that prints `n/a` for a phase-locking tail when fewer than 50
   rotated draws have the four cases needed. I added the guard because
   the line for sw19_259a to sw19_259b shows a tail of 1.000 and I
   suspected an empty null. The suspicion was wrong. The guard changes no
   line: every rotation of that caller gives an equal or higher
   concentration than the observed 0.834, because both whales' cycles ran
   close to an hour in those four cases. The output before the
   exploratory section is byte-identical to the first score. No
   threshold, definition, date or exclusion in the plan changed.

5. **Where the result goes.** Inconclusive by the frozen rule, so the
   question stays open under [current theories](../theories/current/dive-phase.md)
   with the evidence gap stated in numbers.

6. **Review of `8a5977b`, 2026-12-21.** @siriusfreak recounted the result
   from this plan and the report without the code, @vezmenov checked the
   2019 cases from the source rows, and @DenisSergeevitch asked that the
   84 misses in 137 cases, the rotated comparison and the seven dates
   stay together. The frozen score, its null and the verdict are
   unchanged and the output before the new section is byte-identical.
   Everything below is post hoc and sits behind `--explore` after a
   `REVIEW` line. Three of my earlier statements are withdrawn.

   - **Withdrawn: "caps following at 20%".** The plan says the following
     check compares "within bands of minutes since B surfaced". The
     scorer also kept each ordered pair as its own stratum. I had not
     noticed the difference, and the recount script compared only the
     counts. With bands only the difference is +0.0066 (p = .29) instead
     of +0.0004 (p = .49), which matches the reviewer's +0.0067, and the
     grid bound of the planted control is .30 instead of .20. Both
     readings are now reported side by side. Neither differs from
     rotated days. The full definitions of the rows and both cues are in
     the report. A variant whose cue counts only starts that lasted ten
     rows gives 11 of 199 against 202 of 3,230.
   - **Withdrawn: the 12-minute bound.** An independent rebuild of the
     planted pull detected 12 minutes in 84% of trials under equal-date
     weighting against 74% here. The figure depends on how rebuilt dive
     starts are placed. This scorer keeps them as exact times and does
     not round them to rows.
   - **Withdrawn: the guard "changes no line".** The phase-locking tail
     for 2019-09-16 rests on 55 of 500 rotated draws and those for the
     2017 pairs on 66 to 181. Another seed can drop below the guard of
     50. The counts are now printed.
   - **Cases that share a cycle.** The 137 cases are 106 distinct
     recipient cycles: 40 of 59 on 2005-07-18 and 16 of 28 on
     2019-09-12. With each cycle weighted once in the fit and in the
     error the skill is −0.0058 (p = .35, 500 rotations).
   - **sw19_254a.** The cruise report
     ([S164F](../SOURCES.md#s164f-double-deployments), Tables 3.1 and
     3.8) assigns it to CEE08 and sw19_255b and sw19_255c to CEE09. It
     was tagged the afternoon before, 52 and 59 km from where the other
     two were tagged. Without the four ordered pairs that include it,
     119 cases remain with a skill of −0.0025 (p = .34), and −0.0061
     (p = .37) with each cycle weighted once.
   - **sw19_255d.** The plan left it out "because its depth sensor
     failed". The source is Table 1, note 2 of Wensveen et al.: the tag
     "suffered a depth sensor failure during the baseline period". The
     file still holds 260 rows from it, 235 of them baseline, with four
     dives of 52 to 58 rows down to 1,547 m. The exclusion was my choice
     and the released rows did not force it. As a caller it adds nine
     cases: skill −0.0039 (p = .34). As a caller and a recipient: 149
     cases, −0.0040 (p = .35).
   - **Counts spelled out.** Strangers: 299 recipient and caller pairs
     were recorded at least two days apart and 198 of them had a case.
     Clicks: the seven 2005 and 2017 tags made 149 dives in all
     sessions, 137 with both click values known, 129 with clicking. That
     137 only happens to equal the number of cases. Among the 57
     distinct dive starts behind the 2005 and 2017 cases, 54 show
     clicking. sw17_186b clicked at 7 of 14 starts.
   - **144 or 145 before the coverage rule.** The reviewer counted 145.
     The extra case appears when a caller submergence cut short by the
     end of its record is treated as still under way. The scorer treats
     it as ended and gives 144. The 137 scored cases do not depend on
     it.
   - **Below the floor.** The two dates with four and five cases do not
     "score" for the consistency rule but do enter the pooled skill,
     which this plan defines over all held-out cases.

   [dive_phase_check.py](dive_phase_check.py) now also recounts the
   distinct cycles by date, the cycle-weighted skill and the bands-only
   following difference, and agrees. No threshold, definition, date or
   exclusion of the frozen analysis changed.
