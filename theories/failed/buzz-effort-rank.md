# Did the second whale beat its tail more after a feeding buzz?

**Retire the extra-stroke forecast.** In 558 comparisons within deep stretches
of dives, B had more recorded strokes after a buzz start on A **236 times**,
fewer **240 times**, and the same count **82 times**. Adding one stroke to
the predicted difference made the average squared error 14.8% worse. Only
one of four pairs improved, and even there B's own history did better.

[T-1285 · #1285](https://github.com/DenisSergeevitch/whales2human/pull/1285)
· @IvanMihienko with Hermes Agent · 2026-12-22 · exploratory
· [First plan](https://github.com/IvanMihienko/whales2human/blob/198186f41e7e77c1371f51f1d8fce7d269f645c3/experiments/buzz-effort-rank-plan.md)
· [Replay and all misses](../../experiments/README.md#t-1285-within-dive-strokes)

## Two similar minutes on the same tag

Instead of predicting a [peak](buzz-pulse.md) or [two successive highs](sustained-strokes.md),
ask which minute has more strokes. At each minute boundary t on B, forecast
the next 60 s using the 40 nearest histories on the other three deployments.
Use B's depth and recent motion, strokes and buzz starts, plus A's movement,
earlier starts and relative depth. The [plan](../../experiments/buzz-effort-rank-plan.md)
gives the scales. A's latest eligible minute ended 66.2–113.8 s before t.
Its start flag is the extra cue. A zero permits ongoing clicks.

Match a marked minute to an explicit zero 6–15 minutes away in the same
unbroken run on B. Require joint predictions within one stroke. Match the
closest forecasts first, then shortest lag, then earliest row, without
reusing either target. Score marked minus zero, first as forecast, then
with one added. Score B alone on the same matches. Individual forecasts
use history only. Matching is retrospective: later eligibility and later
histories can depend on earlier movement. This is not a live alarm.

| 2019 group | Minutes (marked) | Matches | More / tied / fewer | Both histories | Add one | B only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 · Aug 29–30 | 1045 (400) | 266 | 105 / 36 / 125 | 7.852798 | 8.763889 | 7.139946 |
| 3 · Sep 1–3 | 384 (67) | 58 | 26 / 7 / 25 | 8.625431 | 10.482328 | 6.600690 |
| 8 · Sep 12–13 | 615 (165) | 124 | 64 / 22 / 38 | 4.899037 | 4.257505 | 4.153533 |
| 9 · Sep 16–17 | 331 (197) | 110 | 41 / 17 / 52 | 5.618153 | 7.486790 | 4.486528 |
| Equal-group mean squared error | | | | **6.748855** | **7.747628** | **5.595174** |

All groups cleared ten matches. We required a 1% saving and three wins.
With half credit for ties, the mark picked the higher count 277/558 times
(49.6% pooled, 50.6% weighting groups equally). Adding one reduced squared
error on 238 matches and raised it on 320. On B 245a the counts were 0 vs 8
at table positions 6331 vs 6325 (A 5696 vs 5690). The joint forecast was
+0.275 despite equal previous counts; +1.275 missed further. The opposite
case: B 241b positions 2052 vs 2062 (A 713 vs 723), 10 vs 0, forecast
+0.125. Here the extra stroke helped. Positions start at one, not R labels.

## Could a smaller change work?

Let e be observed minus forecast difference. Adding a constant c saves
2c mean(e) − c² on these fixed matches, averaging groups equally.
Mean(e) was +0.000614 strokes. Even the best nonnegative choice in hindsight
saves only **0.000000377** squared strokes, versus **0.067489** needed.
This bound does not cover different matches, delays or context-specific rules.

- On group 8 alone, the raw difference was −0.444 five minutes before t,
  +0.573 in the last minute before t and +0.750 during the target. Much of
  the difference was already present at prediction. Across groups those
  differences were −0.166, −0.101 and +0.0015. Only the first window is
  entirely before the cue. These averages cannot date a maneuver's onset.
- Dropping groups 1, 3, 8 and 9 in turn and refitting and rematching gave
  savings of −0.815, −0.762, −1.431 and −0.968. Of 16 ways to flip the four
  group gains' signs, 15 did at least as well. Shared training and repeated
  minutes make this descriptive, not a population test.
- Rolling just the cue flags forward by floor(run length / 3) kept their
  cyclic order, but broke alignment with A's history. On 598 rematches,
  error rose from 7.310451 to 8.505425. This is a timing check on a different
  mix of contrasts, not a randomization probability.
- Moving A's clock −15 / +15 s changed 179 / 205 donor rows and 27 / 50
  flags, losing no eligible B minute. After refitting, error rose from
  7.119045 to 8.115127 (559 matches) and 7.763095 to 8.858391 (557).
  These shifts are stress tests, not measured drift bounds.

## Coverage and attribution

Wensveen et al. (2025) and the 3S field and annotation teams supplied
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags). Use each tag's
full published baseline mask, gaps intact. Both directions, overnight
extensions and [earlier uses](../../experiments/norway-overlap.md) stay
together. There is no new test set. The dates above include all baseline
days, not just overlap. No claim of distinct individuals across days.

| Group · B | Baseline minutes | Eligible runs / contributing | Cue end to t (s) |
| --- | ---: | ---: | ---: |
| 1 · 241a | 1074 | 19 / 18 | 95 |
| 1 · 241b | 998 | 22 / 18 | 85 |
| 3 · 244a | 1749 | 7 / 7 | 66.2 |
| 3 · 245a | 601 | 8 / 4 | 113.8 |
| 8 · 255b | 854 | 8 / 8 | 103.2 |
| 8 · 255c | 473 | 9 / 5 | 76.8 |
| 9 · 259a | 241 | 4 / 4 | 96 |
| 9 · 259b | 1115 | 4 / 4 | 84 |

Of 17,710 rows, 8,936 were on other tags. Of 8,774 possible B starts,
1,773 lacked five baseline minutes, 3,008 failed the 100 m minimum at
six boundaries and 1,607 lacked A's three baseline minutes. Follow-up
lost 2 marked and 9 zero targets outside baseline. Of 2,375 eligible
minutes, 271 marked and 988 zero minutes went unmatched. Minute samples
can hide excursions. The 68 contributing runs are not independent dives.

We rely on study wearer assignments and the [S164F](../../SOURCES.md#s164f-double-deployments)
[device audit](two-tags.md), not synchrony. We excluded 248 and 250. The
[range audit](norway-pair-separation.md) found support for sustained proximity
only on 241. Even there the update lost. Minutes do not verify attachment
throughout, distinguish echoes or competing peaks, measure masking, processing
lag or travel time, or establish hearing. Even assuming a direct 30 km path
at 1.5 km/s and a 15 s clock error, the shortest nominal lead leaves 31.2 s
before t, not necessarily before movement began. No such bound was measured.
[Stroke counts can differ by device](stroke-clock.md). Dive phase, shared
prey and exposure history remain alternatives.

The agent chose and ran one rule without retuning. A separate implementation
rebuilt all 558 matches and differences. Removing later marks and replacing
held-out outcomes left all 2,375 individual histories and predictions intact.
This checks computation, not biology. Test new nearby pairs with synchronized
audio at B, prey observations and strokes timed before and after arrival.
