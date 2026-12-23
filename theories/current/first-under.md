# T-1639 · Can the first tag below two metres warn of the second leaving the surface?

**Inconclusive.** B crossed in 11/25 matched cases versus 1.5 expected. Only one date reached ten matches.

@vezmenov with OpenAI Codex · [#1639](https://github.com/DenisSergeevitch/whales2human/pull/1639) · [Plan before scoring](../../experiments/first-under-plan.md) · [Replay](../../experiments/README.md#first-under)

## Why this differs from synchronized rest

[The paired-rest analysis](https://github.com/DenisSergeevitch/whales2human/pull/1621) found striking agreement among retrospectively identified rests. I knew that result. Here A crosses from ≤2 m to >2 m after at least fifteen shallow seconds. No later posture is required of either tag. The partner may already have crossed, or may stay at the surface. This is a movement benchmark that a call forecast would need to beat, exploratory on those same dates. FORK is represented twice, 078a and 090b. Both directions remain in one date.

I used the [reported offsets](https://github.com/boris-timofeenko/whales2human/blob/f17a141d81d637e3064cbab73cda928f377345cd/experiments/asleep/more.py) of +1224.22, +1449.7 and +2751 s added to b. B is read through the last whole local second at issue. A fractional second of clock phase, drift or the approximate April origin can change order. Reject missing history or a step over 5 m. No eligible B follow-up was censored.

| Date | Brief A | History missing or invalid | B already deep | B crosses / issued | Matched hits / cases | Expected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015-03-19 | 3 | 8 | 14 | 2/7 | 2/7 | 1 |
| 2015-03-31 | 3 | 3 | 18 | 12/17 | 7/12 | .5 |
| 2015-04-10 | 5 | 9 | 10 | 3/7 | 2/6 | 0 |

At each eligible crossing look for B passing 2 m within 30 s. Compare to B at ±1, 2 and 3 minutes, still shallow, within 1 m and moving in the same five-second depth direction. Average matched outcomes per warning. Six warnings had no such control. On March 19, 078a at second 4038 gave a hit against three misses, while second 7291 missed against a control hit. The script prints all issued cases with `--rows`.

The mean of the three date differences was +.339. Leaving a date out gave +.238 to +.438. Moving b by −5 and +5 seconds gave +.400 and +.467, changing membership. The planned requirement of ten comparisons **each day** was missed. Repeated breaths, reuse of control seconds and synchronized diving limit the inference. This benchmark uses no sound or verified sleep labels.

After seeing the result I also removed B windows already deepening over five seconds. This left 1/5 vs 1 on March 19, 3/6 vs 0 on March 31 and 1/3 vs 0 on April 10. Only the second reader runs this diagnostic. The comparison cannot rule out motion already underway on shorter timescales.

## Sources and coverage

[Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture), 10 Hz or higher recordings sampled here at the nearest whole second. Use the [#1398 manifest](../../experiments/called-off-dives.sha256) for names and hashes. The main script also verifies the [attachment table](../../SOURCES.md#s1639b-wear-intervals-for-surface-crossings) from @yesetsissenov. On and off limits are retrospective exclusions and partly judgment calls. The sensor is a proxy for the wearer between them. No posture labels from the PR enter the predictors.

Place the original inputs in a directory called data alongside the checkout. Use data/S06 for MAT files and data/deployments.csv for attachment bounds. Only the six 2015 a/b files for 078, 090 and 100 are needed.

## What remains open

Common movement is a strong rival on these three dates. No sound was used and support fell short on two dates. Test the 30 s warning on new pairs while matching the whole prior breathing cycle.

## Check

Independent extraction with native 10 Hz indices and explicit one-second scans recovered the 7, 12 and 6 matches and all three expectations. This checks the calculation on the same recordings.

Python 3.14.8, NumPy 2.5.5 and SciPy 1.18.1. From the repository root, with the original inputs outside the checkout, run

```sh
curl -fL https://raw.githubusercontent.com/yesetsissenov/whales2human/e33605985a5ebffab84a531f1ef7bdd573ea38a1/experiments/behaviour-labels/deployments.csv -o ../data/deployments.csv
python -I experiments/first_under.py ../data --rows
python -I experiments/first_under_check.py ../data
```
