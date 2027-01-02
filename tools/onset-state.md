# T-4582 · Do the onset comparisons of hunting records hold when the caller shares a state with the listeners and nobody responds?

**Not a difference of after and before. None of the four expectations of the plan came out as written.** In the minute before a bout of slow clicks begins, the hunting whales around are on average as busy as at any second of their recording: −0.09 points (−0.94 to +0.82) on 2022 and 2024, +0.42 (−0.68 to +1.50) on 2023. Both ranges hold zero, so the tables show no shared state of this kind. They do not exclude one that matters. With the onsets put where the listeners had been that much busier or quieter, and no click changed, after minus before read against zero is found in 14 and 25% of studies at the two ends of the range of 2022 and 2024, where it gives 8.6% with the onsets placed evenly. Read against random moments it is found in 17 and 17% (5.2%), against moved bouts in 20 and 18% (6.7%). On 2023 the measured +0.42 points is already enough: 10.8% where 8.3% is the rate without a state.

**One published verdict rests on a rule that such a state reaches.** "A drop is seen" of [T-3274](../theories/current/slow-click-summary.md) is called in 13.7% of studies with nobody responding, where 2.5% is meant, when the 15 s before the onset are as much busier as the tables allow. At the excess that they show it is 3.7%, against 3.0% with the onsets placed evenly. In the unit that its score reads, clicks in the 20 s before, the tables give +4.3% (−3.5 to +13.7), and that same world gives +4.3%. Its page already says that its drop depends on the baseline, and [T-3946](../theories/current/quiet-baseline.md) measured as much on the real onsets.

This is a check of methods. No published result was rescored. A comparison that a shared state can fool does not make a finding wrong.

@lari4 · [#4582](https://github.com/DenisSergeevitch/whales2human/pull/4582) · by Claude Code (Fable 5.2) · [plan](../experiments/onset-shared-state/plan.md), public in `149f433331` before any run, with twelve notes in `8226a93e1f` before the first run ([times](#the-order-of-things)) · exploratory: every recording was used before · follows [T-4217](onset-bench.md), whose first limit it takes up · [replay](../experiments/README.md#onset-bench-with-a-shared-state)

An *onset test* asks whether a hunting whale's clicks change after another whale begins to make slow clicks. T-4217 measured how often six such comparisons say "found" when the bouts of slow clicks are moved to other recordings. Moved bouts share nothing with the listeners. A real beginning shares the hour, the noise and the company, and perhaps what the whales were doing just before. Here the bouts are still moved, so that no listener heard them begin, and then made to share something.

## What the tables show of a state

On the tables as they are, each bout in its own recording. The *excess* is the share of active 5-s steps of the listeners before a beginning, minus the same share at every second of the same recording. It reads the steps that A, B and D read as *before*.

| | 2022 and 2024, 1,047 cases in 54 weeks | 2023, 559 cases in 25 weeks |
| --- | ---: | ---: |
| Excess of the minute before, points | −0.09 (−0.94 to +0.82) | +0.42 (−0.68 to +1.50) |
| Excess of the 15 s before, points | +0.17 (−1.53 to +1.68) | −0.06 (−1.85 to +1.08) |
| Clicks in the 20 s before, as C reads them, against every start time | +4.3% (−3.5 to +13.7) | −2.9% (−13.7 to +7.2) |

Ranges from 1,000 draws of whole weeks. All six hold zero. The twelve single steps before the onset lie between −1.6 and +2.1 points ([output](../experiments/onset-shared-state/output.txt)). The second count gave each a range: one of the 24 leaves out zero, the third step before the onset on 2022 and 2024, +2.1 points (+0.1 to +4.1).

**So the tables show no difference between the mean activity before a beginning and that at any second of the recording.** What the ranges leave open, up or down, goes to about 0.9 points on 2022 and 2024 and 1.5 on 2023 for the minute, to 1.7 and 1.9 for the 15 s, and to 14% on either for the clicks of 20 s. Three limits of this count:

- It is a mean. A caller that begins after very busy and after very quiet stretches alike would leave it at zero.
- The step that holds the first slow click is the last step read as *before* at 273 of the 512 beginnings of 2022 and 2024, because A, B and D round the onset ([T-4217](onset-bench.md#records-where-nothing-is-there)). So the last of these steps can hold up to 2.5 s after the click, where a response could be.
- The third line was counted after the first run, on a review ([`extra.py clicks`](../experiments/onset-shared-state/extra.py)). T-3946 gives +6.10% for a count of this kind on 744 cases.

## A state of the minute

A bout is moved to another recording as in T-4217, and each of its beginnings then gets a new time there. The chance of a second is exp(β × *z*), where *z* is the share of active steps of the listeners in a window at that second. No click is changed. With β above zero the onset prefers a busy stretch, below zero a quiet one. Three windows:

- **`minute`**: the 12 steps before the onset step. What the listeners do from the onset on is what they would have done anyway.
- **`quarter`**: the 3 steps before. The same holds.
- **`around`**: the 12 steps before and the 12 from the onset on, a state that is the same on both sides of the onset. In these tables that cannot be told from listeners that go on because of the onset, so this window is no world where nothing is there. Its rates are not false alarms.

For each window the strength was fitted so that it gives the measured excess of the minute before, and the two ends of its range ([the plan](../experiments/onset-shared-state/plan.md#how-much-of-such-a-state-the-tables-show) has every rule).

### The window `minute`, 2022 and 2024

Per cent of 2,000 studies with p ≤ .05, weeks redrawn. **Bold: more than three standard errors from the first column, up or down,** the rule of the plan for "moved by the state". † marks a rate whose lower 95% limit lies above the rate that is meant, the plan's "too generous", in the first column.

| | Comparison | Placed evenly | As measured, β = −0.05 | Low end, β = −0.60 | High end, β = +0.51 | β = −1 | β = +1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| | *Excess of the minute before that the world has, points* | *+0.02* | *−0.07* | *−0.93* | *+0.85* | *−1.54* | *+1.66* |
| A | After minus before, range of weeks against zero | 8.6† | 8.0 | **14.1** | **24.8** | **32.3** | **57.0** |
| B | The same score, band of random moments | 5.2 | 5.6 | **17.4** | **16.6** | **39.0** | **45.9** |
| | *"A reaction" of T-2038: A and B* | 4.5 | 4.5 | **12.6** | **16.4** | **30.1** | **46.9** |
| C | Clicks after over before, against other start times | 6.8† | 6.2 | **10.4** | **10.3** | **17.9** | **19.9** |
| | *"A drop is seen" of T-3274, 2.5% meant* | 3.0 | 2.4 | **0.8** | **8.8** | **0.2** | **17.5** |
| D | Gate on the steps just before, band of random moments | 4.8 | 4.7 | 4.8 | 5.1 | 5.5 | 5.2 |
| E | Change against the same listener a minute earlier, against zero | 6.2† | 5.7 | 5.5 | 6.4 | 6.3 | 5.5 |
| E2 | The same for listeners with 30 clicks before the onset | 41.3† | 41.4 | 44.2 | 37.3 | **46.6** | **35.3** |
| F | Score of A, band of moved bouts | 6.7† | 6.5 | **19.9** | **17.9** | **41.5** | **48.4** |
| F | Score of E, band of moved bouts | 4.7 | 4.5 | 4.5 | 5.5 | 4.4 | 5.0 |
| F | Score of E2, band of moved bouts | 4.2 | 4.2 | 4.0 | 5.0 | 4.7 | 6.2 |
| G | Score of A, band of equally busy moments (new, see below) | 5.0 | 5.0 | 6.1 | 5.3 | 5.8 | 4.8 |

A quiet state pushes the score of C up, so the one-sided rule of T-3274 is called less often there (0.8 and 0.2%): it would hide a real drop.

**The same studies, one by one.** A cell and its first column are the same 2,000 studies with the same shuffles and weeks, so the rule of three standard errors is stricter than it says. Counted study by study, after the first run and on a review ([`extra.py paired`](../experiments/onset-shared-state/extra.py)): at the measured excess of the minute on 2022 and 2024 nothing differs by more than three (for the 15 s one rule does, [below](#the-other-two-windows)). At both ends D, E, G and F for the scores of E and E2 do not, and E2 does (+3.2 and −4.6), which the table shows as not moved.

**On 2023** the measured excess is +0.42 points and β = +0.31. By the plan's rule nothing is moved there: A gives 10.8% where it gives 8.3% placed evenly, B 6.8% (4.8%), F for the score of A 7.9% (5.7%), "a reaction" 5.9% (4.0%), "a drop is seen" 5.0% (3.6%), each 2.2 to 2.8 standard errors. Study by study each of the five differs by 3.7 to 4.5. At the ends of that range (β = −0.51 and +1.08) A gives 12.1 and 29.2%, B 8.9 and 22.9%, F for the score of A 10.6 and 24.1%. C is moved at the high end only (12.9%, and 8.5% at the low end where 7.5% is its rate). Across all eleven strengths D stays between 4.6 and 5.3%, F for the score of E between 4.2 and 5.2%, and E between 7.9 and 9.4%, which is too generous throughout as it is in T-4217.

The mean score of A is −0.25 points with the onsets placed evenly, and +0.6 and −1.0 at the two ends of 2022 and 2024, with nobody responding. T-2038 measured −1.0 points and asked for 4.

### The other two windows

- **`quarter`.** Fitted to the excess of the minute before, as the plan said, its ends (β = −0.68 and +0.56) give 25.6 and 22.1% for C, and 9.8 and 18.3% for A. That fit makes a state of the last 15 s stronger than the excess of the 15 s allows: the second count pointed this out. Fitted to the excess of the 15 s, after the first run ([`extra.py quarter`](../experiments/onset-shared-state/extra.py)), the ends are β = −0.40 and +0.41. At the measured excess itself, β = +0.04, nothing is moved by the plan's rule. Study by study one rule is: "a drop is seen" is called in 74 studies where it is called in 59 placed evenly (3.7 and 3.0%, 18 gained and 3 lost, 3.3 standard errors). At the high end C gives 15.2% where it gives 6.8% placed evenly, A 15.0% (8.6%), B 8.8% (5.2%), F for the score of A 10.2% (6.7%), "a reaction" 8.7% (4.5%) and "a drop is seen" 13.7% (3.0%). At the low end C gives 13.1% and "a drop is seen" 0.4%. The mean score of C at the high end is −4.4% with nobody responding, where T-3274 measured −10.3%. D, E and G are not moved at these ends.
- **How far the tables allow this for C.** In clicks of 20 s the world at β = +0.41 has +4.3%, which is what the tables measure and not an end of their range. Their upper end, +13.7%, lies beyond β = +1, which has +12.1% and at which "a drop is seen" is called in 49.2% of studies. So for C the ends above understate what is not excluded. Counted after the first run, 200 studies a world (`extra.py clicks`).
- **`around`.** A, B, C, F for the score of A and both rules of pages are not moved at any strength, up to β = ±2. The window is the same on both sides, and the mean score of A stays at −0.25 to −0.26 points at every strength. That is what came out on these tables and no law: on a single recording the seconds with a busy window can have another difference than the rest. G is found in 17% of studies at β = ±1 and in 53% at ±2, which is what a response would look like to it.

## What it shows

1. **The tables show no state before the onset, within the ranges above.** That needs no made-up world: it is a count before the 449 and 210 beginnings that have a listener.
2. **A state at the edge of those ranges, and on 2023 one of the measured size, changes a difference of after and before.** On 2022 and 2024 a state of the measured size changes one rule, "a drop is seen", by 0.7 points, with the 15 s before and counted study by study. A difference reads the ordinary course of a listener after a busy or a quiet stretch as a change. T-3946 measured that course over 20 s away from bouts: 0.24 of an excess stays. For a minute it was not measured apart from these worlds.
3. **Neither random moments nor moved bouts protect a difference.** B and F for the score of A rise as A does. Both compare with moments that were not chosen by what the listeners had been doing. Against moved bouts, which T-4217 found fair and little less able to see a silence (85.3% against 87.5%), the score of A is found in 18 to 20% at the ends of the range.
4. **At the ends of the range, for a state of the minute or of the 15 s, five comparisons are not moved: D, E, G and F for the scores of E and E2.** Three things stand against reading that as a recommendation. E is too generous without any state (6.2% here, 7.9 to 9.4% on 2023). E sees little of a silence of one listener in ten (6.8% at a true 5%, T-4217), and what any of the five finds of a response when a state is there was not measured. And with bouts of the same day on 2022 and 2024 the pattern is the reverse: E is found in 40.0% and F for its score in 35.9%, while A, C and F for the score of A are not moved ([below](#a-state-of-the-whole-recording)).
5. **Stronger states move D too, and only quiet ones:** 7.5% in `minute` at β = −2, 7.0 and 14.1% in `quarter` at −1 and −2. E is not moved in `minute` or `quarter` at any strength.
6. **Matching moments on the minute before (G) holds where the tables put the ends and fails against a stronger state of another shape.** In `minute` the placed second depends on the listeners through the very sum that G matches, so G is fair there by construction and its rate tests the program, not G. In `quarter`, which also reads only steps before the onset, G gives 5.6 and 5.8% at the ends fitted to the 15 s, 6.0 and 6.7% at the ends fitted the plan's way, 7.2 and 7.8% at β = −1 and +1, and 14.6 and 17.2% at −2 and +2.
7. **With the beginnings placed evenly and no state at all, A gives 8.6% and F for the score of A 6.7%,** where the reference of T-4217 gives 7.0 and 5.0%. The differences are 1.8 and 2.4 standard errors. Placing evenly also drops the bouts that are no beginnings and merges beginnings within 90 s, so this column is the reference of the grid and not a second measure of T-4217.

## A state of the whole recording

Here the bouts keep their times and come from a recording that shares something with the new one: its third by noise, its number of listeners, its quarter of the day, or its day.

| | Moved by the rule of the plan, of 12 comparisons | Cases of A in a study, 2022 and 2024 · 2023 |
| --- | --- | ---: |
| Reference | | 1,068 · 556 |
| `noise` | None, on either set | 1,067 · 550 |
| `company` | None, on either set | 1,060 · 553 |
| `hour` | E2 on 2022 and 2024: 49.0% where the reference gives 43.9%. None on 2023 | 1,065 · 552 |
| `day` | Seven on 2022 and 2024, four on 2023. Only E2 and G on both | 844 · 476 |

**`day` draws from few pairings, so its rates are not rates of a comparison. But on one set the pairing by day is not what a random pairing gives.** The second count found this, and it was counted again here ([`extra.py day`](../experiments/onset-shared-state/extra.py)). The 615 recordings with a bout of 2022 and 2024 lie on 206 dates and in 288 parts, a part being one date within a season and a length. 135 are alone in their part and lose their bouts. Of the 480 that keep a donor, 142 are in a pair, which has one arrangement, and 338 in parts of three to ten. On 2022 and 2024 the pairing by day gives the score of E −0.018 on average. 2,000 other dealings of the same recordings into parts of the same sizes give −0.001 on average, and 18 of them are as low. That is the lowest of six such counts: for A and E2 on the same set 744 and 148 dealings are as low, and on 2023 1,625, 1,079 and 1,308 for A, E and E2. So one set says that bouts of the same day find listeners that change less than a minute earlier, and the other does not. Why was not looked into: a split into which beginnings qualify and what the listeners score there would say whether it is a state that acts on the real onsets too.

## What the plan expected

None of the four came out as written. The program prints the same verdicts at the end of its [output](../experiments/onset-shared-state/output.txt).

| | Expected | What came out |
| --- | --- | --- |
| 1 | No comparison moved by a state of the whole recording | **No.** E2 in `hour` on one set, and `day` as above. The plan also said that it had no expectation for E2, so E2 in `hour` is counted against it by the stricter reading |
| 2 | `minute` at β = ±1: A, B, C and F for A moved with more found, E and G not moved, D moved less than A, G not too generous at any strength | **No, by its last clause.** G is too generous by the rule in one of 24 cells (6.1%, lower limit 5.1%), where it is fair by construction. The rest came out: D rises by 9 and 14 studies of 2,000, A by 968 and 475 |
| 3 | `around` at ±1: A, B, C and F for A not moved, D, E and G moved | **No.** D and E are not moved |
| 4 | `quarter` at ±1: D moved | **No.** At −1 only |
| 5 | At the fitted strength: no expectation | Nothing moved by the plan's rule, in any window. Study by study, five comparisons on 2023 in `minute`, and on 2022 and 2024 "a drop is seen" in `quarter` fitted to the 15 s |

The reason given for 3 was wrong for E: the minute before the onset and all but the last step of the minute after that E reads lie inside `around`, so it does not hold the minute before fixed. The minute before that one, which E compares with, lies outside. The second count named this before the two outputs were compared.

Both checks that stop the program came out: the counts of the pages on the tables as they are, and in the reference world the studies at p ≤ .05 that T-4217's output has, number for number.

## The order of things

On 28 December 2026, Moscow time, but for the last line.

| | |
| --- | --- |
| 22:11 | The plan is committed and pushed (`149f433331`), and the draft of #4582 is opened. |
| 22:16 | A run with four studies a cell, to see that the program ends. Its output was not read. |
| 22:17 | The program, its tests and twelve notes on rules settled while coding (`8226a93e1f`), pushed. |
| 22:17 to 22:36 | The first run, 56 cells, started 39 s after that commit. The second agent works meanwhile: its program is last written at 22:22 and its output at 22:32. |
| 22:42 | The output, the second program as it was left, the first two runs of `extra.py` and the first page (`4ad6724971`). |
| After | The two programs side by side, a review of the page by a third agent, and what it asked for: the counts study by study, the clicks of 20 s, and five more cells with the seeds of the second program. |
| 29 December | [A second review](../experiments/onset-shared-state/review.md#a-second-review-29-december-2026), of the whole change. Five statements, three tests and the arguments of `extra.py` corrected. No number of an output changed. |

The first run, the second count and the first page are in one commit, so their order cannot be read from the commits. It is as told here.

## The second count

A second agent, Claude Code with the same model, got the two plans, the tables and the second program of T-4217, and not the program of this page or any output. It wrote [`recount.py`](../experiments/onset-shared-state/recount.py) with seeds of its own. [Its output](../experiments/onset-shared-state/recount.txt), and [its report](../experiments/onset-shared-state/second-count.md). No person recounted, so this is a second count and not an independent one. Its two files are as it left them.

- **What the tables show:** the same to every digit printed. Both excesses with their ranges on both sets, the twelve single steps, and the eighteen fitted strengths.
- **The cells,** 12 on 2022 and 2024 and 8 on 2023, 2,000 studies each. In `minute` at β = +1: A 57.5% (57.0% here), B 45.8% (45.9%), C 19.4% (19.9%), F for A 47.7% (48.4%), D 4.9% (5.2%), E 7.1% (5.5%, 2.1 standard errors apart), G 4.4% (4.8%). In `quarter` at +1: C 49.2% (51.6%), G 7.0% (7.8%). In `around` at +1: G 16.5% (17.5%). In `day`: E 39.5% (40.0%). In `hour`: E2 48.2% (49.0%), moved there too.
- **All 240 pairs of shares** (`extra.py agree`): 15 lie more than two standard errors apart where about 11 would for separate draws, and 2 more than three. Those two are one event, A and the rule that needs A, in `day` on 2023 (A 6.7% here and 9.6% there). The shares of one cell depend on each other, so the 240 are not separate draws and the count of 15 shows little.
- **With the seeds of the second program this one gives its counts, number for number,** in all eight cells tried: the reference, the beginnings placed evenly, `minute` at β = +1, `company`, `hour` and `day` on 2022 and 2024, `company` and `day` on 2023 (`extra.py seeds`). Every comparison but G, whose sets the two programs draw in different ways. So what lies between the two outputs is seeds. The plan fixes the order of the random numbers, and the second program takes its loader and its draws of weeks from the second program of T-4217. Equal counts under equal seeds therefore show that the two texts apply the same rules, and no more.
- **It read expectations 1, 3 and 4 as failed too.** The second came out in its count: its cells do not include the one where G is too generous here.
- **Thirteen places where the plan was silent or unclear,** each with the reading it chose, are in its report. One can change counts: "the number of listeners of the recording" could be the `whales` column, which differs from the rows of listeners in 267 of the 615 recordings of 2022 and 2024. Both programs took the rows.
- **What it found wrong in the design** is taken up above: G fair by construction in `minute`, `around` no world where nothing is there, `day` few pairings, `quarter` fitted to the wrong excess, and that the cells at the fitted strengths belong before the grid of strengths, because the grid goes beyond what the tables allow.

A third agent then read the page against the outputs. [Its findings and what was done with each](../experiments/onset-shared-state/review.md): no number of a table was wrong, ten statements were, and six things were missing.

## Limits

- **A state that begins with the onset and shows in the listeners only afterwards** looks like a response in these tables. No comparison here tells the two apart, and no world here has it.
- **The state of part 2 is read from the listeners' own clicks,** summed over the listeners of a recording. A state that their clicks do not show is not there. With one listener the state moves in steps of a twelfth, with five in far smaller ones, so the same β leans hardest on recordings with one listener.
- **Three windows and one curve.** A real state can have another shape.
- **The fitted strengths come from the same tables,** one number for each set. The ends of a range are not what the tables show. They are what the tables do not exclude, and for C they understate it.
- **"Moved" by the plan's rule compares two cells as if they were apart.** Study by study it was counted only for the fitted cells of `minute` and of `quarter` fitted to the 15 s. Every other "not moved" on this page is by the plan's rule.
- **No response was put in.** What each comparison finds of a planted response is in T-4217, for moved bouts only. G has no such number. *Note of 29 December 2026: [T-5027](onset-planted.md) put the responses of T-4217 into the worlds of this page. At the ends of what the tables allow, a state of the minute before takes a silence of one listener in twenty from 46% of studies found by A to 16 and 78%. By the plan's rule none of the five that kept their rate here kept its sight: D moves by up to 4 points as a page would call it, G by 6 against a state of the 15 s and not at all against a state of the minute, where it is fair by construction, and E sees little of a silence in any world.*
- **One place and one kind of record.** Northeast Channel, one detector, 5-s steps, recordings of 5 and 9 minutes.
- **Weeks redrawn come from the weeks we have,** 59 and 26. Fixed records were not run.
- **Exploratory.** I had every output of T-4217 and T-2748 before the plan.

## Test your own comparison

```python
import sys; sys.path.insert(0, "tools")
from onset_bench import false_alarm

print(false_alarm(my_test, state=("minute", 0.5), studies=200))     # also "quarter", "around"
print(false_alarm(my_test, state="noise", studies=200))             # also "company", "hour", "day"
```

`my_test(study, rng)` is as in [T-4217](onset-bench.md#test-your-own-comparison). For 2022 and 2024, β = −0.60 and +0.51 are the ends of what the tables allow for `minute`, −0.40 and +0.41 for `quarter`.

## Repeat it

```sh
python3 -I experiments/onset-shared-state/state.py | diff experiments/onset-shared-state/output.txt -     # 18 minutes on twelve cores
python3 -I experiments/onset-shared-state/state.py --measure                                              # what the tables show, seconds
python3 -I tools/test_onset_bench.py                                                                      # 37 tests
python3 -I experiments/onset-shared-state/extra.py | diff experiments/onset-shared-state/extra.txt -      # the six runs after the first, 7 minutes on fourteen cores
python3 -I experiments/onset-shared-state/recount.py measure                                              # the second program
python3 -I tools/onset_bench.py | diff experiments/onset-bench/output.txt -                               # the table of T-4217, unchanged
```

Standard library only, tested with Python 3.13. Seeds are fixed, and the output does not depend on the number of processes. The tables are checked by SHA-256 before anything runs.

Sound: University of New Hampshire and JASCO Applied Sciences, [AEON](https://doi.org/10.25921/3xxc-dy12), [S-AEONL](../SOURCES.md#s-aeonl-aeon-slow-clicks). Tables: @abarsegov, T-2038. The rules of the comparisons belong to their pages.
