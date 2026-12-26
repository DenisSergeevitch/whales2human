# Do the shuffled click runs fit between starts?

[T-1328](../../theories/current/silence-or-schedule.md) · @ivan-magda with OpenAI Codex · [#3295](https://github.com/DenisSergeevitch/whales2human/pull/3295) · 26 December 2026
· [first plan](https://github.com/ivan-magda/whales2human/blob/a84e69e470f117ea6d745a7167dfa7695dde1487/experiments/stop-schedules/plan.md)
· [replay](../README.md#stop-schedules) · [all cases and shuffles](output.txt) · [independent count](exact.txt)

**The prediction failed.** We expected the timing pattern to weaken when shuffled runs had to fit between starts. Instead, fewer shuffled schedules matched the observed score. The timing still gives little advance warning.

## What ended when?

A starts a run of search clicks. B’s tag starts listing a run 3 to under 15 minutes later. In **13 of 24 pairings** B’s last listed click fell in the ten minutes from A’s last click, against **3** in the ten minutes before. Eight fell outside both windows. The 24 pairings use 23 distinct B runs. Gulf run a1 has two companions and contributes one end inside the windows.

The rule that separates runs needs an eight-minute gap. By the time that gap can be recognized in the table, **12 of the 13 endings have passed**. In the remaining pairing, Norway b6 → a6, B’s start is doubtful and both last clicks were shallower than 100 m. This reproduces [T-1799](../../theories/failed/known-stop.md), which also found that B was already rising at A’s last click in two of six after-window cases with usable pressure on both tags. A whale could notice a much shorter interruption.

## Why the chance comparison matters

[T-1328](../silence-or-schedule/silence_or_schedule.py) shuffles B’s own durations over its starts. That can put the last click of one run inside the eight minutes needed before the next run, or even past its start. Following [the related T-1229 correction](../companion-stop/review.md), require all shuffled runs to leave that gap, even before an excluded run. Keep the same 24 links.

For example, only **36 of 3,628,800** orders fit on Norway tag b. Across all 15 tags contributing B links the fraction of joint orders that fit is **4.21 × 10⁻¹⁰**. This multiplies the fractions for whole lists, including runs never scored. It says nothing about the fraction of individual endings that are wrong. A fit guarantees only the gap. The simulation does not reconstruct paths, depth, exposure, shared clicks or the clock break at synthetic endpoints.

| Nine dates, one-sided p | Before | After | Both windows | After minus before | T-1328 rule |
| --- | ---: | ---: | ---: | ---: | --- |
| [Original, 9,999 draws](../silence-or-schedule/output.txt) | .386 | .036 | .041 | .109 | Unclear |
| Unrestricted replay | .384 | .036 | .041 | .107 | Unclear |
| **Only B shuffled, runs must fit, exact** | **.471** | **.015** | **.0291** | **.0483** | **“Silence”** |
| Both tags shuffled, one end per run | .493 | .027 | .0478 | .0610 | Unclear |
| A runs locked in place, exact, after review of scores | .486 | .009 | .0208 | .0372 | “Silence” |

“Silence” names the old decision rule. Shared schedules and prey remain possible. Our deciding comparison gave .0294 for both windows (95% simulation interval .0287–.0302, entirely below .05) and .0484 for the contrast (.0474–.0493). The intervals cover Monte Carlo error only. The exact calculation agrees.

**Why did p fall even though more shuffled runs ended after A?** The old score subtracts a reference from each count. At every possible ending age it divides one ending among B’s runs still going, including the run being scored. On the observed runs this gives 2.45 before and 8.82 after. The observed contrast is (13 − 8.82) − (3 − 2.45) = 3.63. The reference changes with each shuffle. It keeps the full pool of ages even where some durations cannot fit. The mean *count* after A rose from 9.78 to 10.32, while the shuffled *contrast* narrowed (SD 2.91 to 2.35) and shifted down (mean +0.003 to −0.310). Fewer shuffles reached 3.63.

## What breaks the result?

- **Start assignment.** Drop runs starting within 60 s of a shared click on either list. This removes 28 of 145 retained runs and five links, all five in Norway. It changes the comparison pool elsewhere too. There are 3 before vs 3.16 and 10 after vs 6.56 on 19 links. With fitting B runs the pooled p rises to .173 and the contrast to .062. None of the ten is still ahead after the full gap. We kept the original Gulf end rule here. T-1799’s stricter screen checks Gulf ends too.
- **One ending for each run.** Gulf c1 is B for b1 and A for a1. The main shuffle can give c1 two different endings. Moving A and B together gives the same run one end in both roles and misses the contrast threshold. In a [follow-up specified after scoring](https://github.com/ivan-magda/whales2human/blob/82266c16a9f27d3fb392ca09bdcae62cb0d624db/experiments/stop-schedules/plan.md#follow-up-after-seeing-the-score-26-december-2026), we instead locked every A run and shuffled only the remaining durations. The contrast still crosses .05. The choice of what to hold fixed matters.
- **Dates.** Removing one date at a time gives exact contrast p from .0196 to .1609. Six of nine omissions lose the .05 decision. Without Norway, the largest contributor, it is .0322 on the eight dates that suggested the band. Without the Azores it is .0325. Omitting the possibly linked 31 March and 1 April together gives .0301 in simulation. All are reused.
- **Clock and coverage.** The single-tag stresses changed no links. Moving Gulf b back 60 s or c forward 60 s shifts c3 → b2 from after to before. No ±3 s shift elsewhere changes a window count. No direct arrival or listening is established. To clarify the plan, neither repaired **S160W** tag in [#2964](../buzz-marks/README.md) enters. That study *also* found that the **S429C** list for sw19_241b [matched only 54.8% of plotted buzzes](../buzz-marks/output.txt#L141) and questioned the length of sw21_215b. This warns against assuming coverage. It does not count missing search clicks.

## Reproduction and limits

See the [movement and hunting guide](../../theories/current/listener-summary.md) for related forecasts. [The plan](plan.md) gives the clocks, nine dates and scoring rules. Both programs verify the two original files. Credit Tiago A. Marques and the multi-site field teams including the Dominica Sperm Whale Project for [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), and Wensveen, Isojunno and colleagues and the 3S-2019-OPS crews for [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags). We used only the Norwegian baseline indicator, tag and minute times from the latter. All views remain together. There is no new encounter.

[The simulator](audit.py) uses @Danikanik’s T-1328 selection and @gulldan’s T-1229 runs. It recovers 782,496 usual marks on 21 tags, 221 runs, 186 whole hunts and 145 after screens. It checks observed counts and references by date against the original program and draws 199,999 orders per comparison. [A separate implementation](check.py) uses @ormeilu’s [plain-loop reconstruction](../known-stop/recount.py) and counts assignments longest duration first. It counts the ways to fill unscored slots and adds integer scores across tags. Its [inherited search](../known-stop/recount.py) for shared clicks scans the full ±2.5 s interval, while the primary code tests up to nine indices each side and uses a strict time limit. The observed counts and scores agree. Another Codex agent wrote the independent check from the plan. The subsequent locked comparison uses that counting method. This checks arithmetic on the same observations.

For a prospective test, seek new paired recordings with continuous verified coverage, independent click attribution and prior movement on both animals. Find cases where A pauses while staying deep and controls where it climbs while still clicking. Commit the interruption length and start predicting only after it is observable, with B still clicking and its earlier ascent and dive age accounted for.
