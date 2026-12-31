# Plan: what do the onset comparisons of hunting records find of a response when the caller shares a state with the listeners?

Written on 29 December 2026, before any response was put into any world with a state, and before G was run with any response. Owner @lari4, the work by Claude Code (Fable 5.2).

**A check of methods. Exploratory.** No whale is tested, no published result is rescored and no finding can change. Every recording here was used before, and I have read the outcomes listed under [Seen before](#seen-before).

## Why

[T-4217](../../tools/onset-bench.md) measured what six onset comparisons find of a response put into the listeners' records, with the bouts of slow clicks moved to other recordings. [T-4582](../../tools/onset-state.md) then put the moved onsets where the listeners had been busier or quieter, changed no click, and measured false alarms. Five comparisons kept their rate at the ends of what the tables allow: D, E, G and F for the scores of E and E2. Its page says why that is no recommendation yet: "what any of the five finds of a response when a state is there was not measured", and among its limits: "No response was put in. What each comparison finds of a planted response is in T-4217, for moved bouts only. G has no such number." Its open-track row asks for "what E and D find of a planted response when a state is there". This plan measures it.

**The closest result** is T-4582 with T-4217, on the same recordings: every table of [T-2038](../../discoveries/slow-click-listeners.md), the set of 2022 with 2024. What would separate a response from a shared state is a comparison that keeps its rate when the onset depends on what the listeners were doing and still finds a response that was put in. T-4582 measured the first half. This measures the second.

Other work near this, none of which gives these numbers:

- Open: [#4933](https://github.com/DenisSergeevitch/whales2human/pull/4933) by @weals-theater takes the placing of T-4582 as a limit on a test for a lull after the last slow click, and measures what that one test could detect. It runs none of the comparisons here.
- [T-3946](../../theories/current/quiet-baseline.md) by @raphaelorlev: away from bouts, 0.24 of an excess of clicks in 20 s is still there in the next 20 s. That is the ordinary course which a state turns into a score.

The fields of a research plan that concern whales (acoustic distinction, caller, recipient, behaviour, horizon) do not apply: in every world here the onset is put where no listener of the recording heard it, and the response is made up.

**What this can resolve.** For each comparison, whether a state of the size that the tables allow hides a response, adds to one, or leaves its chance of being found alone. It passes no check of the progress bar.

## Records

The tables of T-2038 by @abarsegov, unchanged, in [`experiments/slow-listeners/`](../slow-listeners/), made from AEON recordings of the Northeast Channel ([S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks)). The same nine files and SHA-256 as in [the plan of T-4217](../onset-bench/plan.md#records). The program stops on any other file.

Only the **test** set is used: 2022 with 2024. T-4217 planted there and nowhere else. 2023 is not run.

The words *recording*, *bout*, *listener*, *step*, *active*, *week*, *beginning* and *case* are those of the two plans, copied here:

- A **recording** is one row of `recordings.csv` with its length in seconds. Every recording with a bout is 293 or 533 s long.
- A **bout** is one row of `bouts.csv`: `begin`, `end` and `gap` in seconds.
- A **listener** is one row of `listeners.csv` with `who` equal to `listener`. Character *k* of `clicks_in_5s`, read as a base-36 digit, is its number of clicks in **step** *k*, the seconds from 5*k* to 5*k* + 5. A step is **active** with two clicks or more.
- The **week** of a recording is the whole number of minutes from 1970 to the time in its name (UTC), divided by 10,080 and rounded down.
- A **beginning**: the bouts of a recording in the order of `begin`. A bout counts if `begin` is more than 90 s after the `begin` of the bout before it in that recording, counted or not, and 60 ≤ `begin` ≤ length − 60.
- A **case** is one listener of the recording at one beginning.

## The worlds

Eight, all with weeks redrawn. Each is made exactly as in its plan, by the same program ([`tools/onset_bench.py`](../../tools/onset_bench.py)).

**Moved bouts, weeks redrawn** ([plan of T-4217](../onset-bench/plan.md#records-where-nothing-is-there), with its note 11). Take the recordings of the set that have a bout. Group them by table (season) and by length (under 400 s or not). Sort each group by name, shuffle it into a ring, and give every recording all bouts of the next one. Then take the weeks that hold a recording with a listener and draw as many of them with replacement. A recording in a week drawn for the *m*-th time gets the bouts of the recording *m* places on in its ring. If *m* is a multiple of the size of the ring, it gets none.

**A new time for every beginning** ([plan of T-4582](../onset-shared-state/plan.md#part-2-a-state-of-the-minute-the-onset-is-put-where-the-listeners-were-busy-or-quiet), with its notes 4 and 5). After the bouts are moved, for every recording of the study with a listener, take the beginnings of the bouts it was given, in the order of `begin`. Each gets a time *u* from the whole seconds 60, 61, … up to length − 60, drawn with a chance proportional to exp(β × *z*(`round(u / 5)`)). For a recording with *n* listeners and a step *i*, *z*(*i*) is the share of active steps over all listeners in a window: in `minute` among steps *i* − 12 to *i* − 1, divided by 12*n*; in `quarter` among steps *i* − 3 to *i* − 1, divided by 3*n*. The beginning becomes a bout with `begin` = *u*, `end` = *u* + its old `end` − its old `begin`, and its `gap`. The bouts of the recording that were not beginnings are left out. The rules of a beginning are then applied to these bouts again. The time is the first second, counted up from 60, at which the running sum of the chances is above `random()` times their total, the last second if none is.

| | World | Made how |
| --- | --- | --- |
| R | Reference | Moved bouts at their own times. The world of T-4217. |
| U | Placed evenly | A new time with β = 0: every second as likely as any other. The reference of the six below. |
| M− | `minute`, low end | β fitted to the low end of the range of the excess of the minute before. T-4582 printed −0.596. |
| M+ | `minute`, high end | The same for the high end, +0.511. |
| Q− | `quarter`, low end | β fitted to the low end of the range of the excess of the quarter before, −0.396. |
| Q+ | `quarter`, high end | The same for the high end, +0.411. |
| M−1 | `minute`, β = −1 | Beyond what the tables allow. For the shape only. |
| M+1 | `minute`, β = +1 | The same. |

With β below zero the onset prefers a moment after a quiet stretch of the listeners, above zero after a busy one. In all eight the listeners' records from the onset on are what they would have been anyway, until a response is put in.

**The fitted strengths** are computed again by the rule of T-4582 and used with all their digits. On the tables as they are, every bout in its own recording: for a case with onset step *i* = `round(begin / 5)`, *x* is the number of active steps of the listener among *i* − 12 to *i* − 1, and *c* the mean of the same number over every whole second *u* from 60 to length − 60, taken at step `round(u / 5)`. The excess of the minute before is Σ(*x* − *c*) / (12 × cases), with a 95% range from 1,000 draws of whole weeks (the 26th and the 975th of the sorted draws, the draws of T-4217). The excess of the quarter before is the same with steps *i* − 3 to *i* − 1 and 3 × cases. For a window, the expected *x* of a case under the tilt is Σ exp(β *z*) *x* / Σ exp(β *z*), summed over the whole seconds *u*, with *z* and *x* at step `round(u / 5)`. β solves Σ(expected *x* − *c*) / (width × cases) = an end of the range, by halving the interval from −8 to +8 sixty times. `minute` is fitted to the ends of the excess of the minute, and `quarter` to the ends of the excess of the quarter with *x* over its three steps, as [`extra.py quarter`](../onset-shared-state/extra.py) of T-4582 did after its second count.

The windows `around` and the four worlds of a whole recording (noise, company, hour, day) of T-4582 are not run. `around` is no world where nothing is there, three of the four moved nothing, and `day` has too few pairings to give a rate.

## The responses

Put into the listeners' records after the onsets have their place and before any comparison reads them, by the rules of [T-4217](../onset-bench/plan.md#planted-responses) with its note 7. Step *f* = `floor(begin / 5)`, where `begin` is the time the beginning has in the study.

- **Silence at 10%.** Every case, with a chance of 10%, has no clicks in steps *f* to *f* + 12.
- **Silence at 5%.** The same with a chance of 5%. New here. T-4217 found a silence at 10% in 85 to 88% of studies by three comparisons, which leaves little room to see a gain.
- **Exchange at 30%.** At every beginning whose recording has two listeners 30 degrees apart or more (the short way round), with a chance of 30% one such pair, drawn evenly, exchanges its clicks in steps *f* to *f* + 12.

Silence: one `random()` for each listener in the order of the table, at each beginning. Exchange: where the recording has a pair, `random()`, then `randrange` over the pairs in the order of the table, and the pair exchanges if the first number is below 0.30. A later beginning of the same recording is planted on top of an earlier one. Steps past the end of the recording are left out. A recording that was drawn twice is planted twice, apart.

**The state is read before the response.** The place of an onset depends on the listeners' records as they were. The comparisons, and the moments that B, D, F and G compare with, read the records with the response in them, as they would in a real study.

## The comparisons

A, B, C, D, E, E2 and F for the scores of A, E and E2, with every rule and constant as in [the plan of T-4217](../onset-bench/plan.md#the-comparisons), and G as in [the plan of T-4582](../onset-shared-state/plan.md#the-comparisons). In short:

| | The score | What it is compared with |
| --- | --- | --- |
| A | Share of active steps in the minute after a beginning, minus the minute before | Zero, with a range from drawing whole weeks |
| B | The same | 200 sets with every beginning at a random moment of its recording |
| C | Clicks in the 20 s after the second slow click over clicks in the 20 s before the first | The same ratio over every other start time of the same listener, range of weeks |
| D | Of the listeners active in two of the three steps before, the share active in one of the next three | 200 sets of random moments with the same gate |
| E | Size of a listener's change across the beginning, minus the size of its change a minute earlier | Zero, range of weeks |
| E2 | The same for listeners with 30 clicks or more before the onset step | Zero, range of weeks |
| F | The scores of A, E and E2 | 200 sets with the bouts moved anew, rings of the whole group, the bouts at their own times |
| G | The score of A | 200 sets with every beginning at a moment that the listeners of its recording left equally busy in the minute before |

A band (B, D, F, G) counts the score as one more set: p = 2 × (sets at least as far on the nearer side + 1) / 201. The rule "a reaction" of T-2038 is p of A ≤ .05 and p of B ≤ .05, with B as the plan of T-4217 counted it (without the one more). The rule "a drop is seen" of T-3274 is at most 25 of 1,000 draws at or above 0, and a score of C at or below −0.094.

**Order of random numbers in a study.** One `random.Random(seed)`: the shuffle of every group in the order of (table, short before long), the weeks, one `random()` for each beginning that gets a new time, by unit (drawn week, then name) and by `begin`, then the response, then 200 sets of random moments for B and D, 200 moves for F, 200 sets for G.

## Cells and seeds

| | Studies | Seeds |
| --- | ---: | --- |
| Nothing there, each of the 8 worlds | 2,000 | 0 to 1,999 |
| Each of the 3 responses in each of the 8 worlds | 5,000 | 10,000 to 14,999 |

So 16,000 studies without a response and 120,000 with one. The seeds are the same in every world, so two cells of one kind share their shuffles and their weeks.

## What is reported

For every world, response and comparison:

- **Found as a page would call it:** the studies with p ≤ .05 of 5,000, the share with its 95% Wilson limits, and the mean score.
- **Found at a true 5%:** the share at the largest p among the 2,000 studies without a response of the same world at which at most 5% of them are found (note 9 of T-4217). For a comparison that the state fools, this takes the state as known, which no page can. It says how much of what is found is sight and not the state. The two rules of pages have no p and get no such number.
- **Against the beginnings placed evenly,** for the six worlds with a state: the same response in U, study by study. *Gained* are the studies found in the world and not in U, *lost* the reverse, and the two **differ** if |gained − lost| > 3 × √(gained + lost). That is the count that T-4582 made [after a review](../onset-shared-state/extra.py) and found stricter than comparing two shares as if they were apart. The shares as if apart are printed beside it. Both readings of "found" are compared, each world with its own cut-off.

For every world without a response: the studies with p ≤ .05 of 2,000, as T-4582 printed them.

## What counts as failing

Decided now.

**The program fails, and no table is published,** if any of these does not come out. All three are arithmetic.

1. On the tables as they are, the cases and scores that T-4217 printed: A 1,047 cases at 512 beginnings in 54 weeks, score −0.010, C −0.103, D 275 listeners and 0.713, E 611 cases at 246 beginnings in 47 weeks and −0.0124, E2 514 cases and −0.0292.
2. In each of the eight worlds without a response, the studies at p ≤ .05 that the kept outputs of T-4582 have for the same cell and the same seeds, for all twelve lines (A, B, C, D, E, E2, F three times, G and the two rules): [`output.txt`](../onset-shared-state/output.txt) for R, U and the four cells of `minute`, [`extra.txt`](../onset-shared-state/extra.txt) for the two of `quarter`.
3. In R, with the silence at 10% and with the exchange, every number that the [output of T-4217](../onset-bench/output.txt) prints for its 5,000 studies with the same seeds: found at p ≤ .05, found at a true 5% and the mean score, to every digit printed.

No check rests on a rate that I expect.

## What I expect, and what would count against it

"Found" is as a page would call it in 1 and 2, and at a true 5% in 3 to 5. "Differs" is by the count study by study.

1. **A quiet state hides a silence from a difference, and a busy state adds to it.** With the silence at 5%, in `minute`: A, B, C and F for the score of A are each found less often at the low end than placed evenly, and more often at the high end, and all eight differ. The reason: after a quiet minute a listener is on average busier next, with no onset at all, and after a busy one less busy. A silence pulls the same scores down. Against it: any of the eight not differing, or differing the other way.
2. **The same for C in `quarter`,** which reads the 20 s before: found less often at the low end and more at the high end with the silence at 5%, and both differ. No expectation there for A, B and F for the score of A.
3. **E, G and F for the scores of E and E2 do not differ from placed evenly,** at either end, in `minute` or in `quarter`, with any of the three responses. Against it: any of the 48 differing. **D differs little:** by less than 5 points in each of its 12, and where it differs, with more found after a busy state, because more listeners pass its gate there. Against it: 5 points or more, or a difference the other way.
4. **G sees a silence as the other readings of that score do.** In R, held to a true 5%, it finds the silence at 10% in 80 to 92% of studies, where B finds it in 83.7% and F for the score of A in 85.3%. It finds the exchange in no more than 7%. In every one of the eight worlds it finds a silence, at 5% and at 10%, more often than D does. Against it: any of these not so.
5. **With an exchange, D and F for the score of E each find more than E, in every world,** as in T-4217 (41.3, 39.6 and 26.1%). No expectation between D and F for the score of E.
6. **M−1 and M+1:** the same directions as in 1, further out. No expectation for the five of 3 there.

If 1, 3 and 4 come out, the page says: at the ends of what the tables allow, a state of the minute before changes what a difference of after and before finds of a silence, and G finds it at its own rate and about as often as a band of moved bouts does without a state. If 3 fails for a comparison, that comparison keeps its false alarms under a state and not its sight, and the page says which.

## Seen before

- Everything of T-4217 and T-4582, my own pages: their outputs, all four programs, the rates of every comparison with nothing there in all eight worlds here, and what each comparison but G found of the silence at 10% and of the exchange in R.
- All outputs of T-2748, my own page.
- Not seen, because never run: any response in a world with a new time for the beginnings, the silence at 5% in any world, and G with any response.

## What this cannot show

- **Whether a page's finding is right,** or whether any whale responds.
- **A state that begins with the onset and shows in the listeners only afterwards.** In these tables it looks like a response. No world here has it.
- **A response that depends on the state.** A listener here falls silent with the same chance after a busy minute as after a quiet one.
- **Other responses.** A whole 65 s of silence and a whole 65 s exchanged are the strongest of their kind. A shorter or a later one was not put in.
- **The side of a finding.** Every p is two-sided, so a study found with the score on the wrong side counts as found. The mean scores are printed to show where that could matter.
- **Other shapes of a state.** Two windows and one curve, exp(β*z*), read from the listeners' own clicks.
- **Other records.** One place, one detector, 5-s steps, recordings of 5 and 9 minutes, and the weeks we have.

## Repeat it

```sh
python3 -I experiments/onset-planted-state/planted.py           # every cell
python3 -I tools/test_onset_bench.py                            # offline tests
```

Standard library only. The output goes to `experiments/onset-planted-state/output.txt`, the result page to `tools/onset-planted.md`. A second program is written from this plan, the two earlier plans and the tables alone, by a second agent, before it sees the first program or any output.

## Notes after this plan

Rules settled while coding are added here with a date, before the first run with a response in any world with a state.

**29 December 2026, with the program and its tests written and before any run with a response in a world with a state.**

1. **Nothing was scored yet.** The three new tests count places, planted steps and the order of random numbers on the development tables and read no score. To see that the program ends it was run twice, with 8 and with 40 studies without a response a cell (`--studies`), which gives 2 and 10 with one. The output went to a file that I did not open: I read the exit code, the number of lines and the number of verdict lines (6). The first of the two stopped with an error in the verdict lines, because 8 studies give no cut-off for a true 5%. Such a number is now "not a number" there and counts against the expectation.
2. **The four fitted strengths come out as T-4582 printed them:** −0.596 and +0.511 for `minute`, −0.396 and +0.411 for `quarter` (`--worlds`, which reads the tables as they are and no response). The second check finds the kept block of a fitted world by its strength with three digits, so another strength stops the program.
3. **A true 5% in two worlds.** Each world has its own cut-off, from its own 2,000 studies without a response. Where a comparison has none, as E2 had none in T-4217, its line prints "-" and it is in no comparison with U.
4. **Expectation 3 for D** reads the shares found at a true 5%: "by less than 5 points" is the difference of the share in the world and in U, and "differs" is the count study by study, each world at its own cut-off. A difference the other way is fewer found at a high end or more at a low end.
5. **"More often" in expectations 4 and 5** is a larger share at a true 5%, by any amount.
6. **The third check** compares the lines as the program of T-4217 prints them for 5,000 studies: 16 lines for each of the two responses, both readings of every band among them. The cut-offs come from the 2,000 studies of R without a response.
7. **Study by study** with nothing gained and nothing lost counts as no difference.
8. **Mean scores** are printed for A, C, D, E and E2, as T-4582 did. A band has no score of its own.
9. **The tool.** `false_alarm` of `tools/onset_bench.py` takes `share`, the chance of a response. Nothing else in that file changed, and without `share` every number is as before.
10. **`--quick`** runs 200 studies without a response and 500 with one. The two checks on kept outputs need the full run and are left out there.

**Corrected after the run, 29 December 2026.** Note 1 says that 8 studies without a response give 2 with one. The program gives 4, the larger of a quarter and four, and 10 for 40. A review of the page found it. The note stays as it was written.

**Found after the run, 29 December 2026.** The plan does not say which of two bouts comes first when a world places both on the same second. The program takes the one that ends first, which is the order of `beginnings` in the tool. The second program keeps the order of their old `begin`. Only C reads it, through the gap. With the seeds of the plan it changes one count of 384: C with the silence at 5% in Q+, 1,939 studies here and 1,938 under the other reading, and with it "a drop is seen", 1,850 and 1,849. The [page](../../tools/onset-planted.md#the-second-count) keeps the counts of the program and names both.

**After a review of the open PR, 30 December 2026.** No count and no verdict changed.

- Expectation 6 says "the same directions as in 1, further out". The program judges the directions and that all eight differ, and says nothing of "further out". The second program judges it, as a larger difference from U in studies found than at the fitted end of the same side, and it comes out with both sets of seeds. The [page](../../tools/onset-planted.md#what-the-plan-expected) now says so.
- "5 points or more" in expectation 3 is now read in whole numbers of studies. Taken from two shares, a difference of exactly 5 could come out as 4.9999999999999964 and pass as less. No difference here is exactly 5; the nearest is 4.96.
- Note 9: `false_alarm` now refuses `share` without `how`, which planted nothing and gave back the rate with nobody responding.
