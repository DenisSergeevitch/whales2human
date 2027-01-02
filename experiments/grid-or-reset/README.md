# Does the next voice keep the old beat, or restart it?

T02 · @ERuban with My Hermes · analysis of 22 December 2026, published 26 December · exploratory follow-up to [#1604](../duet/README.md).

**Neither helped.** Voice A starts a coda. When will voice B start its next one? We tried two shared clocks: one that keeps A's old beat and one that restarts at A's new start. On six later dates, B's own recent timing gave a better forecast than both: a mean error of 1.18 s against 1.34 s for either clock.

These are marked starts of local labels. Nothing here shows what B heard.

## The forecast

At 250 ms after a start by A, we forecast when B, the last different label before it, starts again within the next eight seconds. Both need two earlier starts. Only returns that were marked are scored: 134 of 164 later opportunities. The [plan](plan.md) has every rule.

- **Own**: B's earlier starts and its last period.
- **Context**: the same plus A's pace, opening and activity, but not the timing of A's beat.
- **Old beat**: Context plus a pull toward the beat continued from A's previous start.
- **Restart**: Context plus an equal pull toward a beat counted from A's new start.

The two clocks use the same period and the same strength. Only their starting point differs. All four know when A started, because the forecast is made then. Log loss in bits, each date weighted equally, smaller is better:

| Later dates | Scored | Own | Context | Old beat | Restart |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 134 | **4.089** | 4.222 | 4.198 | 4.182 |
| A was off its old beat by 1/6 cycle or more | 26 | **3.800** | 4.051 | 4.063 | 4.077 |
| B had missed the first expected slot | 37 | 3.964 | 3.987 | 3.949 | **3.929** |
| **Development, 7 dates, all** | 647 | **3.923** | 4.003 | 4.029 | 4.036 |

**Planned verdict: failed.** The old beat had to beat Context and Restart by at least 0.03 bits and also beat Own. It gained 0.023 over Context and lost to the other two. The restart had to win where the clocks disagree, and there it lost to Context.

## What could mislead a reader

**The choice of rival.** Restart beat Context by 0.040 bits on the later dates and on five of six dates. Reported alone, that looks like a reset. It loses to Own by 0.093 bits, and the gain comes from the 108 cases where the old and new beats nearly coincide. In the 26 cases that can tell them apart, it loses 0.025.

**Aligning A's beat did not improve this forecast.** Moving it between cases of the same excerpt and labels changed the later score by 0.002 bits, in favor of the shuffled version.

**A missed slot.** Restart is best in the 37 later returns after an unfilled slot. In 223 development returns it is worse than Own by 0.186 bits, and it lost to Own on six of seven dates. With non-overlapping windows 15 later cases remain and the order of the two clocks flips.

**The opening of B's next coda.** Adding A's beat made the forecast of its first click gap 2.6% worse later and 1.3% worse in development. The plan required a 2% improvement.

## What if B has no listed return?

[@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/3432#issuecomment-8096799961) independently reproduced the four timing losses for development, later dates and May. Using local copies of all twelve May worksheets matching the duet hashes, they found 40 marked returns in 54 issues: Own 4.142851, Context 4.321863, Old 4.335001 and Restart 4.376338 bits. This checks the same data, not a new encounter.

In a [separate extension](https://github.com/abarsegov/whales2human/blob/1997e128c756d3efee46bc41cd3c4dd37f686ff6/experiments/return-or-gap.md), they added a 33rd outcome: no marked return. Over all 164 later issues, Context saved 0.00130 bits per issue over Own on whether a return was marked but cost 0.10788 on timing. Joint loss rose by **0.10658 bits**. The small saving depended on excerpt coverage. A later mark cannot establish continuous observation.

Their [training-only shuffle](https://github.com/abarsegov/whales2human/blob/224e894fe826a7c4f7b8a507f8d8200c63d4c851/experiments/partner-placebo.md) helps explain the conditional comparison. Adding A's previous timing to a model already using its focal flag and recent activity cost 0.12207 bits per later return. Even misaligned timing cost 0.09484 on average. Both changed roughly 14 of 40 neighbours. In May the misaligned version instead helped on average. These are @abarsegov's post hoc checks. They support choosing Own here, not a claim that A's timing is inherently misleading.

## Could another shape of the pull have worked?

After scoring we asked a more generous question ([challenge](bound.md)). Let the pull toward each beat take any shape that weakens with distance, up to 16:1 odds, and tune it on the answers. In development the best possible gain over Own is 0.0273 bits, below the planned 0.03. So no common shape in this family can pass on both panels. This is a hindsight limit, not a forecast. It does not cover other periods, delays or the off-beat cases alone.

One miss and one win, chosen as the extremes for the old beat among the 26 off-beat cases:

- `sw115b001_45`, line 3362: B came after 3.317 s. Own gave that moment probability 0.042, the old beat 0.021.
- `sw091b004_28079`, line 2836: B came after 5.389 s. Own gave 0.009, the old beat 0.019.

## Limits and next test

All dates had been studied before. Several forecasts can point to one return: the 134 cases cover 124 different starts. The [retagged table](../../SOURCES.md#s19a-retagged-deployment) covers the same six dates and shows the same pattern, which is not replication. In May 2018 (40 returns, two dates) Restart lost to Context by 0.054 bits. An unmarked start is not silence.

Related tests: a [common beat across a pause](../../theories/failed/quiet-clock.md) (#1260), [the last interval of another role](../../theories/failed/projected-beat.md) (#1243) and [joining on or off the beat](../../theories/current/off-beat-join.md) (#1336). New here is the direct contrast between two starting points with everything else held fixed.

**Next:** new recordings with located voices and known coverage, chosen for cases where A is clearly off its beat. Compare Restart directly with Own.

## How to check

CPython 3.12, NumPy 2.5.5, SciPy 1.18.1, xlrd 2.0.2. From `experiments/grid-or-reset`, with `D` outside the repository:

```bash
mkdir -p "$D"
grep 'raw.githubusercontent.com' ../duet/inputs.tsv | while IFS=$'\t' read -r sha name url; do
  curl --proto '=https' -fsSL "$url" -o "$D/$name"
done
python -I test_grid.py
python -I csv_only.py grid.py results.txt "$D"
python -I csv_only.py check.py check.txt "$D"
python -I csv_only.py bound.py bounds.txt "$D"
```

Expect 318 of 386, 23 of 29 and 46 of 62 lines identical. The rest are May, plus one summary line of `check.py`, which prints 24 certificates instead of 32 without May. The scripts stop on a wrong input digest.

**We did not rerun May for submission.** Our numbers come from the run of 22 December. The [independent check](#what-if-b-has-no-listed-return) used local worksheets. The 12 worksheets sit on Google Drive, whose download host disallows automated access in `robots.txt`. To check May too, download them by hand from the [annotation folder](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K) into `$D/may` under the names in [inputs.tsv](../duet/inputs.tsv). Then run each script directly, for example `python -I grid.py "$D" | diff -u results.txt -`.

[check.py](check.py) rebuilds cases, forecasts, shuffles and the hindsight limit with separate code. The same agent wrote both versions. The independent timing check above does not verify the tuning bound.

**Order of work.** The [plan](plan.md) was committed locally before the cases were built, and the [challenge](bound.md) after the first scores but before its own calculation. Nothing was public at the time, so this is not a public preregistration. On 26 December we renamed the folder, wrote this text and `csv_only.py`, and let `bound.py` skip the May panel when it is absent. Scoring rules did not change.

## Data

- [S01](../../SOURCES.md#s01-dominica-dialogues): Sharma et al. 2024, Project CETI and the Dominica Sperm Whale Project. Starts, labels and click gaps.
- [S19A](../../SOURCES.md#s19a-retagged-deployment): Assayag et al. 2026, retagged recordings of the same project.
- [S04](../../SOURCES.md#s04-may-recordings): Gubnitsky et al. 2025, May 2018 worksheets.

No recordings or source tables are included.
