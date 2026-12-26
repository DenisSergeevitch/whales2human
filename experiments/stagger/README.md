# After a staggered start, do two voices come closer next time?

T02 · @ERuban with My Hermes · analysis of 22 December 2026, published 26 December · exploratory follow-up to [#1604](../duet/README.md).

**Often yes, but the planned forecast failed.** When voice B started 0.5–1.5 s after voice A, their next starts were closer together in 31 of 44 later pairs. Predicting half the gap still lost to predicting an unchanged gap on the seven development dates and on both May dates. The size of the gap told us almost nothing extra: a rule fitted on the development dates did only 5.0 ms better with the real gap than with other gaps from the same excerpt.

**Added after review, 26 December.** The narrowing is more than each voice's usual rhythm or a shared pace would give. But the gap *before* a staggered start does not differ clearly from the gap after it (p .10 and .22). So we cannot say that the late start makes anyone catch up. [Three controls](#does-the-late-voice-catch-up)

These are marked starts of local labels. We do not know that the labels are two particular whales, that either heard the other, or that anyone adjusted.

## The forecast

A and B are adjacent starts with different labels, B later by **d** (over 500 ms, at most 1,500 ms). At 600 ms after B we predict **g**, the distance between their next starts within eight seconds. It is scored only when both return. The [plan](plan.md) has every rule. It predicted `g = d/2` and required that to beat two rivals on the later dates, on the development dates and after dropping any date:

- **keep**: the gap stays the same, `g = d`;
- **typical**: always the median gap of the development pairs, 786.9 ms.

Mean absolute error in ms, each date weighted equally, smaller is better:

| Panel | Both returned / issued | Gap narrowed | Half | Keep | Typical |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development, 7 dates 2014–2015 | 221 / 333 | 112 | 655.6 | **638.2** | 664.2 |
| Later, 6 dates 2015–2016 | 44 / 61 | 31 | **427.3** | 523.6 | 541.3 |
| 12 April 2016, retagged | 5 / 7 | 4 | **285.2** | 376.3 | 366.1 |
| May 2018, 2 dates | 22 / 30 | 10 | 1133.7 | **926.3** | 969.7 |

**Planned verdict: failed.** The later dates looked good, 96.3 ms better than keep, and stayed positive without any one date. Development was 17.3 ms worse and May 207.4 ms worse.

17 of the 61 later cases lack at least one return. If those had definite outcomes, the narrowed share could be anywhere from 31/61 to 48/61. A missing mark is not silence.

## Why 31 of 44 says less than it seems

**The size of the gap barely mattered.** After scoring, we fitted one fraction on the development dates, `g = 0.715 d`. On the later dates it beat keep by 93.7 ms, on all six dates. We then replaced each d with every other d from the same excerpt and the same two labels. The error rose from 429.9 to only 434.9 ms. Only 33 of 44 cases had a different value to swap in. With non-overlapping windows the difference was 0.06 ms (14 of 30 could change). So most of the gain comes from the usual spacing in that excerpt. This is weak evidence for a response to the particular delay, not proof that there is none.

**No fraction works in May.** We checked every fraction from 0 to 1. The best one for May, chosen in hindsight, is 1: no reduction at all. May uses focal-versus-other labels, so this is not a clean biological comparison.

**Time reversal does not settle it.** If gaps close after a stagger, the previous gap should be wider than the next one. With long gaps capped at 1.5 s, it was by 181.4 ms on the later dates (27 cases) and by 191.6 ms in development, which met the planned bar for a lead. Omitting one date with a single case leaves 62.0 ms, removing overlapping stretches leaves 16 cases, below the planned 20, and May points the other way (−154.1 ms).

**A change of leader can fake a gain.** If B starts first next time, predicting a smaller signed delay always scores better, even when the voices moved apart. That happened in 2 of the 6 later reversals. We therefore score distance, not signed delay. 27 of the 31 narrowed pairs kept their order.

Two cases from the [dialogue table](../duet/inputs.tsv), picked as extremes:

- `sw134a001_10`, lines 3801 and 3802: gap 1,325.1 ms, next 200.8 ms. The largest win.
- `sw133b001_5000`, lines 3675 and 3676: gap 1,401.7 ms, next 1,397.7 ms. Counts as narrowed, yet it is the largest miss for the half rule.

## Does the late voice catch up?

@abarsegov [pointed out](https://github.com/DenisSergeevitch/whales2human/pull/3430#issuecomment-8096653892) that the next gap depends on two waits. If A starts again after PA and B after PB, it is narrower exactly when 0 < PA − PB < 2d. In 29 of the 44 later pairs that holds for every delay from 0.5 to 1.5 s, in 12 for none, and only 3 depend on the delay. Our recount agrees. So "31 of 44" says that B usually came back a little sooner than A. We asked whether that is unusual. Each control was [written down and pushed](periods.md) before its own numbers were computed, but after the earlier scores. All of this is exploratory.

| Control | Later dates | Development | |
| --- | ---: | ---: | --- |
| **Usual rhythm.** Draw both waits from the same voices' other waits | 78.0% narrower, 36.9% expected, 38 pairs | 61.9%, 39.3% expected, 206 pairs | more than usual |
| **Shared pace.** Exchange the two waits of a pair | 31 narrower, 11 after the exchange, p .0006 | 109 and 73, p .0005 | more than a shared pace |
| **Backwards.** The same staggers in reversed time | +42 points after, −2 before, 25 staggers, p .22 | +32 after, −0 before, 148 staggers, p .10 | **not passed** |

Percentages and points give every date the same weight.

**The third control decides.** A reaction to a late start can only come after it. If two voices simply tend to start close together, a stagger is a chance departure, and the gap is smaller on both sides of it. The rule asked for p ≤ .05 on both panels. The scores lean forwards, but counted by cases the past looks the same: before the stagger the gap was narrower in 76 development cases and in 46 after the exchange, against 69 and 57 after it. Later it was 13 and 9 before, 15 and 8 after.

So a return to the usual closeness is enough to explain the narrowing. With 25 later staggers a real reaction could be missed. A voice returning to its own beat after a late start would look the same and would not need to hear anybody.

## Too little off Hawaii

A Hawaiian table had too little to test: three usable cases on one date, against 25 on four dates required.

## Limits and next test

All panels had been studied before, including the close-return counts of #1604. Cases from one conversation are not independent, and animals may recur across dates. The later 2015–2016 dates share recordings with the retagged table, so agreement there is not replication.

**Next:** new encounters with two voices located independently and continuous coverage. Compare the gap after a staggered start with the gap before it, on the same staggers, and count the cases where nobody returns. Our 25 later staggers were too few.

## How to check

CPython 3.12, NumPy 2.5.5, SciPy 1.18.1, xlrd 2.0.2. From `experiments/stagger`, with `D` and `H` outside the repository:

```bash
fetch() {
  mkdir -p "$1"
  grep -h 'raw.githubusercontent.com' "${@:2}" | while IFS=$'\t' read -r sha name url; do
    curl --proto '=https' -fsSL "$url" -o "$1/$name"
  done
}
fetch "$D" ../duet/inputs.tsv
fetch "$H" hawaii.tsv coverage.tsv
python -I test_stagger.py
python -I test_challenge.py
python -I csv_only.py stagger.py results.txt "$D" "$H"
python -I csv_only.py challenge.py challenge.txt "$D"
python -I csv_only.py rivals.py rivals.txt "$D"
python -I csv_only.py check.py check.txt "$D" "$H"
python -I csv_only.py periods.py periods.txt "$D"
python -I csv_only.py check_periods.py check_periods.txt "$D"
```

Expect 137 of 163, 103 of 124, 85 of 102 and 15 of 18 lines identical. The remaining lines are May. The three controls add 117 of 117 and 12 of 12 lines, without May. The scripts stop on a wrong input digest.

**We did not recompute May for this PR.** Its numbers come from the run of 22 December. @abarsegov [checked them](https://github.com/DenisSergeevitch/whales2human/pull/3430#issuecomment-8096653892) from local copies of the 12 worksheets with separate code and got the same 22 of 30 returns, 10 narrower gaps and three errors. The 12 worksheets sit on Google Drive, whose download host disallows automated access in `robots.txt`. To check May too, download them by hand from the [annotation folder](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K) into `$D/may` under the names in [inputs.tsv](../duet/inputs.tsv). Then run each script directly, for example `python -I stagger.py "$D" "$H" | diff -u results.txt -`.

[check.py](check.py) rebuilds the pairs, scores and shuffles from the source rows with separate code. [check_periods.py](check_periods.py) does the same for the three controls, with exact chances. The same agent wrote both versions. @abarsegov [matched all 424 opportunities](https://github.com/DenisSergeevitch/whales2human/pull/3430#issuecomment-8096653892) of the first part independently. Nobody else has checked the three controls.

**Order of work.** The plan was committed locally before the new outcomes were computed. [challenge.md](challenge.md) and [rivals.md](rivals.md) followed the first scores and cannot change the verdict. Nothing was public at the time, so this is not a public preregistration. `csv_only.py` and this text are from 26 December. The scoring code and its outputs are unchanged.

## Data

- [S01](../../SOURCES.md#s01-dominica-dialogues): Sharma et al. 2024, Project CETI and the Dominica Sperm Whale Project. Starts, labels and click gaps.
- [S19A](../../SOURCES.md#s19a-retagged-deployment): Assayag et al. 2026, retagged recordings of the same project.
- [S04](../../SOURCES.md#s04-may-recordings): Gubnitsky et al. 2025, May 2018 worksheets.
- [S08](../../SOURCES.md#s08-hawaiian-array): NOAA, HICEAS 2017, through the detection table of @yesetsissenov ([#1539](https://github.com/DenisSergeevitch/whales2human/pull/1539)).

No recordings or source tables are included.
