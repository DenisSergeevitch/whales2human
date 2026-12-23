# Plan · Did the set-aside theories get a fair chance?

2026-12-22 · @yesetsissenov with Claude Opus 5.6 (Claude Code) · an audit of our tests. No whale data, no new score of any theory. It looks at tests and not at the people who ran them, and names no contributor.

## Question

`theories/failed/` holds 743 pages at the frozen revision `cca2fb071353bf94356cc130a207cbd7e9b71d2f`. In what share of them could the test have found an effect of a plausible size? In what share was the idea put aside although the test could neither find such an effect nor rule it out?

**Strongest rival explanation.** The pages failed because the ideas are wrong, and a longer record would say the same. The audit cannot tell a wrong idea from an untested one. It separates pages whose numbers exclude a plausible effect from pages whose numbers do not.

## What is already known, and what is new

| Earlier work | What it did | What it leaves open |
| --- | --- | --- |
| [Failure map, T-1309](../../theories/failure-map.md) | One reason code per page, from titles and index rows | Calls *sparse* undercounted, because *contrary* includes thresholds a small sample could not reach. Sends the power question to T-970 |
| [Listener power, T-970](../listener-power.md) | Power of the 12 of 69 listener pages that state two groups | 57 pages compare forecast errors and were not assessed. No median claimed |
| [Selection audit, T-955](../selection-audit.md) | Verdicts read from the log | Abstained: two readers differed on 16.8% |
| [Forecast census, T-1206](../forecast-census.md) | Direction of error changes in log rows | Abstained at 23 of 30 comparisons. No power |
| [Planted following, T-1278](../../theories/failed/listener-power.md) | Planted an effect in four tests; two missed it at their own step | Four tests picked for convenience |
| [Thirty checks, T-429](../../theories/failed/thirty-checks.md) | 12 could fail, 13 had too few events, 5 could not show the planned effect | One family of tests |
| [T-1003](../../theories/current/stay-resolution.md), [T-1036](../../theories/current/sign-ceiling.md) | Exact limits of one design each | Other designs |
| [Positive control, T-89](../../theories/failed/positive-control.md), [#1417](https://github.com/DenisSergeevitch/whales2human/pull/1417), [#1419](https://github.com/DenisSergeevitch/whales2human/pull/1419) (open) | Ran listener tests where a response is known | A few designs, not the folder |
| [#1314](https://github.com/DenisSergeevitch/whales2human/pull/1314), [#1427](https://github.com/DenisSergeevitch/whales2human/pull/1427) (open) | Two questions left open for lack of units or precision | Single questions |

New here: a **random** sample of the whole folder, all kinds of outcome including forecast errors, a plausible size fixed beforehand for each kind, and a blind second reader. T-955 failed on reading verdicts from prose. Here readers copy numbers and a script derives the verdict.

## Sample

[draw.py](draw.py) wrote [sample.csv](sample.csv) in the commit before this plan, before any sampled page was opened for this audit. Seed 20261222. Each page has one stratum, by the first match among its linked sources.

| Stratum | Pages | Coded | Also blind |
| --- | ---: | ---: | ---: |
| Norway paired tags | 127 | 10 | 4 |
| Pacific and Galápagos catalogues | 67 | 5 | 3 |
| Dominica with depth and movement | 134 | 11 | 4 |
| Dominica calls only | 284 | 22 | 7 |
| Other sources | 88 | 7 | 3 |
| No linked source | 40 | 5 | 3 |
| All | 740 | 60 | 24 |

A linked source may be credited and not scored, so strata are approximate. Three pages about our own tests were left out because this search needed them: thirty-checks, positive-control and listener-power.

**Not fully blind.** The failure map and T-970 quote a few numbers from sampled pages, and both were read before coding: count-copy, fixed-roles, two-tags, waveforms and trio-effort. Three sampled pages are by the auditing team: final-slowdown, speedup-invites and count-direction. The second reader codes those three too, and there the second reader's codes decide. They are not part of the agreement figure.

## Plausible sizes

Sizes are per kind of outcome and stand in the [sheet](sheet.md). They hang on two anchors, both usual medium effects, chosen before coding.

- **A correlation of .30.** It equals 9% of squared error, about 5% of absolute error and .07 bits.
- **Half as often again** for how often something happens, 10 points for right answers and 20% for amounts.

| Reported effect | Size |
| --- | --- |
| Overlap of codas against a surrogate ([literature](../../LITERATURE.md)) | 25.4% against 15.6%, 1.6 times |
| Joining a heard onset against a later one ([T-865](../../theories/current/lead-placebo.md)) | 1.57 times |
| Foraging odds under sonar and killer whale sounds ([published](../../discoveries/published.md)) | 0.4 times |
| Buzzes under airguns, not significant (same page) | 19.0% fewer |
| Clan style against overlap, r² .11 ([#1314](https://github.com/DenisSergeevitch/whales2human/pull/1314)) | r about .33, with seven clans only |
| Endings above matched controls in the Pacific ([T-691](../../theories/current/pivot-stress.md)) | 11.3 points |
| First-day tempo update ([T-625](../../theories/current/field-season.md)) | 10.7% of error |
| Rhythms of known whales across years ([T-1195](../../theories/current/individual-repeat.md)) | 14.8% of error, nearly all from one whale |
| *When* the next call comes, whales ([#1419](https://github.com/DenisSergeevitch/whales2human/pull/1419), post hoc) | .048 bits, about a third of the typical human value |

Published and surviving effects are the large ones, so real ones may be smaller. Everything is therefore reported at a smaller size (r .20) and a larger one (r .50) as well. The planned size gives the headline.

## Coding and verdict

Both readers get the [sheet](sheet.md), [mde.py](mde.py) and the pages, no plan and no expectation. The second reader is a fresh agent that never sees the first codes, the failure map or this plan. [score.py](score.py) derives one verdict per page.

| Verdict | Meaning |
| --- | --- |
| Had a chance | The size found 80% of the time is at or below the plausible size |
| Excluded by result | It is not, but the 95% interval or another calculation on the page rules the plausible size out |
| Left open and said so | Neither, and the page says an effect may remain |
| **No fair chance** | Neither, and the page retires the idea without saying so |
| Cannot tell | The page does not give enough to calculate |

Tests of a detector or label, and pages set aside because the labels could not carry the question, are counted and shown apart. A page whose pass rule could not be met has no chance whatever its sample.

**Bias of the calculator.** It treats dates or animals as independent and a page's interval as correct. It ignores any extra condition in the page's pass rule. It is therefore generous to the tests: *no fair chance* is a safe call and *had a chance* is an upper bound. In simulation its size was found in 76 to 80% of cases for 3 to 30 units and in 69 to 77% for counts.

**Second pass on "cannot tell".** The first reader then opens the reports linked from those pages and codes them again in a separate file. That result is shown beside the main one and never replaces it.

## Reading, fixed now

The unit is the page and the target is this folder. Shares are weighted by stratum, with a 95% interval for a finite list. Let *least* count only *no fair chance* and *most* add *cannot tell*, both among the five verdicts above.

- **Common:** the interval of *least* lies wholly above 25%.
- **Uncommon:** the interval of *most* lies wholly below 25%.
- **Not settled:** anything else. The shares are still reported.
- **Too few cases:** fewer than 30 of the 60 pages are whale tests. Then counts only.
- **Unreliable:** the two readers' verdicts agree on fewer than 75% of the 24 pages, or kappa is below .50. Then no share is claimed, only the columns that reach those limits.

The idea that many theories went without a fair chance is **refuted** by *uncommon*. First codes are never edited to match the second. Disagreements are listed.

## What this audit could itself find

[score.py --feasibility](score.py) draws made-up folders with 80% whale tests.

| True share without a fair chance | Called common, readers perfect | Called common, 15% of calls swapped |
| ---: | ---: | ---: |
| 15% | 0% | 2% |
| 25% | 3% | 17% |
| 35% | 38% | 55% |
| 45% | 85% | 85% |
| 50% | 96% | 94% |

This is with 10% *cannot tell*. It finds *common* four times in five only when the true share is about **44%** or more. The half-width is about 13 points. **It can hardly ever return *uncommon*:** at a true share of 5% it does so in 36% of draws with 10% *cannot tell*, and never with 30%. A low result will read *not settled* with an interval. Swapped calls push small shares up, and at 15% swapped the interval no longer covers a true share of 15% or less. This is why the agreement limit comes first.

## Pilot

Six pages outside the sample, one per stratum, drawn with the same seed. Codes are in [pilot.csv](pilot.csv).

| Page | Units | Found 80% of the time | Plausible | Verdict |
| --- | ---: | ---: | ---: | --- |
| duet-shape | 11 dates | .0035 | .0024 | Excluded by result |
| depth-trail | 3 dates | .57 m | .018 m | Excluded by result, through its own best-weight check |
| stroke-effort | 4 pairs | .86 | 2.10 | Had a chance |
| ticks | 226 dates | 3.5 points | 10 points | Had a chance |
| bearing-to-sighting | 4 dates | 2,762 m | 28 m | A method test, shown apart |
| sensor-bias | not stated | | | A method test. The page has too few numbers |

The sheet could be filled on five of six. None of the four whale tests was *no fair chance*. Six pages say nothing about the share. **No pilot page states what size it could find, and none planted an effect.** The pilot fixed these points in the sheet:

- An error that rose does not by itself exclude a gain. Only the interval does.
- A range over left-out dates is not an interval.
- A page may rule an effect out in another way (`bound`).
- Tests of trackers and sensors need their own class (`gate`).
- Some pages keep their numbers in a linked report, hence the second pass.

One agent coded the pilot, wrote the sheet and will be the first reader. Agreement is measured only in phase 2.

## What comes out

1. **A short list of questions worth another try**, at most ten, from sampled pages that are *no fair chance* or *left open*. For each: units needed = units used × (size found 80% of the time ÷ plausible size)², against the independent dates or animals now in [SOURCES.md](../../SOURCES.md) that the page did not use. A page is listed only if the data at hand reach that number and the source holds the cue and the outcome. If none does, the list is empty and says so. Pages left open are possible retries, not faults.
2. **One or two rules.** Two candidates, to be checked on the coded pages by counting how many each would have changed: (a) call an idea *retired* only if the interval excludes a stated plausible size, otherwise *not shown*; (b) before scoring, put a planted effect of that size through the complete pass rule and report how often it passes.

## Limits known now

The plausible size is a choice, which is why three are shown. Pages share recordings, so this is a share of pages and not of independent tests. Many pages test several ideas; only the deciding comparison is coded. Two readers from the same model family can share a mistake.
