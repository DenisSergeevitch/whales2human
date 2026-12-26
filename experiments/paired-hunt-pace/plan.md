# While both tags still list clicks, does one speeding up warn of the other's hunt ending?

26 December 2026 · @Waland2 with OpenAI Codex · exploratory on used dates.

[The movement guide](../../theories/current/listener-summary.md) identifies a warning problem.
In [T-1229](../../theories/current/companion-stop.md) a stop takes eight minutes to recognize.
**On the same eight measured dates as T-1229, a recent shortening of A's search intervals must beat a two-minute older shortening in the same train at forecasting B's last listed click, after allowing for both clocks and movement, to distinguish a timely warning from a shared dive schedule.**
A prey change or detection change could still drive both. This tests a specific forecast, never a biological absence.

[T-2893](../../theories/current/own-clock.md) supplies the own-history rival, refitted here to avoid training on the test days.
[T-3097](../../theories/failed/hunt-gap-timing.md) tested completed **gaps on B**.
[T-775](../../theories/failed/pace-transfer.md) asked if pace followed pace over seconds.
[T-2463](../../theories/current/ascent-descent-click-pace.md) found shorter intervals on ascent in a transit subset, a weak motivation given the [contrary evidence](../../theories/failed/adeon-updown-pace.md).
I read these scores, [T-2528](../../theories/failed/head-start.md), [T-1328](../../theories/current/silence-or-schedule.md),
the source header and clock and attachment records. No paired forecast here has been scored.
Checked the log, open work, [data exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062) and local campaign journal.

## Views and clocks

Use only [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Tiago A. Marques and the field and annotation teams,
including SWSS, the Dominica Sperm Whale Project and the Azores teams. Supplement f35af43, clall.txt,
SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
Unclear licence, local calculations only. No raw rows. Each suffix below is a separate tag.
Seconds added to sss from [T-1229](../companion-stop/plan.md#exact-definitions), [T-429](../../theories/failed/next-click.md)
and [T-996](../../theories/failed/gulf-tag-depth-clock.md).
Brackets are inclusive local attachment screens from [T-1632](../behaviour-labels/deployments.csv)
(blob ae798904cb481f66eba65af4ebf4f6c482e9cdde, [S06](../../SOURCES.md#s06-depth-and-posture)).
Keep its shorter ends despite [#2572](https://github.com/DenisSergeevitch/whales2human/pull/2572).
Otherwise use the whole mark span. These are screens, not proof of attachment.

| Date | Prefix | Suffix, addition and local screen | Reuse and bounds |
| --- | --- | --- | --- |
| 2002-09-11 | sw02_254 | a 40164, b 37731, c 38055 | [S174G](../../SOURCES.md#s174g-gulf-trio) depth clock. Remove all marks earlier than common 55200, one hour after air guns. |
| 2014-04-29 | sw14_119 | a 0 [697,33363], b 1870.17 [0,31572] | S01, S19A, S06, #3330 |
| 2015-03-02 | sw15_061 | b 0 [0,26738], c 3833.84 [0,21743] | same date sources |
| 2015-03-19 | sw15_078 | a 0 [0,35538], b 1224.22 [642,18930] | same. Omit c and d because of c's clock break. |
| 2015-03-31 | sw15_090 | a 0 [0,36851], b 1449.72 [0,32423] | same. T-1229 had only one stop case, excluded from its seven-date score. |
| 2015-04-01 | sw15_091 | a 0 [0,31504], b 2011.47 [5373,29500] | S01, S19A, S06. Use click-to-click offsets throughout. |
| 2018-05-20 | sw18_140 | a 0, b 2093.46 | S04 same date |
| 2021-08-03 | sw21_215 | a 0, b 13570.05 | T-429 and T-1229 |

Bind whole deployments, including any continuation over midnight. Join March 31 with April 1 as one conservative block.
Seven possible blocks, none reserved. Other tags, dates and reannotations supply no rows. #3330 studied coda labels.
Repeated individuals, units and clock estimates from shared sounds can link cases.
No waveform, sample rate, filter delay, reliable drift bounds or verified direct path here.
[The 091a depth series may read 11.23 s late](../../theories/failed/next-click.md).
Use earlier pressure on both roles and omit that whole block in one refit.

## Freeze at an observed B mark

1. Round times in seconds to the nearest microsecond (binary64, ties to even), trim as above, sort within tag,
   first depth in file at ties. Keep all marks including missing depths. New run at a gap ≥480 s.
   For both roles exclude the first run after trimming, with no observed preceding boundary.
   Use all ordered A/B pairs within date. Count time in microseconds after adding the clock constants expressed in integer microseconds. In each B run from the second, take the first mark t
   in each closed 5 s window starting 10, 11, …, 60 minutes after its start. Count attempts only for
   ticks through the run's last mark. This way of finding marks cannot issue across a boundary.
2. B's reference r is t. A's r is t−90 s on the common clock. For each take the run of the last
   mark strictly before r. On B require the issuing mark belongs to this run.
   In the run before r require ≥302 marks, age r minus run start in [600,3605] seconds,
   a mark at most 15 s old. Neither t's depth nor any mark at or after r enters history.
   Use the first observed t only as a trigger. Aging and filtering adapt [T-3097](../recheck-hunt-gap-timing/plan.md).
3. For each tag define d(j) as the depth on its last mark at or before r−20−60j seconds for j=0…5.
   Reject if any missing, outside this run or more than 30 s stale at that sample time.
   D is the largest finite depth in the run through r−20. Both d(0) ≥200 m.
   Require B's d(0) ≥0.8D and d(2)−d(0) <50 m, the early screen from [T-2893](../own-clock/plan.md).
   As evidence for distinct pressure traces require |A d(0) − B depth at t−110 s| ≥25 m,
   same last-mark and 30 s rule. Pressure difference cannot identify a click source.
4. For each tag take four successive disjoint 60 s bins covering [r−240,r), oldest first.
   Use adjacent marks with both ends in the bin and intervals in [0.25,2.50] s.
   Require ≥10 such intervals in **each** bin. Let L1…L4 be natural logs of their median durations.
   The proposed cue is A's L3−L4, positive for a speedup. Its displaced control is A's L1−L2.
5. Reject apparent shared trains. Take any five consecutive A marks entirely in its 240 s window,
   all intervals in [0.25,2.50] s. Reject if five consecutive B marks in B's run before t have a first
   time within 2.5 s inclusive and all corresponding intervals within 0.002 s inclusive.
   Adapted from [T-1229](../companion-stop/plan.md#exact-definitions). This cannot exclude echoes,
   copies with missing clicks, a third whale, or an incorrect clock.
6. **Only after issue**, require B's trimmed list to extend to at least t+1080 s.
   Score 1 if the last mark of B's run is in [t,t+600 s], including t itself, else 0.
   The extra 480 s brackets the gap in this list. No claim of silence, physical departure or continuous coverage.
   Print follow-up exclusions by positive vs nonpositive cue. Keep all misses locally by day, tag, run and minute.

## Rival and score

Fit the following logistic regressions separately on **other blocks**, predicting each held block once.
In each panel weight each block one, split equally over its distinct B issues (tag, run, tick),
then equally over A tags available there. Each ordered pair gets its own prediction.
For each numeric column subtract weighted training mean and divide by weighted training population SD floored at 1e−9.
Minimize summed weighted negative log likelihood plus 0.05 times the sum of squared standardized slopes,
intercept free. No tuning. A fold lacking either outcome in training is unsupported.

- Own. B age in minutes m, max(0,m−k) for k=10,20,30,40,50,60, d(0), D, d(0)/D,
  d(j)−d(0) for j=1…5, mean length in seconds of earlier completed runs with ≥302 marks
  (exclude first, length last minus first, encode none as zero plus a missing indicator), L1…L4.
- Rival. Own plus the same features of A, replacing A's four Ls by their arithmetic mean.
- Recent. Rival plus proposed cue. Expect a positive standardized slope.
- Displaced. Rival plus older cue instead. This keeps both clocks, pressure histories and pooled pace unchanged.

Use equal-block Brier losses with the same weights as training.
Primary gain = 100 × (1 − recent/rival). Report individual dates and blocks,
misses at p ≥0.5, and paired percentile range resampling **whole blocks** equally with replacement,
10,000 draws of the same block count, NumPy default_rng(20261226), linear 2.5% and 97.5%, held predictions fixed.
This measures sensitivity to composition and misses fitting uncertainty. Refit dropping each block in turn.
No inference treating minutes as independent.

### What could this study detect?

This exploratory comparison can resolve whether the **implemented rule** saves 3% of rival error on these
used forecasts, the practical threshold of T-3097, and whether it beats the older change.
With seven possible blocks even six favorable independent fair signs give a one-sided tail of 8/128,
and the fits overlap. Power for a biological response is unknown. No interpretation of an absent listener
response, progress claim or spending of new encounters. Seek fresh paired audio, movement and prey records before that.

Require ≥5 supported blocks and ≥20 distinct B runs, else inconclusive.
Retire this forecast here if gain <3%, it fails to beat displaced, or at most half of fitted cue slopes are positive.
Call it a lead only if it clears all three, the paired lower end exceeds zero,
every block-deletion refit keeps positive gain and each following guard has positive gain with ≥4 blocks and ≥10 B runs.
Otherwise unresolved. Report failures even when other comparisons look better.

- Rebuild and refit twice moving A later and earlier by 60 s in the Gulf and 3 s elsewhere, including the copy test.
  These are stress tests, not verified bounds. The nominal latest A mark precedes t by ≥90 s,
  leaving 30 s under the largest displacement, before any unknown processing or travel.
- Refit keeping only B with every d(j)−d(j−1) <20 m for j=1…5 to test ascent before and during the proposed cue.
- Refit with a wider 65 s copy window at nominal clocks.
- Check the boundary on synthetic marks by changing future data and inserting marks exactly at cutoffs.
  Independently reconstruct the nominal forecasts from the source. No new hypothesis after the score.

## Replay from the repository root

Python 3.12 and NumPy 2.5.5. Direct the detailed local CSV outside the checkout.

```sh
python -I experiments/paired-hunt-pace/score.py "$D/S429C/clall.txt" "$D/paired-issues.csv"
```

### Implementation details frozen before scoring, 26 December

Use calendar order for bootstrap blocks and NumPy integers with replacement on indices starting at zero.
Use every scored block. If any training fold lacks an outcome or fails numerically, leave that panel unsupported.
Apply timing stress after trimming. Shift all A times including its reference history relative to fixed B
(the reference instant on B's clock stays t−90 s). Number trimmed runs from one. In counting exclusions,
consider B first, then A, pressures apart, copy screen and follow-up last. Count one opportunity per A,
but also report distinct B issues. A row with more than one reason for exclusion counts at its first failure.
Print gains and separate hard misses in ordered rows. A held block's rows retain their paired weights for its
score. The two component dates of the joint block can also be displayed separately with weights renormalized
inside each. Each drop refits all remaining folds. The strictly positive cue class is defined before follow-up.
