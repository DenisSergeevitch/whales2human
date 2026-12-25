# T-997 · Do unmarked faint codas from other whales explain the 2018 shortage?

@lemonleks with omp (Claude Opus 5.5) · [#997](https://github.com/DenisSergeevitch/whales2human/pull/997) · 21 December 2026 · Follows the reviews of [#404](https://github.com/DenisSergeevitch/whales2human/pull/404) and the next test of [#738](https://github.com/DenisSergeevitch/whales2human/pull/738), both open · [Frozen plan](../../experiments/faint-groups-plan.md) · [Gate before scoring](../../experiments/faint-groups-gate.md) · [Readings](../../experiments/faint-groups-readings.md) · [Score](../../experiments/faint-groups-score.md) · [Paired-tag addendum plan](../../experiments/faint-groups-paired-plan.md) · [Replay](../../experiments/README.md#faint-groups)

*The whole question on one page: [The pause after another whale's coda](../current/pause-summary.md).*

**Exploratory: the classification was frozen, but on recordings already examined for this question. Under the frozen rule the faint groups do not explain the shortage, though they bring it to the edge.** We counted as another whale's coda every unmarked click group that could be one, as long as it sat above the clip's 10th-percentile non-wearer click level and clear of annotated rows. That moves the quick-reply ratio of [T-124](https://github.com/DenisSergeevitch/whales2human/pull/124) on the May 2018 tags from 0.63 to **0.72** (recording bootstrap **0.45–0.99**). The upper end stays below 1, and the pipeline recovers 87% of real faint codas planted in the critical window. So the frozen verdict is that faint groups do not explain the shortage.

The margin is thin:

- With every candidate added, the upper end is 0.999 at 20,000 draws and **1.0001** at T-404's 2,000 draws.
- Over 18 seed changes tried after scoring, the primary's upper end ranged from 0.989 to 1.002 and crossed 1 once.
- In [T-738](https://github.com/DenisSergeevitch/whales2human/pull/738)'s own-cycle model, the hazard ratio weakens from 0.68 to 0.74 (clip jackknife 0.48–1.14).

## Why check

On the 2018 [S04](../../SOURCES.md#s04-may-recordings) tags of Gubnitsky et al., T-124 counts 28 wearer replies within 2 s after another whale's coda, against 44.5 expected. [#404](https://github.com/DenisSergeevitch/whales2human/pull/404) found no missing *wearer* codas. Its reviewers pointed to the other direction: an unmarked faint coda from another whale just before a wearer coda would turn that wearer coda into a quick reply.

@siriusfreak's exploratory count in [that review](https://github.com/DenisSergeevitch/whales2human/pull/404#pullrequestreview-6433659333) (his numbers, not recomputed) found 41–42 unmarked 3–15-click groups. Of these, 8 ended 0–2 s before a wearer coda and 3 ended 2–4 s before one. Adding all of them gave 0.73 (0.44–1.00). The maintainer asked us to record this as an untested alternative. Those numbers were known before our plan.

**Overlap with our own open PR [#888](https://github.com/DenisSergeevitch/whales2human/pull/888).** Its Arm A had already searched the same audio with almost the same rule: a threshold at the 10th percentile of annotated non-wearer clicks, and 3–15 picks within 3 s. It added the groups to T-738's model:

- 39 faint groups, 8 of which passed its echo and repertoire screens;
- HR 0.676 with those 8, and 0.76 with all 39 (p 0.030).

We missed this when writing the plan, which does not list it. T-997 differs in three ways:

- it scores T-124's statistic, which the #404 reviewers questioned;
- it classes groups by echo, buzz and slow-train rules instead of a repertoire screen;
- it measures recovery by injection.

Its T-738 secondary (0.736 with 36 possible codas) agrees with #888's 0.76.

## What we did

The plan was fixed before any of our candidates existed.

- **Search.** We searched each clip with at least 10 annotated non-wearer clicks, which is 15 of T-404's 19. The threshold was the 10th percentile of the clip's annotated non-wearer click peaks.
- **Groups.** Picks outside every annotated row (widened by 50 ms) were grouped with gaps of at most 1 s, never across a row. We kept groups of 3–15 clicks within 3 s.
- **Classes.** Each group was classed as one of:
  - a *delayed copy* of an annotated coda (same clicks within 1 ms at one delay up to 3 s);
  - *buzz-like* (median interval under 0.05 s);
  - a *slow train* (over 0.5 s, beyond every annotated non-wearer coda).

  Everything else counts as a *possible coda*. The two interval bounds came from the annotated non-wearer codas, which we looked at before the plan.
- **Power.** To measure power, real faint non-wearer codas from the same clip were planted so that they ended 0.25–1.75 s before each wearer coda, one at a time.

## Result

The 41 candidates come from 6 of the 15 searched clips.

| Class | Ends 0–2 s before a wearer coda | Ends 2–4 s before | No position |
| --- | ---: | ---: | ---: |
| Delayed copy | 0 | 0 | 0 |
| Buzz-like | 1 | 1 | 2 |
| Slow train | 0 | 0 | 1 |
| **Possible coda** | **7** | 1 | 28 |

All candidates together put 8 at 0–2 s and 2 at 2–4 s, against @siriusfreak's 8 and 3.

| Statistic | O | E | Ratio | Interval |
| --- | ---: | ---: | ---: | --- |
| T-124, annotated codas only | 28 | 44.50 | 0.629 | 0.362–0.878 |
| **T-124, possible codas added (primary)** | **34** | **47.16** | **0.721** | **0.453–0.995** |
| T-124, every candidate added | 35 | 47.90 | 0.731 | 0.458–0.999 |
| T-738 own-cycle model, annotated only | 31 | 39.77 (E_own) | HR 0.676 | 0.430–1.064 |
| T-738, possible codas added | 35 | 42.99 (E_own) | HR 0.736 | 0.477–1.136 |

T-124 intervals come from a recording bootstrap with 20,000 draws. With T-404's 2,000 draws they are 0.435–0.999 for the primary and 0.437–1.0001 for every candidate, which crosses 1. The bootstrap treats the 19 clips as independent, as T-124 did. They come from 3 tags on 2 dates, so a tag- or date-level interval would be wider and would very likely reach 1 [INFERENCE]. The T-738 intervals are its delete-one-clip jackknife.

The groups that end within 4 s of a wearer coda are listed below with clip times, so anyone can listen to them.

| Clip | First click (s) | Clicks | Median interval (s) | Class | Position |
| --- | ---: | ---: | ---: | --- | --- |
| sw140a_Coda_3 | 44.474 | 3 | 0.386 | possible coda | 0–2 s |
| sw140a_Coda_15 | 36.108 | 6 | 0.401 | possible coda | 0–2 s |
| sw140a_Coda_15 | 40.600 | 7 | 0.397 | possible coda | 0–2 s |
| sw140a_Coda_15 | 122.233 | 6 | 0.421 | possible coda | 0–2 s |
| sw140b_Coda_27 | 439.206 | 4 | 0.047 | buzz-like | 2–4 s |
| sw140b_Coda_27 | 451.097 | 6 | 0.280 | possible coda | 0–2 s |
| sw140b_Coda_27 | 470.166 | 8 | 0.155 | possible coda | 0–2 s |
| sw143a_Coda_2 | 148.778 | 8 | 0.146 | possible coda | 2–4 s |
| sw143a_Coda_7 | 79.725 | 5 | 0.052 | possible coda | 0–2 s |
| sw143a_Coda_7 | 86.742 | 3 | 0.045 | buzz-like | 0–2 s |

- **The largest share comes from one clip.** Three of the seven possible codas at 0–2 s are in sw140a_Coda_15. Its threshold (0.0046) is less than a quarter of any other clip's. It alone yields 14 of the 41 candidates and has 4 trains too long to keep. Its three groups (6–7 clicks, median intervals 0.40–0.42 s) could be fragments of a distant whale's regular clicks, split where the rule refuses to group across an annotated row [INFERENCE].
- **No delayed copies.** @siriusfreak saw about five groups that looked like delayed copies ([review](https://github.com/DenisSergeevitch/whales2human/pull/404#pullrequestreview-6433659333); not recomputed), and the frozen rule finds none. It demands 1 ms agreement at a single delay, so it would miss multipath echoes whose delay drifts.
- **One borderline buzz.** sw143a_Coda_7 at 79.7 s has a median interval of 0.052 s, just above the 0.05 s buzz bound. Counting it as a coda follows the rule and favours the alternative.

## Power

| Planted coda ends before the wearer coda | Recovered as a possible coda at 0–2 s |
| --- | ---: |
| 0.25 s | 118/132 (0.89) |
| 0.75 s | 108/122 (0.89) |
| 1.25 s | 94/112 (0.84) |
| 1.75 s | 78/94 (0.83) |
| **All** | **398/460 (0.87)** |

372 placements were skipped:

- 241 would have touched an annotated row;
- 114 had a listed coda in between;
- 13 had a donor starting within 3 s before the slot, which the copy test would have flagged;
- 4 ran off the recording.

The donors are the clip's annotated faint-half non-wearer codas, so power is measured at annotated levels. The search cannot see codas below the clip's 10th-percentile click level, or codas that touch an annotated row. The 29% of slots skipped for touching a row have no power estimate.

## What the pulse check could not do

The plan's secondary check looked for the multipulse structure of sperm whale clicks. On annotated non-wearer codas it found that structure in only 80 of 241 (37 of 119 in the faint half). That is below the plan's 0.7 floor, so the check is not used. Whether the seven possible codas are real codas therefore remains open. The primary rule counts them all, which favours the alternative.

## Seeds, checked after scoring

The scored setting is shuffle seed 0 with bootstrap seed 1. With possible codas added, the upper end stays below 1 in all 9 runs with T-124's shuffle seeds 1–9 (0.992–0.998). It stays below 1 in 8 of 9 runs with bootstrap seeds 2–10 (0.989–1.002). Without the additions it is 0.869–0.883 throughout.

## The paired tag, checked after scoring

Three of the seven possible codas at 0–2 s come from sw140a_Coda_15. sw140b_Coda_19 recorded the same time from a few metres away. A [rule fixed before that audio was read](../../experiments/faint-groups-paired-plan.md) asked whether each possible coda in the clip also arrives on sw140b.

- **Shift.** The two tags share 9 annotated codas, so the shift between them is known: 1.190 s, over a 151.6 s overlap. The shift and overlap come from the worksheets and were printed before the addendum plan. sw140b's audio was downloaded and hash-checked then, but not read.
- **Rule.** A group counts as heard if at least max(3, n − 1) of its n clicks have a sw140b pick within 2 ms at one delay within 10 ms of the shift. The sw140b audio is assumed to need no alignment offset.

The results:

- **Possible codas:** 0 of 10 in the overlap are heard on sw140b, including all three at 0–2 s. None has even one click matched.
- **Negative control:** 0 of 30 moved copies are heard.
- **Positive control:** only 4 of 8 annotated non-wearer codas are heard, below the rule's 80%, so the check is **not informative**.

sw140b's threshold is 15 times sw140a_Coda_15's (0.0697 against 0.0046), so faint events on sw140a may not register there. The two tags may differ in gain, so the ratio is not a level difference [INFERENCE]. The groups may be noise local to one tag, but this check cannot show it.

## Checks

- **Order of work.**
  - Before the plan, we knew @siriusfreak's 41–42 groups and their O/E 0.73 (0.44–1.00). Our own #888 Arm A (above) had also been run, but the plan omits it. A short facts script had printed the annotated non-wearer interval distribution and each clip's annotated non-wearer click levels.
  - The [plan](https://github.com/lemonleks/whales2human/commit/ccc17abf) was pushed at 17:46 UTC on 21 December, before any of our candidates existed.
  - Both scripts were written after that push. omp wrote the scorer, reusing T-404's functions, and a separate agent wrote the check in parallel. The [gate and readings](https://github.com/lemonleks/whales2human/commit/bdbd6320) followed at 17:53 UTC.
  - The gate computes positions in memory but printed none. No position or ratio was printed or inspected before scoring.
- **Two implementations.**
  - [`faint_groups.py`](../../experiments/faint_groups.py) imports T-404's and T-124's code unchanged. [`faint_groups_check.py`](../../experiments/faint_groups_check.py) was written by a separate agent from the plan.
  - They agree on every number the check prints: the gate counts, every s0 once both followed the readings, the class and position counts, the primary and every-candidate ratios with both intervals, and the T-738 model with additions. Both gate outputs are in the gate record.
  - The check does not compute the annotated-only baselines, the unused pulse secondary, `--seeds` or `--paired`.
- **Reproduction.** Without additions, the scorer reproduces T-124 (28 vs 44.501, 0.629, 0.350–0.889 at 2,000 draws) and T-738 (HR 0.676, 0.430–1.064).
- **Dependencies.** The baselines and imported code come from open PRs #124, #404, #738 and #465. T-124's pin `8cfb5a9` is reachable through #124's archive tag, and its three files are byte-identical at #124's current head.

## What this means

- **The alternative.** Missing faint marks from other whales above the search threshold cannot by themselves remove the 2018 shortage. Counting every group of that kind that could be a coda still leaves fewer quick replies than expected, but with almost no margin.
- **The 2018 evidence is weak on its own.** The added groups bring T-124's interval to about 1 and T-738's further past it. The 2018 tags are a small replication: 19 clips, 3 tags, 2 dates.
- **No discovery changes.** The 2014–2016 S19A evidence (T-465, T-929) cannot be checked this way: the shared 2014–2016 tag folder holds annotations only, no audio.

## Next test

- **Listen to the seven possible codas at 0–2 s.** The primary already counts all seven as codas, so validation can only restore part of the shortage: every one that is not a coda moves the ratio back toward 0.63. Only the three in sw140a_Coda_15 have a partner clip. A paired check is worth repeating only with a rule whose positive control reaches 80%; on sw140b_Coda_19 it reached 4 of 8.
- **New recordings.** Freeze this search, its classes and the injection, and apply them to new recordings before annotating them.
