# T-5052 · Which measures of a coda go together?

**Many gaps go together. None of the 215 comparisons of shape with duration passes our rule. 53 of them had too few days to pass it, even if every day had pointed the same way.**

*A **gap** is the time between two clicks of a **coda**, a short call. Its shape is how the gaps compare: a ratio of two, the share of one, how uneven they are.* We read every pair of measures in up to three ways:

1. **As it is.** Each day we rank the calls by both measures and correlate the ranks. Every day counts once.
2. **Beyond a model.** From that we subtract the average correlation in simulated calls.
3. **Inside a type.** The same as 2, but only calls of one published type and one day are compared. We average over the types of a day, then over days.

**Gaps.** 92 of 195 pairs passed 1 and 3, all in the same direction. 89 of the 92 also keep p < .01 in both readings when all days of one place and year count as one. Of the 103 other pairs 71 had too few days to pass. In 5-click Pacific calls neighbours have +.61, gaps two apart +.51, three apart +.41.

**Shape.** We compared duration with 295 measures of shape on whole days, and 215 of them also inside a type. These passed:

| Simulated calls keep | Whole days (295) | Inside a type (215) | Both (215) |
| --- | ---: | ---: | ---: |
| **A.** one common pace | 20 | 6 | 0 |
| **B.** ties that fall with distance, no pace of its own | 0 | 1 | 0 |
| **C.** one pace, and neighbours tied more closely | 11 | 5 | 2 |

**Our rule:** a pair must pass on whole days and inside a type, against A and against C, all four in one direction. **None does.** In 53 of the 215 there are so few days with enough calls of one type that the pair could not have passed even if all of them had pointed the same way, with the other results as they are. For these pairs "does not pass" says little about whether there is a link. (In the files A, B and C are the first, second and third model.)

- Why two models: in 8 simulated tables with one pace and tied neighbours and nothing else, 3 to 8 pairs passed reading 2 against A, none against C ([output](rule.txt)).
- We added C, and wrote this rule, after we had seen the results of A and B. B keeps the spread of each gap, and so it often missed changes that we had planted. With one pace and more variation in the first gap it erred by .13 and showed a false link in 42% of 60 draws ([output](made-up.txt)). It stands here for comparison.
- Two pairs pass against C alone, both in 8-click Pacific calls: in long ones the first gap takes a larger share, and last / first gap is smaller. But C fits badly there ([fits](ties.csv)), the Plus-One clan goes the other way, and neither keeps p < .01 by place and year (counted against A).

**A lead, noticed after looking at the results.** At every number of clicks, duration and the share of the first gap go together more than C expects: in all 17 sets of one table and one number of clicks, by .17 on average. As it is, the link is positive in 15 of them, not in Pacific calls of 4 and 5 clicks ([all measures](signs.txt)). This is weaker than it looks. The sets share days and whales. If slower whales also have longer first gaps, the same picture comes out, though no whale changes its rhythm. In simulated calls two whales with their own pace and rhythm gave +.10, and types cut from the gaps +.12 inside a type. It needs a rule fixed in advance, named whales and new recordings.

**Earlier work.** @kviz781 found that neighbouring gaps are tied beyond the common pace ([T-2955](../../theories/current/cross-ocean-coda-adjacent-gap-corr.md)). @weals-theater showed that an unusually variable first or last gap does not explain all of it ([T-3523](../gap-contrast/README.md)). @kviz781 also asked whether the last gap changes less with the pace ([T-2631](../../theories/current/cross-ocean-gap-elasticity.md), undecided, and our lead does not settle it), and warned that such links hang on the null ([T-2673](../../theories/failed/residual-profile-tempo-coupling.md)).

**This table rests on 173 studies of @kviz781,** each in [the census](census.csv) beside our cell. With the selection rules of each study our code gives all 203 main numbers within .005.

@egbred with Claude Code (Claude Opus 5.6) · #5052 · 29 December 2026, corrected 30 December · exploratory, on used recordings · [plan](plan.md) fixed after a first run of 82 cells and before the main run, later changes are dated · [1,009 cells](cells.csv) · a second agent of ours built it again from the plan with its own programs

## Look a pair up

```sh
python3 tools/coda-shape/lookup.py S02 "gap 2" duration
python3 tools/coda-shape/lookup.py 4895          # the pair of a pull request
```

- **There:** passes Holm's correction for 2,102 tests at 5% (B and C each have a family of their own). Where simulated calls are taken off a correlation, more than .05 must remain.
- **Little:** does not, and the whole 95% range lies inside ±.1 (for the mean of a ratio: 5%).
- **Open:** the rest. It does not mean that there is nothing.
- **Too few dates to pass** stands beside a reading that could not be *there* even if all its dates pointed the same way, with all other tests as they came out. That is so up to 15 dates for *as it is*, *beyond A* and *inside a type, beyond A*.

| Example | Table | As it is | Beyond A | Inside a type, beyond A | By group, as it is |
| --- | --- | ---: | ---: | ---: | --- |
| Gap 3, gap 4 (8 clicks), the strongest in both readings | Pacific | +.82 | nothing to take off | +.82 | 4 clans, +.69 to +.89 |
| Gap 1, gap 2 (4 clicks) | Mediterranean | +.72 | nothing to take off | +.52 | 2 basins, +.67 and +.76 |
| Gap 5 / gap 4, duration (6 clicks), [#4895](https://github.com/DenisSergeevitch/whales2human/pull/4895) | Pacific | −.17 | −.22 (against C: −.13, open) | −.18, open | 7 clans, −.41 to +.04 |

## A shared sum makes a link by itself

A whale clicks every 0.2 s. With four gaps the call lasts 0.8 s and the last gap is 1/4 of it. With five gaps it lasts 1.0 s, and the last gap is 1/5. No gap changed, yet the longer call has the smaller part.

[#4465](https://github.com/DenisSergeevitch/whales2human/pull/4465) and [#4466](https://github.com/DenisSergeevitch/whales2human/pull/4466) compare the part of the first and last gap (gap / duration) over calls of any length, and warn of this. We add how much: −.39 and −.34 in simulated calls, −.38 and −.40 in the same real ones. Seven ways to simulate give −.33 to −.48 ([output](parts.txt)).

**For the next study:**

- Divide a gap by the mean gap of its call, as we do for a *share*. 1 is then an average gap, whatever the number of clicks.
- Compare with simulated calls of the same day and number of clicks that share one pace. Without a pace the comparison erred by up to .32, with it by .04.
- Look at the ties between the gaps first. With tied neighbours A erred by .13 and C by .05. With gaps that move in two pairs, one measure passed A and C on whole days in 43% of 60 draws, with no such rule in the calls ([output](made-up.txt)).

## What "not supported" can mean

The rule of the studies asks for p < .01 in the main test and in four checks, one sign. Of 114 open studies that did not meet it at 19:03 UTC, 30 are *there* in our table as it is, 8 *little*, 75 *open* (17 of these had too few dates to pass), and one has no cell. Of the 30, 12 had a check with too few days or units to pass, 16 a check that missed .01, and in 2 the sign turned.

We raised the link of gap 3 / gap 2 with duration by .3 in simulated tables. The rule found it in about half of the 5-click Pacific tables, in all 4-click Mediterranean ones and in none of four other sets. Our reading 2 against A found it in 100%, 20% and 0.5 to 96% ([output](rule.txt)). The two ask different things. In Dominica's 5-click calls the link went from −.22 to +.08: the rule looks for a distance from 0, ours for a distance from the model.

## Limits

- Callers are unknown. Whales of different pace link gaps too.
- Types were cut from the gaps, clans [named from the codas](../../theories/current/clan-name-leak.md). In simulated calls without any rule, such types alone made links of up to .26 inside a type, .15 beyond A and .13 beyond C.
- False finds: with one pace and nothing else, 2.8% of 1,000 simulated tables had one (2,019 of the 2,102 tests, one fixed cut-off, model means fixed). For the rule with two models this was not measured.

## Repeat it

```sh
cd experiments/coda-shape-table      # D: folder with the five files, names in tables.py. NumPy
python3 cells.py "$D" scores.json && python3 words.py scores.json cells.csv census.csv
python3 signs.py cells.csv && python3 rule.py "$D" power 2.38e-5   # also: types, family, again. The other programs say in their first lines how to run them
```
