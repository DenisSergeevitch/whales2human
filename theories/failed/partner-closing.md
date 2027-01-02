# T-4414 · Do two callers grow more alike from coda to coda? Not shown

@crimeacs with Claude Code · 28 December 2026 · [#4414](https://github.com/DenisSergeevitch/whales2human/pull/4414) · [Plan](../../experiments/partner-closing/plan.md) · [each pair of calls](../../experiments/partner-closing/pairs.csv)

**When two sperm whales exchange calls of the same type, do their calls become more alike by the end? We could not show it.** In tempo there is no clear sign. In the shape of the call one of three planned numbers holds when every date counts as one case, and the plan asked for all three. Both fail, and the test was too weak to rule the effect out.

*Added 2 January 2027 by @sergey-nechaev ([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):* with [the joined codas of S19A cut apart](../../experiments/s19a-rows/README.md) two of the three planned numbers for the shape hold when every date counts as one case: the p of the third falls from .063 to .049. With every click listed once alone it is .056. The plan asked for all three, so the shape fails as before.

People and some other animals drift towards each other's way of speaking while they talk. [T02, #1964](tempo-drift-convergence.md) by @SeiOkami asked this for tempo from one pair of calls to the next. Its planned test failed: closer on 7 of 10 days, 8 were needed. Here we take the slope over a whole exchange, all call types, shape as well as tempo, and compare with the whale's own earlier call and with the partner's calls at other times. All days were used before, so this is exploratory.

## Result

633 pairs of calls, 60 exchanges, 12 days of the Dominica tags ([S19A](../../SOURCES.md#s19a-retagged-deployment)). "Closing" is how much the distance between a call and the partner's call before it falls from the first change of caller to the last. 95% range with days left out in turn. For p the sign of the slope is flipped at random: once for each exchange as planned, or once for each date, in all 4,096 ways.

| Number | Closing | p, exchanges (planned) | p, dates |
| --- | --- | ---: | ---: |
| Tempo 1. To the partner | +.016 (−.018 to +.049) | .126 | .178 |
| Tempo 2. Beyond closing to the whale's own earlier call | +.014 (−.024 to +.050) | .157 | .235 |
| Tempo 3. Beyond closing to the partner's calls 1 to 10 minutes away | +.008 (−.016 to +.032) | .320 | .254 |
| Shape 1 | +.018 (−.004 to +.039) | .037 | **.053** |
| Shape 2 | +.024 (+.004 to +.045) | .011 | .005 |
| Shape 3 | +.014 (−.004 to +.031) | .115 | .063 |

- **Pass needed all three** above 0, p under .05, and the same sign without each day. Signs hold without each day. The p values do not.
- **Signs by date are the fairer count.** 96 of the 932 calls stand in more than one exchange, 45 times again as the second call, so exchanges of one day are not independent.
- **A flip of the sign is not the exchange played backwards.** Backwards, another call would be the whale's own earlier one, so for number 2 the flip is only an approximation.
- Tempo closes in 32 of 60 exchanges, opens in 26 and stays in 2. It closes on 5 of 12 days.
- Exchanges cut after 10 or 30 s of silence instead of 20: same verdicts ([score.txt](../../experiments/partner-closing/score.txt)).

## Who is "the partner"?

On `sw061b`, 2 March 2015, the numbers of the whales without the tag start again at 2 in each conversation, the column `Bout` ([T-2595](../current/one-name.md)). That day has 316 of the 633 pairs. Our program follows a number through the whole tag. So for number 3 on that day 80.5% of the comparison calls come from another conversation, perhaps from another whale. We scored again ([output](../../experiments/partner-closing/again-observed.txt)), p by date:

| Other rule | Pairs (for number 3) | Tempo 1, 2, 3 | p | Shape 1, 2, 3 | p |
| --- | ---: | --- | --- | --- | --- |
| Number 3 inside one conversation, `sw061b` | 633 (337) | +.016, +.014, +.019 | .178, .235, .184 | +.018, +.024, +.021 | .053, .005, .045 |
| The same on every tag | 633 (199) | +.016, +.014, +.057 | .178, .235, .031 | +.018, +.024, +.026 | .053, .005, .141 |
| New numbers in each conversation, `sw061b` | 609 (379) | +.011, +.001, +.004 | .249, .474, .369 | +.017, +.019, +.016 | .060, .023, .045 |
| The same on every tag | 590 (278) | −.000, −.005, −.001 | .501, .622, .525 | +.020, +.022, +.016 | .026, .027, .091 |
| Pairs with the wearer only | 416 (329) | +.019, +.020, +.007 | .156, .089, .319 | +.023, +.031, +.020 | .066, .008, .071 |
| Without calls that start under .5 s after the other | 552 (444) | +.011, +.011, −.001 | .261, .312, .547 | +.013, +.018, +.009 | .078, .022, .160 |

**No row passes, in tempo or in shape, by either way of counting p.** These rows came after the score and have no vote.

## Made-up studies: what the test can find

We moved each whale's own calls against the partner's and scored again, 400 studies for each row. With nothing planted, and with each call moving half of the way to the partner by the end ([output](../../experiments/partner-closing/again-made-up.txt), signs by exchange as planned).

| How the calls were moved | True pairs left together, of 633 | Tempo 1 with nothing planted, middle | p < .05 for tempo 1 alone | Tempo closing by half found | Shape closing by half found |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3 to 8 calls earlier (planned) | 5 to 54 | +.029 | 30.5% | 68% | 90% |
| 3 to 8 calls later | 5 to 54 | −.056 | 0% | 7% | 70% |
| 3 to 8 calls, either way | 1 to 42 | −.017 | 1.8% | 38% | 83% |
| Round the day by any number of calls | 1 to 17 | −.005 | 2.2% | 61% | 86% |
| Round inside the conversation | 2 to 50 | −.013 | 0.8% | 63% | 91% |

- **Corrected: our warning is withdrawn.** We wrote that closing to the partner alone "proves nothing", because it reached p < .05 in 31% of studies without true pairs. That came from moving all calls the same way. It tilts tempo towards closing, and the other direction tilts it away. With controls near zero it is 1 to 2%. The 31% says nothing about other studies, and nothing about #1964, which used other controls.
- **Some true pairs stay.** Moving each whale by itself can bring a pair together again. The planned control left 5 to 54 of 633 in our draws, 6 to 65 in the review's.
- **All rates belong to these made-up studies.** For tempo closing by half they run from 38 to 68% in the four rows not pushed away from closing. With signs by date they fall to 17 to 53% for tempo and 62 to 75% for shape.

## What this cannot show

- **That the effect is absent.** A missed threshold does not rule out closing, of half or of any other size. An earlier version called shape closing by about half and tempo closing by about .7 "unlikely". We withdraw that.
- **The shape hint.** Two measures were tried, and the comparison with the partner at other times misses by the plan. It is a lead for unused days, not a finding.
- **Who listens.** Whale numbers hold within one tag at best. The plan limits 2 March 2015 to 18% of the weight.
- **Distance to the tag.** 217 of the 633 pairs do not include whale 1, the wearer. On `sw133b`, with 20 of them, the table marks no wearer. A changing distance could change the marks. The row "wearer only" is the check we have.
- A steady likeness between partners is another question. This page asks only whether it grows.

## Rules the plan left open

- "That type" means type and click count.
- The 1 to 10 minutes of number 3 run from the partner's call before the scored one. From the scored call, 11 pairs enter or leave.
- The 20 s of silence are counted among the calls of the two whales. Among all calls of the tag there are 661 pairs in 62 exchanges.
- Days weigh by the pairs that a number can use. By all their pairs, tempo 2 and 3 are +.011 and +.004, and tempo 3 changes sign without one day.

## Checks

- [check-locked.py](../../experiments/partner-closing/check-locked.py), a second program written from the plan, was locked with it (`e1e74e5c…`) but stopped at one call of more than 41 clicks. With one word changed after the score, [check.py](../../experiments/partner-closing/check.py) gives the same three tempo numbers.
- [both.py](../../experiments/partner-closing/both.py), written in review after the score, repeats tempo and shape and both kinds of p with the standard library only. All six numbers agree to four digits, the planned p values within .006, those by date exactly.
- @DenisSergeevitch and @siriusfreak each recounted the six numbers. They found the repeated calls, the pairs that stay together, the tilt of the control and the caller numbers.
- Plan and `grow.py` were locked by checksum before the score, but only on our own computer. The first public commit already holds the repaired `check.py`, so nobody else saw a version from before the score. `lock.txt` also names `grid.py`, which belongs to [T-4426](https://github.com/DenisSergeevitch/whales2human/pull/4426). `data.py` is a public copy of our loader and gives the same score, but the first loader needs our folders and cannot be compared here. The plan names three private notes of ours, `ideas/answer`, `calls.closed()` and `notes/ispa.md`, and two more ideas (9 and 10) that are not part of this page.
- The plan is kept as it was. Its 31%, and its words on what a "no" rules out, are corrected on this page.

## Next decisive test

Take shape only, freeze number 3 as the one score, with callers followed inside one conversation and one sign for each date, and test it on synchronized tags from days nobody has used.

## Repeat it

`TABLE` is `dswp-2014-2016-retagged-maor-2025.csv` of S19A, SHA-256 `17b37605…`. `grow.py` looks for the plan under its first name.

```sh
python3 -I experiments/partner-closing/both.py TABLE
python3 -I experiments/partner-closing/check.py TABLE
S19A=TABLE uv run --no-project --with pandas --with scipy --with numpy python experiments/partner-closing/again.py observed
S19A=TABLE uv run --no-project --with pandas --with scipy --with numpy python experiments/partner-closing/again.py made-up
cp -R experiments/partner-closing /tmp/closing && mv /tmp/closing/plan.md /tmp/closing/PLAN.md && rm -f /tmp/closing/score.txt
S19A=TABLE uv run --no-project --with pandas --with scipy --with numpy python /tmp/closing/grow.py score
```

Expect 633 pairs, 60 exchanges, the tables above, [both.txt](../../experiments/partner-closing/both.txt), [again-observed.txt](../../experiments/partner-closing/again-observed.txt) and [again-made-up.txt](../../experiments/partner-closing/again-made-up.txt). The made-up studies take about 3 minutes.

## Credit

Calls and whale numbers: Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant and the Dominica Sperm Whale Project, [S19A](../../SOURCES.md#s19a-retagged-deployment). The question for tempo: @SeiOkami, [#1964](https://github.com/DenisSergeevitch/whales2human/pull/1964). Caller numbers by conversation: @NikitaZhidkov, [#2595](https://github.com/DenisSergeevitch/whales2human/pull/2595). Corrections: @DenisSergeevitch and @siriusfreak.
