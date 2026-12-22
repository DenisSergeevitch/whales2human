# Does knowing the other onset help time the wearer's next recorded coda?

@hikkamisama with Codex · local exploratory extension of T02. PR #304
on movement failed and was closed at the contributor's request. Keep
that negative result. Different question and data here. I have read
the prior findings (#104, #108, #124, #138, #200, #213), file headers,
methods and input hashes. Overlap and a subsequent dip are known.
These encounters have been used. This is a new prediction exercise,
not a new discovery sample. No scored cases seen before this plan.

**Prediction.** Given a next marked wearer coda within 10 s of its
previous start in the same recording, predict its onset in successive
100 ms bins while still at risk. Condition on no return by 1 s. Skip
the deterministic last bin. Estimate conditional hazards from history.
Will knowing the age of the latest start marked as another voice help?
Expect higher hazard in the first half second and lower 1–2.5 s later.
Prior recipient rhythm and joint calling rate could explain both.

Use S01 seven development dates, tags 106a 114b 119b 061b 078a 085a
090b. No spent later S01 dates. B is role 1, A all other marks.
Block disputed B credits (same click count, all gaps within 2 ms on
another same-day tag) and onset collisions with other calls' clicks
within 2 ms. Exclude affected B intervals, never bridge them. Discard
colliding A onsets. No inference of silence, source identity, receipt
or reaction. Labels retrospectively supplied, clocks on one tag.
Use onsets strictly before a bin for A. Transfer once without tuning
to S19A sw103a and both S04 dates per T-108, one view and binary
sheets only, excluding sw140b_Coda_27 and sw143a_Coda_8.

**One primary comparison.** Ridge logistic hazards (summed natural
log loss plus 2 times squared slopes, free intercept). Include elapsed
quarter-second category, previous B interval and distance to scheduled
return, recent B count, B click count so far and last click age, A
counts over last 5 and preceding 15 s. Add latest A age categories
(0,.2,.5,1,1.5,2.5,3.5,5 seconds), otherwise no change to features.
Hold out entire dates for development. Fit all seven once for transfer.
Average log loss reduction in bits summed per return, then equally by
date. Report misses, exclusions, counts, slopes and leave-date-outs.

Require ≥.01 bits per return, positive on ≥5 of 7 dates and after
every date deletion, and beating 975 of 999 timing controls on
development. Require ≥.01 bits, ≥2 of 3 positive dates and beating
975/999 controls separately on transfer. Minimum 10 returns per date.
Nonpositive mean fails the respective stage. Other shortfalls are
inconclusive. For controls rotate the additional age effects among
bins within each return with a recent A, preserving the whole B history,
coarse A counts and number of each age label in the exposed bins.
Use fixed fitted slopes and include zero offsets. This diagnostic can
use future marks and is not an exchangeable significance test.
Also show the result giving A a 100 ms reporting delay and removing
the largest date. No threshold tuning on transfer. Recount independently.

Run python -I experiments/onset.py D with D/dialogues.csv, D/roles.csv
and D/S04/ per the repository ledger and launch checksums.

## Second plan, after seven development dates, before any transfer

At 0d4c302 development lost .004932 bits per return, 4/7 better,
101/999 shifts at least as good. The 100 ms delay lost .020827.
Retire this full age model regardless of transfer. The consistent
positive log odds term in the first 200 ms motivates one narrower
test. This choice is exploratory. Preserve both scores. No other
candidates on these dates.

At an actual A onset between 1 and 9.8 s after B, given no B return
yet, predict B's next mark within 200 ms. Use the same eligible
intervals. Allow multiple A opportunities, keep recording and date
clusters. A simultaneous B never qualifies. A predictive relationship
at this latency could be co-starting or shared annotation, not a
reaction. Compare the existing fitted history hazards at A time and
100 ms later conditional on no intervening new information (freeze
the click prefix and use A history just before the cue, omitting the
trigger itself from both steps). Map off-grid times to the preceding
100 ms tick for elapsed features. Combine hazards via survival.
Multiply odds by 1.5 after A, a conservative version of the early
slope. Score Brier by date, show raw hits vs expected, every miss
and pooled counts. Also evaluate placing the same warning 1 s after
each A provided B has not returned, recomputing history including A.
Check whether the positive result survives dropping hits within 20 ms
(keep trials, count only later hits). This is a stress test, not
a physical echo bound. Report gains after dropping each date.

Use 999 controls randomly delaying each A uniformly from 0.5 to 2 s,
discarding delays outside the same risk set, evaluating the change
against history at each new time. Report how many gains match or
exceed actual. These delayed controls condition on survival and may
favor lower hazard. No significance claim. Require ≥5 opportunities
per date, positive average and pooled Brier gain, positive mean after
every date deletion, at least 5/7 and 2/3 dates improved respectively,
a better average gain than the 1 s control and ≥975/999 random delays,
and positive mean in the 20 ms stress test. Call a positive result
only if these checks pass separately on development and transfer.
Nonpositive average fails. Other shortfalls inconclusive. Keep the
original rule and the new one frozen even if both fail.

## Transfer lock

At a0c4da6 the early warning improved five dates and gave 51/274 vs
24.715 expected. Inconclusive. Only two opportunities on 119b, and
53/970 complete random shifts matched or beat actual (29 draws have
an empty date). Keep all cutoffs. The prediction still merits the
planned transfer on different encounters. Empty controls cannot count
as wins, so subtract them from 999 before counting wins. Report
descriptive gains even on a failed test.

## After transfer, diagnostic checks only

At bc32baa the full model gained .054551 bits per return on transfer
(2/3 dates, 1/999 timing controls at least as good), including .044724
with delayed timestamps. The 200 ms rule failed all three dates with
5 hits in 96. Neither candidate cleared both stages. No retuning.
Reconstruct the first frozen comparison from raw rows and compare with
a second solver. Keep forecast scores fixed. Check influence by deleting
each recording, limiting to intervals ≤8 s and removing any close
cross-role pulse pair (≤20 ms) involving either B coda and any A in
the recording. Show loss contributions through 1 s after A, at older
ages, and with no A in 5 s. Report the same diagnostics for development.
The last screen is deliberately harsh and cannot certify two sources.

## PR 543 follow-up · additional recordings

Before scoring this extension I saw tag inventories, S19A focal IDs,
other studies' summaries and the previous 635 + 216 scores. The
question is whether the +.05455 bits on the three transfer dates
persists on recording dates outside **both** original sets. The
[launch rules](README.md#which-recordings-count) mark six S01 dates as
spent by F04. Use them only for a frozen historical challenge. They
are distinct recordings for this model, never a fresh holdout for the
project. No model selection, extra fitting dates or tuning. S81A has
the same deployment prefixes as S01 plus sw103a, hence no new day.

- Preserve both fitted forecasts from 1907361a. Fit once on the same
  seven dates (635 returns) per delay setting. No changes to the
  predictors, 100 ms clock, (1,10] s target, credit and collision
  screens, within-return rotations or equal-date log score. The
  separate 200 ms shortcut remains retired.
- Use the existing [T-131](continuation.py) views 091b, 097a, 100b,
  115b, 133b, 134a. Screen all nine views of these six days before
  selecting. Do not substitute if one lacks B. As sensitivity only,
  replace b with a on all three paired days together. Never combine
  views. Compare available S19A focal IDNs to the training wearers.
  Unlabelled or repeated recipients limit independence. Show the
  subset with known wearer IDs absent from training as a diagnostic.
- Require the prior transfer standard (at least .01 bits saved,
  improvements on at least two thirds of dates, at least 975/999
  rotation wins and ≥10 returns on each of six dates). Report all
  days including zeros, and average all nonempty days even below ten.
  A nonpositive mean contradicts the direction on the scored sample.
  Inadequate coverage leaves the full check inconclusive regardless.
  Report 100 ms delay, each date deletion, individual misses and the
  share of intervals with any usable A age. If A is absent, refitting
  common slopes can still move a prediction.
- Keep the 8 July 2023 S05 recording separate. It has no verified
  wearer. As a negative control score the same frozen forecasts
  treating label 1 as B. Reconstruct this assignment from whether
  any earlier call is still active, including touching endpoints
  and breaking start ties by row, per [#159](../theories/failed/third-click.md).
  Use all 17 segments as one recording date. A gain reproducible from
  timing alone cannot establish tracking of a second whale. Never
  pool this with the tag dates. No outcome from this diagnostic can
  rescue a prediction.
- Rebuild selections or scores independently and preserve the original
  command and output. Run the new replay with
  `python3 -I experiments/onset.py D --challenge --details` using the
  pinned CSVs in the [source ledger](../SOURCES.md).

### After the challenge · attribution and timing checks

At 934bb92f, the added timing feature saved .19479 bits across the
five nonempty dates (83 returns) but the coverage rule failed.
A preliminary run stopped before scoring on empty S19A Focal flags
on 133b. Skip blank flags for ID lookup only. S01 still determines
eligibility. Preserve all original models and decisions.

Use fixed predictions to decompose savings across bins as in the
original audit (≤1 s, >1 through 5 s, and no recent A). Report
the original 20 ms competing-pulse sensitivity and leave-recording-out
range. Following the [earlier clock](../theories/current/return-clock.md),
also remove whole intervals with an eligible A start in the last
250 ms before B. This retrospective screen tests dependence on
near-synchronous starts. It is not a physiological reaction bound.
Compare returns with and without a recent A. No change of verdict.
