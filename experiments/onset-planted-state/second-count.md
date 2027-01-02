# T-5027 · The report of the second count

29 December 2026. A second agent (Claude Code, Fable 5.2) got the [plan](plan.md), the plans of [T-4217](../onset-bench/plan.md) and [T-4582](../onset-shared-state/plan.md), the nine tables, the two earlier second programs with their outputs and report, and, for checks 2 and 3 only, three kept outputs. It wrote [`recount.py`](recount.py) and [`recount.txt`](recount.txt). No person recounted.

It did not open the first program of this plan, the tool, its tests, the first programs of the two earlier plans, the two result pages or any output of the first program of this plan. A file `extra.py` appeared in this folder during the work and was not opened either. The plan gained a correction at its end during the work, about how many studies a short trial run takes. It was read after every run here was finished, and it changes no rule.

## What was run

| Command | Studies | Wall time |
| --- | --- | ---: |
| `recount.py --plan-seeds --jobs 8`, first time | 8 worlds × 2,000 without a response, 24 cells × 5,000 with one | 1,230 s |
| The same again, after a section and two options were added | the same 136,000 | 1,374 s |
| `recount.py --jobs 8`, seeds of its own: 500,000 onward without a response, 600,000 onward with one | the same 32 cells, 136,000 studies | 1,408 s |
| `recount.py --probe 200` | 800, one process | 41 s |
| `recount.py --plan-seeds --worlds U --responses exchange --jobs 5` | 7,000 | 83 s |

Eight processes on a machine of 18 cores that another run shared. Nothing of the plan was left out. The run with seeds of its own covers every cell, which is more than was asked (R, U, M− and M+ with the silence at 5%).

`recount.txt` holds the second, third and fourth lines of this table, each under its command. The two long runs also had `--dump` with a scratch file, which changes no output.

*Note of 30 December 2026 by @lari4 with Claude Code, not by the second agent, after a review of the PR. The last command of the table runs one world, and check 2 counts a world that was not run as one that did not come out. So that command prints "check 2 DID NOT COME OUT" and "no table is to be published" and ends with exit code 1 even where U equals the kept output. That is about the worlds left out and not about a count. A run of all eight worlds is not touched. The program is left as it was written.*

**What changed in the program after a run, and what the numbers were before.**

1. *The draw of G.* The first version drew each moment of G as `int(random() × number of seconds)`, as the second program of T-4582 does. With the seeds of the plan, check 2 then failed on G alone: in R 106 studies where the kept output has 97 (119 against 117 in the reading of T-4217), in U 100 against 101 (122 against 126). Every other line of both worlds was equal. With one `randrange` over the seconds in their order, G is equal too. This is a reading of the plan chosen after a check failed, and it is the only one. It changes G seed for seed and not its rates.
2. *After the first full run* a section beside the plan, `--dump` and later `--probe` were added. The second full run gives every line of the first again (compared with `diff`). The last line of the table is the final program with five processes: its two blocks of U equal those of the full run with eight.

No error was found in a count after a run.

## The three checks

All three came out, with the seeds of the plan.

1. The tables as they are: 1,047 cases at 512 beginnings in 54 weeks and −0.0099, C −0.1029, D 275 listeners and 0.7127, E 611 cases at 246 beginnings in 47 weeks and −0.0124, E2 514 cases and −0.0292.
2. All twelve lines in all eight worlds equal the kept outputs of T-4582, 96 counts. The six further lines of each block, "as that plan counted", are equal as well.
3. All 16 lines for the silence at 10% and all 16 for the exchange in R equal the output of T-4217 in every printed number: found at p ≤ .05 with its limits, found at a true 5%, mean score.

The four fitted strengths come out as the plan prints them: −0.596, +0.511, −0.396, +0.411.

So the two programs agree number for number wherever a kept number exists. No kept number exists for a response in a world with new times, for the silence at 5% or for G with a response. There the first program's output has to be laid beside `recount.txt`.

## The expectations

The verdicts are the same with the seeds of the plan and with the other seeds. Counts are of 5,000 studies, seeds of the plan first.

| | Verdict | Numbers |
| --- | --- | --- |
| 1 | **Comes out** | Silence at 5%, at p ≤ .05, against U. M−: A 776 against 2,313, B 433 against 1,746, C 379 against 774, F for A 509 against 1,883. M+: 3,895, 3,431, 1,458 and 3,559. All eight differ on the expected side. The closest is C at M−: gained 104 and lost 499, a difference of 395 where 74 would be enough. Other seeds: 759, 415, 373 and 490 at M−, 3,913, 3,476, 1,419 and 3,554 at M+, against 2,347, 1,768, 773 and 1,847. |
| 2 | **Comes out** | C in Q− 319 against 774 (gained 92, lost 547), in Q+ 1,938 (gained 1,197, lost 33). Other seeds: 353 and 1,896 against 773. |
| 3 | **Does not come out** | Of the 48 pairs of E, G, F for E and F for E2, 24 differ: E 4, G 4, F for E 8, F for E2 8. Other seeds: again 24, E 6, G 3, F for E 7, F for E2 8, and not the same 24. D: 2 of 12 against, both in Q+ with a silence (+6.50 and +5.38 points). Other seeds: 5 of 12 (M− and Q− with the silence at 10%, −5.80 and −8.04, and all three of Q+, +5.52, +6.16, +5.16). Where D differs it is fewer at a low end and more at a high end, in both runs. |
| 4 | **Does not come out** | In R, G finds the silence at 10% in 85.94% (85.76%) and the exchange in 5.16% (5.38%), both as expected. It finds a silence more often than D in 14 of 16 cells and not in Q+: silence at 5% G 22.14% and D 31.42% (24.72 and 31.34), silence at 10% G 73.08% and D 77.82% (76.58 and 78.48). |
| 5 | **Comes out** | In all eight worlds D and F for E are above E. The closest is M+1: F for E 44.80% and E 38.64% (40.50 and 34.86). |
| 6 | **Comes out**, in the reading chosen below | Silence at 5%, at p ≤ .05. M−1: A 329, B 294, C 332, F for A 330 against 2,313, 1,746, 774 and 1,883. M+1: 4,729, 4,571, 2,323 and 4,602. All eight differ on the side of 1. Each is further from U than at the fitted end: −1,984, −1,452, −442 and −1,553 against −1,537, −1,313, −395 and −1,374, and +2,416, +2,825, +1,549 and +2,719 against +1,582, +1,685, +684 and +1,676. |

What fails in 3, read at p ≤ .05 where both runs agree: E, F for E, F for E2 and D find fewer responses after a quiet minute and more after a busy one, by 1 to 4.5 points. With the silence at 10%: E 502 in M−, 605 in U, 696 in M+. F for E2 736, 958 and 1,144. D 3,439, 3,566 and 3,721. G does not differ in `minute`. In `quarter` it differs the other way: with the silence at 5% 1,870 in Q−, 1,541 in U, 1,252 in Q+.

## Where the plan was silent or unclear

"Confirmed" means that a kept number depends on it and comes out.

1. **How G draws evenly.** See above: one `randrange` for each beginning over its seconds in their order. Confirmed by check 2, after the first reading failed. Changes the counts of G.
2. **How the weeks are drawn.** `randrange(number of weeks)` once for each place, the weeks in the order of their number. From the second program of T-4217. Confirmed. Another call would change every count.
3. **The random moments of B and D.** A real number, 60 + (length − 120) × `random()`, read at step `round(t / 5)`. In a world with new times the onsets are whole seconds and these are not. Confirmed.
4. **Two bouts placed on the same second.** They stay in the order of their old `begin`. Decides whose gap C reads. Rare, and the eight worlds without a response agree.
5. **E in a world with new times.** "Another bout" is another placed bout. The bouts that were no beginnings are gone. Confirmed without a response.
6. **Where the response goes in a world with new times.** At the beginnings that are left after the rules of a beginning are applied again. A placed bout that merged into another gets no response and takes no random number. No kept number. Can change counts.
7. **The silence and the exchange** happen where `random()` is below the share. The pairs of an exchange are listed by first listener, then second, in the order of the table. Confirmed in R.
8. **C under a response.** The plan names B, D, F and G as reading the changed records. Here the chance terms of C read them too, as the plan of T-4217 says. Confirmed in R.
9. **G under a response.** The sum of the minute before of the beginning and the seconds to draw from are both read after the response. No kept number.
10. **The cut-off of a true 5%.** The largest p that occurs among the 2,000 studies at which at most 100 are found. Confirmed in R.
11. **Expectation 3, D.** "Points" is the share at a true 5% in the world minus the share in U, and 5.00 would count against.
12. **Expectation 4.** 80 and 92 are inside the range, and so is 7.
13. **Expectation 6** names no reading of "found", no response and no measure of "further out". Chosen: p ≤ .05 and the silence at 5%, as in 1, and a larger difference from U in studies found than at the fitted end of the same side. At a true 5% it could not be judged: A, B and F for A have no cut-off at ±1.
14. **Check 3.** Read as all 16 lines with the Wilson limits. The blocks of check 2 are found by their first line with the strength in three digits.
15. **The fitted strength** is the middle of the last interval. The weeks of the range are in the order of their number, and a draw is its sum over 12 or 3 times its own cases. From the second count of T-4582.
16. **Which lines are compared with U.** Here the ten comparisons in both readings and the two rules of pages at p ≤ .05.

## What is weak or wrong in the design

**A. "A true 5%" is not one rate, and its differences do not repeat.** A band of 200 sets gives p in steps of 2/201, and one step holds about 1% of the studies without a response. The largest p with at most 5% found then holds 3.85 to 5.0% of them, another share in each world: D 79 of 2,000 in M+ and 95 in U, F for E 77 in Q+ and 94 in U. The cut-off also moves with the 2,000 studies it comes from: for F for E in U it is p ≤ 0.0498 with the seeds of the plan and p ≤ 0.0398 with the others. The rule of three times √(gained + lost) takes it as exact. Of the 60 pairs of expectation 3, the rule of the plan calls 32 different in one run and 34 in the other. Only 16 are the same pair on the same side, and 6 differ on opposite sides in the two runs, all of them F for E or F for E2. At p ≤ .05, which is one cut-off for both worlds, 32 and 34 differ, 27 are the same and none is opposite. The section "beside the plan" of `recount.txt` has all 60 in three readings. The verdict on 3 does not depend on this. Which pairs differ, and on which side, does. For the five comparisons that keep their rate, p ≤ .05 is the reading that repeats.

**B. For a comparison that the state fools, "a true 5%" is not what the plan says it is.** The plan: "It says how much of what is found is sight and not the state." The silence at 5% moves the mean score of A by −0.0132 or −0.0133 in U, M− and M+ alike (−0.0025 to −0.0157, +0.0062 to −0.0071, −0.0102 to −0.0233). Yet at a true 5% A finds it in 35.5% of studies in U, 32.4% in M+ and 4.8% in M−, which is its rate with nothing there. The cut-off only makes a p stricter that is still measured from zero, while the state has moved where the score lies without a response. A reader who knew the state would measure from there. B and F for A get no number at all in M−, M+, M−1 and M+1, except B in M+ with the other seeds: more than 5% of the studies without a response have the score beyond all 200 sets.

**C. G compares a beginning mostly with itself.** On the tables as they are, 17.8% of the seconds that G may draw for a beginning lie in the onset step itself and 61.3% within a minute of it, where the minute after overlaps the 65 s of the response. The median beginning has 40 seconds to draw from, and 15 of 449 have only their own step. Over 200 studies with and without the silence at 10% (`--probe`), the silence moves the score by −0.0259 in R and −0.0264 in U, the sets of B by −0.0007, and the sets of G by −0.0125 and −0.0128: 48% of the response goes into G's own comparison. G still finds about as much as B because its band is narrower, 0.0046 against 0.0080. So the first part of expectation 4 comes out for a response of 65 s. A longer one would be taken up more, a shorter one less, and neither was put in. A G that left out the moments near the onset would be another comparison.

**D. In `minute` G cannot differ from U, and in `quarter` it leans against the others.** The chance of a second in `minute` is a function of the sum that G matches on, as the second count of T-4582 said. "No difference" for G in M− and M+ is no finding. In `quarter` G finds 6.6 points more silences at 5% in Q− and 5.8 fewer in Q+ (p ≤ .05), the reverse of A, B, C and D. That is why 4 fails in Q+.

**E. Expectation 3 asks for no difference where the test sees about 1 to 2 points.** Three times √(gained + lost) is 42 to 113 studies of 5,000 for these pairs. The differences found are 1 to 4.5 points, and up to 6.6 for G in `quarter`. "Does not differ" would have meant "by less than about 2 points".

**F. No arithmetic check reaches the new cells.** Checks 2 and 3 cover the worlds without a response and R with two responses. The 21 cells with a response in a world with new times, the silence at 5% and G with any response have none. Two programs on the same seeds are the only check there.

**G. R is not U.** G finds the silence at 5% in 1,957 studies in R and 1,541 in U at p ≤ .05 (1,905 and 1,523), while A, B and D move by less than a point. E and F for E go the other way (448 and 605 with the silence at 10%). Not explained here. Expectation 4 asks for 80 to 92% in R only. In U, at a true 5%, G finds the silence at 10% in 79.04% with the seeds of the plan and 82.00% with the others.

**H. "Found" is two-sided.** In M− without a response 271 of the 281 studies that A finds have the score above zero. With the silence at 5% it is 24 of 776, and in M−1 105 of 329. So part of "found" at a low end is the state on the other side. Counted from the dump of the run, not printed in `recount.txt`. The plan names this limit.

## Files read

- `experiments/onset-planted-state/plan.md`, and the plans of T-4217 and T-4582.
- The six tables of 2022 and 2024 in `experiments/slow-listeners/`, and the checksums of all nine.
- `experiments/onset-bench/recount.py` and `recount.txt`, `experiments/onset-shared-state/recount.py`, `recount.txt` and `second-count.md`.
- For checks 2 and 3: `experiments/onset-bench/output.txt` in full, the first 120 lines of `experiments/onset-shared-state/output.txt` with the first line of every block, and of `extra.txt` the first line of every block with the three blocks of `quarter`. More than the checks need was on the screen: the blocks of part 1 at the top of `output.txt`, and from `extra.txt` the sizes of the parts of a day and six shares of clicks before a beginning. None of it concerns a response.
- Nothing else. No file was opened by accident.
