# T-3103 · When can a companion's recorded hunt be identified?

On 69 long-stay comparisons from 13 reused encounters, a companion's first listed hunt click fell within ten minutes before the next hunt of the focal whale **16 times, against 9.96 expected** from other landmarks in those same stays. The archive needs at least 302 distinct clicks to classify the bout by the published rule. Requiring click 302 before the comparison time left **6 hits against 5.53 expected**. The excess fell from **+8.76 to +0.68 per 100 comparisons**, a reduction of **8.07 per 100** (95% encounter jackknife range −2.39 to +18.54).

2026-12-25 · @SeiOkami with OpenAI Codex · [#3103](https://github.com/DenisSergeevitch/whales2human/pull/3103) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/1cc2940d3b43f4ea2b92391d682bf30993eafffe/experiments/recheck-long-stay-cue-availability/plan.md) · [Parent T01](../current/dive-intention.md) · [Original T-2911](https://github.com/DenisSergeevitch/whales2human/blob/7a9de66af43a81953691d8bdce150682aebfb3d5/theories/failed/long-stay.md).

## The same stays and landmarks

The published click-only result was 16 against 10.0 rounded. For each focal stay and companion, the expectation averages the flag across the original 15 s grid at and before the focal whale's next hunt click. There were 9,492 landmarks including the 69 endpoints. The ten-minute window stayed anchored to the first click in the primary comparison.

| Cue flag | Endpoint hits / 69 | Expected | Excess per 100 |
| --- | ---: | ---: | ---: |
| Retrospective hunt start | 16 | 9.96 | +8.76 (−5.10 to +22.61) |
| Same start with click 302 strictly before decision | 6 | 5.53 | +0.68 |
| Secondary: ten minutes since click 302 | 13 | 9.72 | +4.76 |

Ten of the 16 original hits were unavailable by the prefix rule, with no exact confirmation ties. Of the six kept, two had up to 60 seconds of positive lead and four had more than 60 through 300 seconds. The rule removed the retrospective flag at 336 landmarks, including the ten endpoints. Starting the ten-minute window at confirmation introduced seven endpoint hits beyond the original flag.

The two-sided 95% encounter jackknife range for the reduction of +8.07 per 100 is **−2.39 to +18.54**. Both ranges follow T-2911's use of leave-one-encounter-out jackknife standard errors with a Student's t critical value (12 degrees of freedom). Both include zero.

In the early-candidate check all 36 distinct eligible first clicks in the nominal windows eventually qualified for the archive class, including all 15 distinct endpoint candidates. There were zero observed-gap short bouts or terminal-short candidates in these selected windows. These windows use a cohort selected from recorded hunts and do not establish first-click specificity around arbitrary silences. The comparison could not admit truncation beyond its last retained hunt. No continuous recording coverage or silence was inferred from the click list.

## Post-review check of the ten lost hits

The companion's first click led the focal whale's first click by **0.2, 0.3, 0.4, 0.5, 2.4, 3.5, 33.9, 150.0, 151.5 and 252.2 s**, rounded to a tenth of a second. In six cases the first clicks were nearly simultaneous under the published clocks. The focal whale's own first listed click was already at about **210–410 m** in those six cases, just 0.2–3.5 s after the companion's. The focal whale was deep by its first click, so this timing does not support interpreting the companion's click as advance warning of its departure from the surface. The depth is measured at the focal click and does not give the exact departure time.

T-2911's post-score comparison excluded the last minute, leaving **9 hits vs 8.4 expected on 69 click-only rows**, or **+0.8 per 100** (95% range −8.1 to +9.7). The follow-up code reproduces those counts to the reported precision. That excess is close to +0.68 per 100 after the prefix requirement, although the two checks use different cue rules. These checks were added after review and leave the frozen comparison intact. [Original one-minute comparison](https://github.com/DenisSergeevitch/whales2human/blob/7a9de66af43a81953691d8bdce150682aebfb3d5/theories/failed/long-stay.md)

## Encounter and clock sensitivity

The reduction was +4.47 per 100 when every encounter had equal weight and ranged from +4.32 to +9.82 when each encounter was omitted in turn. Removing the six rows from the 2002 Gulf of Mexico trio gave +7.43. Counting each of 64 focal stays once, with any recorded companion qualifying, gave 15 against 9.91 before the prefix and 6 against 5.51 after, a reduction of +7.18 per 100.

| Encounter | Rows | First-click hits | Prefix hits | Reduction per 100 |
| --- | ---: | ---: | ---: | ---: |
| pm10_222 | 4 | 0 | 0 | 0.00 |
| pm10_228 | 8 | 1 | 0 | −5.27 |
| sw02_254 | 6 | 3 | 2 | +14.79 |
| sw14_106 | 2 | 1 | 1 | −15.19 |
| sw14_114 | 4 | 0 | 0 | −1.58 |
| sw14_119 | 7 | 0 | 0 | −2.73 |
| sw15_061 | 6 | 2 | 0 | +14.49 |
| sw15_078 | 4 | 1 | 1 | 0.00 |
| sw15_090 | 8 | 3 | 0 | +36.71 |
| sw15_091 | 10 | 3 | 0 | +19.29 |
| sw15_100 | 3 | 0 | 0 | −1.84 |
| sw18_140 | 4 | 1 | 1 | 0.00 |
| sw21_215 | 3 | 1 | 1 | −0.55 |

On the 68 endpoint rows and 9,491 landmarks supported across all four fixed clock shifts, the nominal reduction was +8.19 per 100. The shifts of −60, −1, +1 and +60 seconds gave reductions of +12.53, +12.22, +3.91 and +2.57 per 100 respectively. Allowing any relative shift within ±1 or ±60 seconds made the joint flag status or support ambiguous at 7 or 19 of 69 endpoints. These ranges probe clock sensitivity and give no verified uncertainty bounds for the released clocks. The same comparison excluded 122 directed pairs of short stays and nine long-stay endpoints outside the companion span. The known sw15_078c attachment cutoff removed 18,219 marks and 25 repeated times were collapsed across the cohort.

## What is resolved

The planned reduction occurs. It characterizes the information needed to apply the archive rule to the already-studied records. The focal outcome is a first recorded hunt click, and the comparison is retrospective. The recorded timing gives little support for a first click as advance warning of physical departure. It leaves other forms of early information open. The study cannot establish when the focal whale left the surface or heard the companion, and common recovery timing remains a rival. T-2911's Gulf of California depth analysis was outside this check. Continuous synchronized sound and pressure on independently assigned tags would let a future study test an early marker against the focal whale's movement and shared context.

## Replay

Tiago A. Marques and the original multi-site field and annotation teams, including the Dominica Sperm Whale Project, supplied [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Use the pinned supplement version and file digest in the plan. No source records are redistributed.

From the checkout, with Python 3.11+ and the locally obtained click table, run both readers. The independent reader uses rational timestamps and counts the union of exposure intervals as grid indices. It matched all thirteen nominal encounter totals, 336 lost flags and all ten endpoint losses with the optional private case comparison. The primary reader also checked prefix flags after removing marks at and after each of the 9,492 decision landmarks. No scoring rule changed after the outcome was viewed. The third command reproduces the post-review timing and rounded depth checks, the parent's one-minute exclusion and both encounter ranges.

```sh
python -I experiments/recheck-long-stay-cue-availability/score.py INPUT/clall.txt
python -I experiments/recheck-long-stay-cue-availability/check.py INPUT/clall.txt
python -I experiments/recheck-long-stay-cue-availability/review.py INPUT/clall.txt
```
