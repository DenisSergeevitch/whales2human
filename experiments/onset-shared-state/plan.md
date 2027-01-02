# Plan: do the onset comparisons of hunting records hold when the caller shares a state with the listeners and nobody responds?

Written on 28 December 2026, before any comparison was run in any world described here. Owner @lari4, the work by Claude Code (Fable 5.2).

**A check of methods. Exploratory.** No whale is tested, no published result is rescored and no finding can change. Every recording here was used before, and I have read the outcomes listed under [Seen before](#seen-before).

## Why

[T-4217](../../tools/onset-bench.md) measured how often six onset comparisons say "found" when the bouts of slow clicks are moved to other recordings. Its first limit: "Moved bouts share nothing with the listeners. No hour, noise or company in common. A real beginning has all three, so real false alarms can be higher. A world where listeners and caller share a state and nobody responds was not made." Its open-track row asks for that world first. This plan makes it.

**The closest result** is T-4217 itself, on the same recordings: every table of [T-2038](../../discoveries/slow-click-listeners.md), both sets. What would separate the two explanations of a score, a response and a shared state, is a comparison that keeps its rate when the onset depends on what the listeners were doing and no click is changed.

Other work near this, none of which gives these rates:

- [T-3946](../../theories/current/quiet-baseline.md) by @raphaelorlev: away from bouts, 0.24 of a direction's excess of clicks in the latest 20 s is still there in the next 20 s. So a listener that was busy is, on average, less busy next, with no bout at all. It adjusts one score for this and measures no false alarms.
- [T-2748](../../theories/current/slow-two-ways.md#a-warning-for-work-on-these-tables), by the same owner: two kinds of comparison moment gave a false effect on tables with no reaction.
- [T-2537](../../theories/current/dolphin-buttons.md) and [T-1522](../../discoveries/group-keeps-course.md), in the row "forget a state that both sides share" of [T-2805](../../theories/current/chance-summary.md): a hidden state drove both sides and the rule said yes. Other animals and other records.
- Open: [#4500](https://github.com/DenisSergeevitch/whales2human/pull/4500) by @eugeneasib builds a shared phase for made-up encounters of tags and another rule. [#4556](https://github.com/DenisSergeevitch/whales2human/pull/4556) by @rocketmandrey asks what a shared change of hours does to overlapping dives. Neither runs onset comparisons of these tables.

The fields of a research plan that concern whales (acoustic distinction, caller, recipient, behaviour, horizon) do not apply: in every world here the onset is put where no listener of the recording heard it.

**What this can resolve.** Whether the limit above costs anything, for which comparison and for which kind of state. It passes no check of the progress bar.

## Records

The tables of T-2038 by @abarsegov, unchanged, in [`experiments/slow-listeners/`](../slow-listeners/), made from AEON recordings of the Northeast Channel ([S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks)). The same nine files and SHA-256 as in [the plan of T-4217](../onset-bench/plan.md#records). The program stops on any other file.

Two sets of records, never mixed: **test** is 2022 with 2024, **development** is 2023. Nothing is fitted on one set and used on the other.

The words *recording*, *bout*, *listener*, *step*, *active*, *week*, *beginning* and *case* are those of that plan, copied here:

- A **recording** is one row of `recordings.csv` with its length in seconds and its `noise`. Every recording with a bout is 293 or 533 s long.
- A **bout** is one row of `bouts.csv`: `begin`, `end` and `gap` in seconds.
- A **listener** is one row of `listeners.csv` with `who` equal to `listener`. Character *k* of `clicks_in_5s`, read as a base-36 digit, is its number of clicks in **step** *k*, the seconds from 5*k* to 5*k* + 5. A step is **active** with two clicks or more.
- The **week** of a recording is the whole number of minutes from 1970 to the time in its name (UTC), divided by 10,080 and rounded down.
- A **beginning**: the bouts of a recording in the order of `begin`. A bout counts if `begin` is more than 90 s after the `begin` of the bout before it in that recording, counted or not, and 60 ≤ `begin` ≤ length − 60.
- A **case** is one listener of the recording at one beginning.

## The world of T-4217, kept as the reference

**Moved bouts, weeks redrawn**, exactly as in [that plan](../onset-bench/plan.md#records-where-nothing-is-there) with its note 11. Take the recordings of a set that have a bout. Group them by table (season) and by length (under 400 s or not). Sort each group by name, shuffle it into a ring, and give every recording all bouts of the next one. Then take the weeks that hold a recording with a listener and draw as many of them with replacement. A recording in a week drawn for the *m*-th time gets the bouts of the recording *m* places on in its ring. If *m* is a multiple of the size of the ring, it gets none.

A **study** is one such world with one seed. `random.Random(seed)` shuffles the groups in the order of (table, short before long), then draws the weeks. Every cell here has 2,000 studies with seeds 0 to 1,999.

## Part 1. A state of the whole recording: hour, noise, company, day

In the reference a bout can come from any recording of its season. Here it comes from a recording that shares something with its new one. Each group of the reference is split into parts, and a ring is made inside every part. A part of one recording loses its bouts. Nothing else changes: the bouts keep their times, and no listener of the new recording heard them begin.

| World | The parts of a group |
| --- | --- |
| `noise` | The recordings of the group in the order of (`noise` as a number, name). The one at place *k* of *n*, counted from 0, is in part `floor(3k / n)`. So three parts of equal size: quiet, middle, loud. |
| `company` | By the number of listeners of the recording: 0, 1, 2, 3 or more. |
| `hour` | By the hour in the name (UTC): 0 to 5, 6 to 11, 12 to 17, 18 to 23. |
| `day` | By the date in the name (UTC). The recorder takes a recording every 20 minutes, so two recordings of one day are 11 minutes or more apart. |

The parts are shuffled in the order of (table, short before long, part), each sorted by name first.

## Part 2. A state of the minute: the onset is put where the listeners were busy, or quiet

Here a bout is moved as in the reference and then gets a new time in its new recording. The time depends on the clicks of the listeners there. No click is changed.

**The state.** For a recording with *n* listeners and a step *i*, three windows:

- `minute`: the share of active steps among steps *i* − 12 to *i* − 1, over all listeners. That is the sum of active steps divided by 12*n*.
- `quarter`: the same among steps *i* − 3 to *i* − 1, divided by 3*n*.
- `around`: the same among steps *i* − 12 to *i* + 11, divided by 24*n*.

Call this share *z*(*i*). In `minute` and `quarter` it reads only steps before the onset step. So the listeners' records from the onset on are what they would have been anyway, and whatever a comparison finds there is the ordinary course of a listener after a busy or a quiet stretch. In `around` the state covers the minute after as well: the onset falls inside a stretch that is busy or quiet on both sides. From these tables alone that cannot be told from listeners that go on, or stay silent, because of the onset. It is here to show what a state that outlasts the onset does to each comparison, and no real score can be held against it.

**The new time.** After the bouts are moved, for every recording of the study with a listener, take the beginnings of the bouts it was given, in the order of `begin`. Each gets a time *u* from the whole seconds 60, 61, … up to length − 60, drawn with a chance proportional to exp(β × *z*(`round(u / 5)`)). The beginning becomes a bout with `begin` = *u*, `end` = *u* + its old `end` − its old `begin`, and its `gap`. The bouts of the recording that were not beginnings are left out. The rules of a beginning, and every rule of a comparison, are then applied to these bouts as to any others. Two that land within 90 s of each other leave one beginning.

**The strength.** β is one of −2, −1, −0.5, −0.25, 0, +0.25, +0.5, +1, +2. With β above zero the onset prefers moments after a busy stretch, below zero after a quiet one. With β = 0 every second is as likely as any other, in every window alike: the reference of this part.

**Order of random numbers.** One `random.Random(seed)`: the shuffles, the weeks, then one `random()` for each beginning, by unit (drawn week, then name) and by `begin`. The time is the first second, counted up from 60, at which the running sum of the chances passes that number times their total.

## How much of such a state the tables show

Measured on the tables as they are, each set apart, with every bout in its own recording. It reads only steps before the onset, where no response to the onset can be.

For a case with onset step *i* = `round(begin / 5)`: *x* is the number of active steps of the listener among *i* − 12 to *i* − 1, and *c* is the mean of the same number over every whole second *u* from 60 to length − 60, taken at step `round(u / 5)`. The **excess of the minute before** is Σ(*x* − *c*) / (12 × cases). The **excess of the quarter before** is the same with steps *i* − 3 to *i* − 1 and 3 × cases. Both get a 95% range from 1,000 draws of whole weeks (the 26th to the 975th of the sorted draws), with the draws of T-4217. The twelve single steps before the onset are printed too.

**The fitted strength.** For each set and each window, β* is the strength at which that window would give the measured excess of the minute before on the tables as they are. For a case, the expected *x* under the tilt is Σ exp(β *z*(`round(u / 5)`)) *x*(`round(u / 5)`) / Σ exp(β *z*(`round(u / 5)`)), summed over the whole seconds *u*, where *z* belongs to the recording and *x* to the listener. β* solves Σ(expected *x* − *c*) / (12 × cases) = the measured excess, by halving the interval from −8 to +8 sixty times. The two ends of the range of the measured excess are fitted the same way. If an end lies outside what −8 to +8 can give, that is printed and the cell is left out.

Three more cells for each window on the test set and for `minute` on the development set: at β* and at the β of both ends.

## The comparisons

A, B, C, D, E, E2 and F, with every rule and constant as in [the plan of T-4217](../onset-bench/plan.md#the-comparisons), run by the same program. In short:

| | The score | What it is compared with |
| --- | --- | --- |
| A | Share of active steps in the minute after a beginning, minus the minute before | Zero, with a range from drawing whole weeks |
| B | The same | 200 sets with every beginning at a random moment of its recording |
| C | Clicks in the 20 s after the second slow click over clicks in the 20 s before the first | The same ratio over every other start time of the same listener, range of weeks |
| D | Of the listeners active in two of the three steps before, the share active in one of the next three | 200 sets of random moments with the same gate |
| E | Size of a listener's change across the beginning, minus the size of its change a minute earlier | Zero, range of weeks |
| E2 | The same for listeners with 30 clicks or more before the onset step | Zero, range of weeks |
| F | The scores of A, E and E2 | 200 sets with the bouts moved anew |

Three things are fixed here that the plan of T-4217 left to its result page.

- **A band counts the score as one more set:** p = 2 × (sets at least as far on the nearer side + 1) / 201. Only this reading is judged, for B, D, F and G. The reading of that plan is printed beside it. The rule "a reaction" of T-2038 takes B as that plan counted it, which is how its page does.
- **F is run for the score of E2 too.**
- **F moves the bouts anew in the way of the reference:** rings of the whole group, the bouts at their own times. In no world of this plan does F know about the state. That is how a page would run it.

**One comparison is new. G: the score of A against moments that the listeners left equally busy.** For a beginning with onset step *i* = `round(begin / 5)`, *k* is the number of active steps among *i* − 12 to *i* − 1, summed over the listeners of the recording. In each of 200 sets the beginning gets a time drawn evenly from the whole seconds *u* from 60 to length − 60 of its recording at which the same sum, taken at `round(u / 5)`, equals *k*. There is always at least one. The score of A is taken there. p from the band, with the score as one more set. No page has used G. It is what a reader of this bench would try first against a state of the minute before, so it is tested with the others.

**Order of random numbers after the placing:** 200 sets of random moments for B and D, 200 moves for F, 200 sets for G. In the reference and in part 1 the numbers of A to F are then those of T-4217's program for the same seed.

## What is reported

For every cell and comparison: the studies with p ≤ .05 of 2,000, the share with its 95% Wilson limits, and the mean score. For every cell of part 2: the excess of the minute before and of the quarter before that the world produced, counted on its beginnings as on the real ones and averaged over the studies. For part 1: the mean number of cases of A in a study, because parts of one recording lose bouts.

Cells:

| | Test set | Development set |
| --- | --- | --- |
| Reference | 1 | 1 |
| Part 1 | 4 worlds | 4 worlds |
| Part 2, the grid | 3 windows × 8 strengths, and β = 0 once | `minute` × 8 strengths, and β = 0 once |
| Part 2, fitted | 3 windows × 3 strengths | `minute` × 3 strengths |

All with weeks redrawn. Fixed records are not run.

## What counts as failing

Decided now.

- A comparison is **too generous** in a cell if the lower Wilson limit of its share at p ≤ .05 is above 5%, or above 2.5% for the rule of T-3274.
- A comparison is **moved by the state** in a cell if its share differs from the share in its reference cell by more than three standard errors: |*p*₁ − *p*₂| > 3 × √(*p*₁(1 − *p*₁)/2000 + *p*₂(1 − *p*₂)/2000). The reference cell is the reference world for part 1 and β = 0 for part 2, on the same set. Three and not two, because about 600 pairs are compared.
- **The program fails, and no table is published,** if either of these does not come out:
  1. On the tables as they are, the cases and scores that T-4217 printed: for the test set A 1,047 cases at 512 beginnings in 54 weeks, score −0.010, C −0.103, D 275 listeners and 0.713, E 611 cases at 246 beginnings in 47 weeks and −0.0124, E2 514 cases and −0.0292.
  2. In the reference world, the studies at p ≤ .05 that T-4217's [output](../onset-bench/output.txt) has for weeks redrawn. Test set: A 140, B 123, C 124, D 124, E 125, E2 877, F for A 117, F for E 111, rule of T-2038 73, rule of T-3274 73. Development set: A 167, B 127, C 158, D 123, E 170, E2 387, F for A 120, F for E 113, 78 and 75. B, D and F here as that plan counted them.

Both are arithmetic. No check of this plan rests on a rate that I expect.

## What I expect, and what would count against it

1. **Part 1: no comparison is moved in any of the four worlds.** Every score is a difference or a ratio inside one recording. Against it: any comparison moved, in either set.
2. **`minute`, at β = +1 and at β = −1 on the test set: A, B, C and F for the score of A are moved, each with more studies found. E and G are not moved, and G is not too generous at any strength.** A busy minute is followed by a less busy one with no onset at all (T-3946), and A, B, C and F for A read exactly that. E compares the change with the same listener's change a minute earlier, and G with moments after an equally busy minute. D is gated on the three steps before, so I expect it moved less than A: the rise of its share over β = 0 smaller than that of A, at both strengths. Against it: A, B, C or F for A not moved at ±1; E or G moved; G too generous; D rising as much as A.
3. **`around`, at β = ±1 on the test set: A, B, C and F for A are not moved. D, E and G are moved.** The minute after is as busy as the minute before, so a difference stays at zero, and a comparison that holds the minute before fixed sees the minute after stand out. Against it: any of the first four moved, or any of the last three not moved.
4. **`quarter`:** no expectation, except that D is moved at ±1. **E2:** no expectation in any world. It is far too generous in the reference already.
5. **At the fitted strength:** no expectation. I do not know the excess of the minute before. If the range of the measured excess holds zero, the page says that the tables show no state of this kind, and gives the rates at both ends of the range.

If 2 and 3 both come out, no comparison of the seven holds against both shapes of a state, and the page says so. If G holds in `minute` and fails in `around`, it is no general cure and the page says that too.

## Seen before

- Everything of T-4217, my own page: its outputs, both programs, the rates of every comparison in the reference world.
- All outputs of T-2748, my own page.
- The printed outputs of T-2038 (`test.txt`, `after.txt`) and of T-3274 (`chance.txt`), read for T-4217 a day ago. They may hold the level before a beginning and by chance. They were not read again for this plan, and I recall no such number except "27.1% of the time in the minute before" from the page of T-2038.
- The lead of T-3946: 0.24 of an excess stays.
- For this plan, counted from the tables: the gaps between recordings (20 minutes), the lengths, the listeners in a recording, the hours and the range of `noise` of the recordings with a bout and a listener, and how many have another within an hour (134 of 316, 129 of 252, 113 of 226). No level of clicks before or after a beginning was counted, at real or at moved bouts.

## What this cannot show

- **Whether a page's finding is right.**
- **A state that begins with the onset and shows in the listeners only afterwards.** In these tables it looks like a response. No comparison here can tell the two apart, and no world here has it without `around` having it on both sides.
- **A state that the listeners' clicks do not show.** The state of part 2 is read from the listeners' own clicks. Part 1 takes what the tables give of the rest: hour, noise of the recording, number of listeners, day.
- **Other shapes.** Three windows and one curve, exp(β*z*). A real state can have another.
- **The fitted strength is fitted on the same tables,** to one number of each set.
- **Other records.** One place, one detector, 5-s steps, recordings of 5 and 9 minutes.
- **New seasons.** Weeks redrawn come from the same 59 and 26 weeks.
- **Power.** No response is put in. What each comparison finds of a planted response is in T-4217, for the reference world only. G has no such number.

## Repeat it

```sh
python3 -I experiments/onset-shared-state/state.py              # every cell
python3 -I tools/test_onset_bench.py                            # offline tests
```

Standard library only. The output goes to `experiments/onset-shared-state/output.txt`, the result page to `tools/onset-state.md`. A second program is written from this plan and the tables alone, by a second agent, before it sees the first program or any output.

## Notes after this plan

Rules settled while coding are added here with a date, before the first run in any world of this plan.

**28 December 2026, with the program and its tests written and before any run in any world of this plan.**

1. **Nothing was scored yet.** The tests count parts, rings, new times and equally busy moments on the development tables and on made-up listeners, and read no score. To see that the program ends it was run once with four studies a cell (`--studies 4`). Its output went to a file that I did not open: I read the exit code, the number of lines and the number of cells (56).
2. **A whole second is never half a step,** so `round(u / 5)` has no ties to settle.
3. **The parts of part 1 are made of all recordings with a bout,** with or without a listener, as the groups of the reference are. In `company` the recordings without a listener are a part of their own: their bouts go round among themselves and reach no listener. A recording in a week drawn for the *m*-th time gets the bouts of the recording *m* places on in the ring of its part, and none if *m* is a multiple of the size of that ring.
4. **The new time of part 2** is kept as a whole number of seconds. The chances are summed in the order of the seconds, and the draw takes the first second whose running sum is above `random()` times the total, the last second if none is.
5. **The beginnings that get a new time** are those of the bouts a recording was given, by the rules of a beginning in the recording that gets them.
6. **The excess that a world produced** is counted in each study on the beginnings that A reads there, after the rules of a beginning are applied again: Σ(*x* − *c*) / (12 × cases), and the same with 3. The cell prints the mean of its studies.
7. **In the measured excess** the *x* and *c* of the cases of one beginning are summed over the listeners of the recording first. It is a ratio of sums over cases, so nothing changes. The weeks of its range are the weeks with a case.
8. **The fitted strength** is used with all its digits and printed with three. The halving assumes that the excess rises with β, and the program checks that the measured excess lies between the values at −8 and +8.
9. **"Moved, each with more studies found"** in expectation 2 means moved by the rule of three standard errors and more studies at p ≤ .05 than at β = 0. The rise of D and of A is the difference of those numbers of studies.
10. **The fitted cells are compared with β = 0** like the cells of the grid. Expectation 2 reads "G is not too generous at any strength" over every cell of `minute`, both sets, β = 0 and the fitted ones among them.
11. **The second check that stops the program** is made only with 2,000 studies a cell.
12. **The tool.** The worlds and G are in `tools/onset_bench.py`, so that `false_alarm(..., state=...)` can try any comparison in them. Without `state` and without G every number of that program is as before: G draws after everything else.
