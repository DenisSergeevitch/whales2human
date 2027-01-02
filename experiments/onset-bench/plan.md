# Plan: how often do the usual onset comparisons of hunting records find something where nothing is there?

Written on 27 December 2026, before any comparison was run on any moved record. Owner @lari4, the work by Claude Code (Fable 5.2).

**A check of methods. Exploratory.** No whale is tested, no published result is rescored and no finding can change. Every recording here was used before, and I have read the published outcomes listed under [Seen before](#seen-before).

## Why

The open-track row of [T-2805](../../theories/current/chance-summary.md) asks for "the usual comparisons of hunting records, measured where nothing is there as [T-1674](../../tools/null-bench.md) did for exchanges of codas". T-1674 measured false alarms for exchanges of codas only. An *onset test* asks whether a hunting whale's clicks change after another sound begins. Six merged pages ran such tests on one set of tables (T-2038, T-2748, T-2827, T-2874, T-3105 and T-3274), each with its own comparison. Nobody has measured how often these comparisons say "found" when the onset has nothing to do with the listener.

Closest work, none of which gives these rates:

- [T-2748](../../theories/current/slow-two-ways.md), by the same owner: its own rule called "more change" in 6 of 500 sets of moved bouts, and three kinds of comparison gave a false effect on made-up tables. It measured its own rule only.
- [T-3274](../../theories/current/slow-click-summary.md): moved bouts gave a ratio as low as the measured one in 4.5% of 400 runs. One tail of one score, after the score.
- [#3045](https://github.com/DenisSergeevitch/whales2human/pull/3045), merged: a matched rotation for one gated contrast.
- Open: [#3870](https://github.com/DenisSergeevitch/whales2human/pull/3870) extends the null bench for the order of codas, [#4061](https://github.com/DenisSergeevitch/whales2human/pull/4061) lists questions to ask before a score, [#3762](https://github.com/DenisSergeevitch/whales2human/pull/3762) and [#3806](https://github.com/DenisSergeevitch/whales2human/pull/3806) count coverage on the same tables, [#3804](https://github.com/DenisSergeevitch/whales2human/pull/3804) asks what a swap of slow-click gaps can see. None measures false alarms of onset comparisons.

The fields of a research plan that concern whales (acoustic distinction, caller, recipient, behaviour, horizon) do not apply: the onsets used here are moved so that no listener can have heard them.

## Records

The tables of [T-2038](../../discoveries/slow-click-listeners.md) by @abarsegov, unchanged, in [`experiments/slow-listeners/`](../slow-listeners/), made from AEON recordings of the Northeast Channel ([S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks)). The program stops on any other file.

| File | SHA-256 |
| --- | --- |
| 2022-bouts.csv | `878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4` |
| 2022-listeners.csv | `01e179d55243d1827a63ee76e056ce7fdfdd1058361b3facabc45f975d35ddc4` |
| 2022-recordings.csv | `22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0` |
| 2023-bouts.csv | `173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b` |
| 2023-listeners.csv | `43efac6587e6ae61284d1f19120b24bb905b542831c3fabddf20fc2ed9d9a919` |
| 2023-recordings.csv | `fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d` |
| 2024-bouts.csv | `65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31` |
| 2024-listeners.csv | `9c61016fb902dd0abf1f399e08a63284492d5b171a97932cc2da00efd3ee6e40` |
| 2024-recordings.csv | `62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9` |

Two sets of records, never mixed: **test** is 2022 with 2024 (the files the pages scored), **development** is 2023 (where they made their plans).

Words, as in the pages:

- A **recording** is one row of `recordings.csv` with its length in seconds. Every recording with a bout is 293 or 533 s long.
- A **bout** is one row of `bouts.csv`: `begin`, `end` and `gap` in seconds.
- A **listener** is one row of `listeners.csv` with `who` equal to `listener`. Character *k* of `clicks_in_5s`, read as a base-36 digit, is its number of clicks in **step** *k*, the seconds from 5*k* to 5*k* + 5. A step is **active** with two clicks or more.
- The **week** of a recording is the whole number of minutes from 1970 to the time in its name (UTC), divided by 10,080 and rounded down.
- A **beginning** ([`slow.py`](../slow-listeners/slow.py), `beginnings`): the bouts of a recording in the order of `begin`. A bout counts if `begin` is more than 90 s after the `begin` of the bout before it in that recording, counted or not, and 60 ≤ `begin` ≤ length − 60.
- A **case** is one listener of the recording at one beginning.

## Records where nothing is there

**Moved bouts.** Inside a set, take the recordings that have a bout. Group them by table (season) and by length (under 400 s or not). Sort each group by name, shuffle it, and give every recording all bouts of the next one in the shuffled order, the last one those of the first. Nobody keeps its own bouts. A group of one loses its bouts. Listeners stay where they are. This is the check of T-2748 ([`ways.py`](../slow-two-ways/ways.py), `rotated`) with the random ring of T-3274 ([`chance.py`](../slow-click-guide/chance.py), `moved`). A moved bout began in another recording, so no listener of its new recording heard it begin.

Two worlds are made from this.

- **Fixed records.** The set as it is, with moved bouts. Each study is another shuffle. This is what the pages ran as a check. All studies share the same records, so the rate says how a comparison behaves on these records and not on new ones.
- **Weeks redrawn.** After the bouts are moved, take the weeks that hold a recording with a listener, and draw as many of them with replacement. A week drawn twice enters as two weeks, each with all its recordings. This lets the records differ from study to study the way new weeks would. It is a rough stand-in for new seasons: all weeks come from the weeks we have.

A **study** is one such world with one seed: `random.Random(seed)` shuffles the groups in the order of (table, short before long), then draws the weeks, then plants, then draws random moments, then moves the bouts for F. Null studies use seeds 0 to 1,999 in every world. Planted studies use seeds 10,000 to 10,499.

## The comparisons

Each gives a two-sided p. A study counts as **found** at p ≤ .05. Where a page has a rule of its own, that rule is counted too.

Two ways to p are used throughout.

- **Range of weeks.** The score is a ratio of sums over cases. Draw as many weeks as the study has with a case, with replacement, 1,000 times (the pages draw 4,000), and take the score of each draw. p = 2 × the smaller of (draws at or below 0, draws at or above 0) / 1,000, at most 1. Then p ≤ .05 is the same as a 95% range that leaves out 0, where the range runs from the 26th to the 975th of the sorted draws. The draws of week positions are fixed for each number of weeks: `random.Random(0)`, 1,000 lists of *n* numbers from `randrange(n)`.
- **Band of sets.** With 200 other sets of moments, p = 2 × the smaller of (sets at or below the score, sets at or above it) / 200, at most 1. Then p ≤ .05 means that at most 5 sets lie on that side, the score among them or not.

**A. After minus before, against zero.** Rule 1 of [T-2038](../../discoveries/slow-click-listeners.md), its range. Step *i* = `round(begin / 5)`, Python's rounding (halves go to the even number). Before: the share of active steps among *i* − 12 to *i* − 1. After: among *i* to *i* + 11. Score: the mean over cases of after minus before. p from the range of weeks.

**B. The same score, against random moments of the same recordings.** The second condition of that rule. In each of 200 sets every beginning gets a time drawn evenly between 60 and length − 60, and the score is taken there with the same listeners. p from the band of sets. **The page's rule, "a reaction":** the range leaves out 0 and the score lies outside 95% of the sets. Counted here as p of A ≤ .05 and p of B ≤ .05. A sound two-sided rule says so in at most 5% of studies.

**C. Clicks after over clicks before, against every other start time of the same listener.** The calculation of [T-3274](../../theories/current/slow-click-summary.md#new-calculation-the-20-seconds-after-the-second-slow-click), with chance computed exactly as in its `chance.py`. For a case, *A* is the number of clicks in the four steps from `ceil((begin + gap + 2.7) / 5)`, and *B* the number in the four steps that end with step `floor(begin / 5)` − 1. *cA* and *cB* are the means of the same two numbers over every start time *u* between 60 and length − 60, with the case's own gap: each step position is weighted by the seconds of *u* that lead to it. Score: E = (Σ*A* / Σ*B*) / (Σ*cA* / Σ*cB*) − 1. p from the range of weeks. **The page's rule, "a drop is seen":** the upper end of the range is below 0 and E ≤ −0.094. Counted here as at most 25 of 1,000 draws at or above 0, and E ≤ −0.094. It names one direction, so a sound rule says so in at most 2.5% of studies.

**D. A gate on the steps just before, against random moments under the same gate.** "A shorter pause?" of T-2038 ([`after.py`](../slow-listeners/after.py)). Step *i* as in A. A listener counts if at least two of steps *i* − 3 to *i* − 1 are active. Outcome: at least one of steps *i* to *i* + 2 is active. Score: the share of counted listeners with the outcome. In each of 200 sets every beginning gets a random time as in B and the same gate is applied there. p from the band of sets. The page printed the two numbers side by side and gave no rule.

**E. The same listener a minute earlier.** Rule A of [T-2748](../../theories/current/slow-two-ways.md). Step *i* = `floor(begin / 5)`. A beginning counts if it is one of T-2038, *i* ≥ 37, (*i* + 13) × 5 ≤ length, and no step from *i* − 37 to *i* − 1 lies between the step of the first click and the step of the last click of another bout of the recording (both `floor`, of `begin` and `end`). With *e*, *b* and *a* the active steps among *i* − 25 to *i* − 14, *i* − 12 to *i* − 1 and *i* + 1 to *i* + 12, a case has the value |*a* − *b*| − |*b* − *e*|. Score: the sum over cases, divided by 12 times their number. p from the range of weeks. The page's own rule also asks that the score lie outside 95% of 500 sets of moved bouts and hold with any one week left out. The page measured that rule, 6 of 500, and it is not run again here.

**E2. The same, for listeners with 30 clicks before the onset step.** Line G of T-2748, printed there without a vote, and the starting point of #3045. A case counts if the listener has 30 clicks or more in steps 0 to *i* − 1. p from the range of weeks.

**F. Against moved bouts.** The check of T-2748, T-3274 and #3045, used as the comparison. The score of A, and separately the score of E, is read against 200 sets in which the bouts of the whole set of records are moved anew, exactly as for the study itself, and the weeks of the study are kept. p from the band of sets. Without a planted response the study is one more such set, so this is fair by construction. Its rate checks the program and is no finding. It is run for its power.

## Planted responses

Put into the listeners' records of studies with weeks redrawn, on the test set, before any comparison reads them. Step *f* = `floor(begin / 5)`. 500 studies each.

- **Silence.** Every case, with a chance of 10%, has no clicks in steps *f* to *f* + 12. This is the reaction T-2038 planted.
- **Exchange of roles.** At every beginning whose recording has two listeners 30 degrees apart or more (the short way round), with a chance of 30% one such pair, drawn evenly, exchanges its clicks in steps *f* to *f* + 12. This is the exchange of T-2748: the sum of the listeners does not change in any step.

A recording that was drawn twice is planted twice, apart. The random moments of B, C and D read the planted records, as they would in a real study.

## What is reported

For each comparison and world: the share of 2,000 studies without an effect with p ≤ .05, and with p ≤ .10, each with its 95% Wilson limits, the mean score, and the share by the page's rule. For each planted response: the share of 500 studies with p ≤ .05, and the share at the cut-off that gives at most 5% of the studies without an effect in the same world (as T-1674's "held to a true 5%").

## What counts as failing

Decided now, for the world with weeks redrawn on the test set. The three other worlds are printed beside it.

- A comparison is **too generous** if the lower Wilson limit of its share at p ≤ .05 is above 5%, **too strict** if the upper limit is below 5%, and **holds** otherwise. A page's rule is too generous if its lower limit is above 5% (rule of B) or above 2.5% (rule of C).
- If a comparison is too generous on one set of records and not on the other, the page says "depends on the records".
- **The program fails, and no table is published,** if any of these does not come out:
  1. On the tables as they are, the cases and scores of the pages: A 1,047 cases at 512 beginnings in 54 weeks, score −0.010. C 1,047 cases, E −10.3%. D 275 listeners, 0.713. E 611 cases at 246 beginnings in 47 weeks, score −0.0124. E2 514 cases, −0.0292.
  2. F without a planted response has 5% inside its Wilson limits, for both scores, in each of the four worlds.

## What I expect

From the published numbers below. A and E near 5%. B near 5%. C above 5%, near 10%: its moved bouts spread wider (−11.5 to +12.9%) than its range of weeks (−19.9 to −0.4%, about ±10). E2 far above 5%: its moved bouts average −0.020 with a spread of ±0.021. D unknown. No comparison is expected to see the exchange except E, and that one in about a quarter of studies.

## Seen before

- The tables: their headers, row counts, lengths of recordings, listeners per recording and weeks, counted for this plan. No comparison was run on moved bouts.
- All outputs of T-2748, my own page: the scores of 500 moved sets for its lines A, S and G (means −0.0019, −0.0043 and −0.0201), its 6 of 500, its planted reactions and its made-up tables.
- The printed outputs of T-2038 (`test.txt`, `after.txt`), of T-3274 (`chance.txt`, with the spread of its 400 moved sets) and the summary of #3045 on the page of T-2748.

## What this cannot show

- **Whether a page's finding is right.** A comparison that is too generous does not make a result wrong.
- **A change that listeners share with the caller's situation.** Moved bouts share no hour, noise or company with the listeners. A real beginning does. Real false alarms can be higher.
- **Other records.** One place, one detector, 5-s steps, recordings of 5 and 9 minutes. Tags, towed arrays and single click times are not covered.
- **Listeners who drop out.** A listener is chosen from its whole recording, and the plants do not remove one whose clicks fall below that choice. [#3151](https://github.com/DenisSergeevitch/whales2human/pull/3151) counted 37 of 1,047 for a minute of silence.
- **New seasons.** Weeks redrawn come from the same 59 and 26 weeks.

## Repeat it

```sh
python3 -I tools/onset_bench.py              # the table
python3 -I tools/test_onset_bench.py         # offline tests
```

Standard library only. The output goes to `experiments/onset-bench/output.txt`, the result page to `tools/onset-bench.md`.

## Notes after this plan

Rules settled while coding are added here with a date, before the first run on moved bouts.

**27 December 2026, with the program written and before any run on moved bouts.**

1. **The first check came out.** On the tables as they are the program gives the cases and scores of the pages: A 1,047 cases at 512 beginnings in 54 weeks, −0.0099. C −0.1029. D 275 listeners, 0.7127. E 611 cases at 246 beginnings in 47 weeks, −0.0124. E2 514 cases, −0.0292. For 2023 it gives 559 cases at 229 beginnings, −0.0113, and C −0.0021, as their pages print. "512 beginnings" counts every beginning, with a listener or not. "246" counts those of E with a case.
2. **B and D read the same 200 sets of random moments.** One time for each beginning serves both. The pages drew them apart.
3. **C sums over the listeners of a recording first.** Its score is a ratio of sums over cases, so nothing changes.
4. **Ties count against a finding.** A draw of weeks at exactly 0, or in C with both sides equal, counts on both sides. So does a set of D or F that has no case.
5. **Weeks of a range** are the weeks of the study that hold a case of that comparison. A week drawn twice is two weeks.
6. **Order inside a study.** One `random.Random(seed)`: the shuffle of every group, the weeks, the plant, 200 sets of random moments, 200 new shuffles for F. Units run by drawn week, then by name. Beginnings run by `begin`.
7. **Order inside a plant.** Silence: one `random()` for each listener in the order of the table, at each beginning. Exchange: where the recording has a pair, `random()`, then `randrange` over the pairs in the order of the table, and the pair exchanges if the first number is below 0.30. A later beginning of the same recording is planted on top of an earlier one. Steps past the end of the recording are left out.
8. **F moves the bouts of the whole set anew** and reads them on the records of the study, planted or not.
9. **"A true 5%"** is the largest p among the studies without an effect of the same world at which at most 5% of them are found.
10. **`--quick`** runs 200 studies without an effect and 50 planted. The table of the page is the full run.
11. **A change to "weeks redrawn", made before any run.** The plan lets two copies of a week carry the same moved bouts. No new week does that. A band of random moments or of moved bouts would then look too narrow for a reason of my making: the copies get their own random moments but share their onsets. So a recording in a week drawn for the *m*-th time gets the bouts of the recording *m* places on in the shuffled ring of its group, not always the next one. Nobody keeps its own bouts, and the copies of a week get different ones. F does the same in each of its sets.
