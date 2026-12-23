# Plan: how many of the six groups with faster long codas survive missed clicks?

**Exploratory, not a held-out test.** The recordings and T-1298's slopes are public · @yesetsissenov, prepared with Claude Code (Claude Opus 5.6) · parent [T-1298](../theories/current/longer-faster.md) · [program](missed_click_slope.py) · [output on shuffled data](missed-click-slope-development.txt)

**Question.** T-1298 found that codas with more clicks have shorter gaps within a day in six of ten groups: EC1, PALI, PO, RI, SH and SI. An unmarked inner click takes one click away and leaves the span. That alone makes a negative slope. How many of the six remain once wrong click counts are allowed for?

This is about marking and how codas are built. It says nothing about meaning or listeners.

## What is new

| Nearest work | What it did | What is left |
| --- | --- | --- |
| [T-1298](../theories/current/longer-faster.md) | Slopes for ten groups, no check of marking errors | This question |
| T-1489, [#1489](https://github.com/DenisSergeevitch/whales2human/pull/1489), open | The screen below, on EC1 and three islands. EC1 moved from −1.034 to −1.004 | Five Pacific groups, the rate of errors, other kinds of error |
| [#1460](https://github.com/DenisSergeevitch/whales2human/pull/1460), open | Compares tempo between the same forms across Pacific clans | Not about errors |
| [T-586](../theories/failed/hidden-fourth.md), [T-1308](../theories/failed/extra-mark.md) | Tried to repair single codas. Neither rule worked, and both say the real error rate is unknown | We repair nothing. We ask what errors do to a slope |

## How often is a click count wrong?

Measured first. It fixed the 5% limit before any error was planted (local commit order: rule, then planting).

| Evidence | Codas with a different or incomplete count |
| --- | --- |
| One call marked on two tags, [S01](../SOURCES.md#s01-dominica-dialogues) dialogues, matched by start times alone as in [ornament agreement](ornament-agreement.md) | 11 of 402 calls of 3 to 10 clicks = 2.7%, 95% upper limit 4.8% |
| Later release [S19A](../SOURCES.md#s19a-retagged-deployment) against `DominicaCodas.csv`, same coda number | 27 of 3,774 = 0.7%, all 27 gained clicks |
| Automatic detector, [Gubnitsky and colleagues 2025](https://doi.org/10.1038/s41598-025-97009-z) | all clicks found in about 70% of codas, so about 30% incomplete |

**Limit: 5% of codas**, for all kinds of wrong count together. **Stress level: 30%.**

**The weak point.** All three rates come from Dominica. We found no repeated marking of the Pacific table [S02](../SOURCES.md#s02-pacific-codas), where five of the six groups lie, and its recordings go back to 1978. So the result for those five reads "if clicks were marked about as well as on the Dominica tags", and we report the error rate at which each group stops passing. The 402 calls come from five dates and 227 of them from one, so the upper limit is itself too narrow. The two-tag check cannot see a missed first click, which moves the start, or an error made on both tags.

[S28V](../SOURCES.md#s28v-caribbean-repertoires) does not help: 96% of its 2005–2016 rows equal S01 rows gap by gap, so it is a copy and not a second marking.

## Rule

Rows, dates, slope, sign flips and Holm step over ten groups come unchanged from [longer_faster.py](longer_faster.py). A group **survives** if its slope is below 0 at adjusted p ≤ .05 in all three:

1. **T-1298's test** as published.
2. **Screen.** The same test without codas that equal another coda of that group and date with one inner click taken out, each gap within 10%. Rule and tolerance are T-1489's. Our code removes the same 907 of 7,753 EC1 codas.
3. **Offset.** The same test after taking off the slope that errors in 5% of codas make by themselves, measured with tempo shuffled within dates. Seven kinds of error are planted one at a time and the most negative counts.

**Both directions of error are covered.** Slope made by 5% of each kind, tempo shuffled:

| Error | EC1 | PALI | PO | RI | SH | SI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Inner click missed | −.11 | −.03 | −.06 | −.02 | −.01 | −.02 |
| The same, likelier in long codas | −.09 | −.02 | −.04 | −.03 | .00 | −.01 |
| Extra inner click | −.07 | .00 | −.02 | −.01 | −.03 | −.03 |
| Two overlapping codas marked as one | −.14 | −.02 | −.04 | −.05 | −.07 | −.07 |
| First or last click missed | .00 | .00 | +.01 | +.01 | .00 | .00 |
| Extra click at the end | +.01 | +.01 | .00 | .00 | .00 | .00 |
| Two codas joined end to end | +.11 | +.02 | +.02 | +.06 | +.05 | +.04 |
| **Taken off in step 3** | **−.135** | **−.029** | **−.055** | **−.052** | **−.075** | **−.071** |

An extra inner click pushes the slope the same way as a missed one, because it also keeps the span. Only joined codas hide a slope. The pause between joined codas is an assumption (twice the longest gap of the two).

**Not blind.** T-1298's date slopes are public, so step 3 can nearly be read from this table. Step 2 is known for EC1 only. The five Pacific slopes after the screen have not been computed. We have seen how many codas it removes: PALI 132, PO 197, RI 164, SH 906, SI 42. Every group keeps its dates except EC1, which keeps 57 of 58.

## Reading, fixed now

| Outcome | Reading |
| --- | --- |
| Group passes all three | **Survives** errors at the rate seen off Dominica |
| Group fails step 2 or 3 | **Falls.** Its slope cannot be told from marking errors. This does not show that the slope is absent |
| Fewer than 8 dates after the screen | **Not testable**, counted as not surviving |
| All six survive | Missed clicks at this rate do not explain T-1298's count of six |
| Three to five survive | T-1298's "six" becomes that number, naming the groups that fall |
| Two or fewer survive | T-1298's headline needs a correction |

T-1298's verdict on a general rule stays unresolved in every case. The number of groups that survive is the only headline.

## Does the test work?

Tempo shuffled within dates, each coda keeping its rhythm. Dates vary as in T-1298. 100 worlds each.

**The screen does not create a slope.** On shuffled data without errors it moves the six slopes by +.01 to +.04, toward zero or above and never down. Taking out as many codas at random moves them by less than .01. So a group near the edge may fall because of the screen itself. The random removal will be reported beside the real one.

**It is not complete.** Of clicks taken out of real codas, it finds 83% in EC1, 71% in PO, 63% in SI, 56% in PALI, 41% in RI and 35% in SH. That is why step 3 exists.

| Share of worlds that pass | EC1 | PALI | PO | RI | SH | SI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| No slope, no error | .00 | .00 | .00 | .00 | .00 | .00 |
| No slope, 5% inner clicks missed | .01 | .00 | .00 | .01 | .00 | .00 |
| No slope, 5% overlapping pairs | .01 | .00 | .00 | .03 | .00 | .01 |
| No slope, 30% missed | .01 | .02 | .01 | .04 | .00 | .01 |
| *the same 30%, T-1298's test alone* | *.97* | *.32* | *.63* | *.12* | *.05* | *.10* |
| Slope −.1, 5% missed | .01 | .03 | .01 | .07 | .01 | .02 |
| Slope −.2, 5% missed | .17 | .48 | .28 | .12 | .36 | .34 |
| Slope −.3, 5% missed | .51 | .94 | .89 | .43 | .98 | .89 |
| Slope −.4, 5% missed | .83 | 1.00 | 1.00 | .64 | 1.00 | 1.00 |
| Slope −.6, 5% missed | 1.00 | 1.00 | 1.00 | .98 | 1.00 | 1.00 |

Missed clicks alone survive the rule in at most 4% of worlds. The smallest slope tried that survives in 80% of worlds is −.3 for PALI, PO, SH and SI, −.4 for EC1 and −.6 for RI. **SI has a published slope of −.22, so it may fall even if its slope is real.** A real slope of −.2 there survives in only about a third of worlds.

Missed clicks matter less in the Pacific groups than T-1489 found off the Caribbean islands (−.07 to −.16 at 5%), probably because click counts vary more within a day there than in EC1.

## Fixed secondary checks

None can change the reading. Offsets at error rates of 1, 10, 20 and 30%, and the highest of these rates each group still passes. The mirror screen, which removes the longer coda of each matching pair, for extra clicks. A screen for joined codas: the longest gap, 10% above any other, splits the coda into two that each equal another coda of the date. (We tightened this screen after a first version removed 796 codas of the group REG. No slope was looked at.) All screens together. The other four groups under every step, since errors could also hide a slope there. A second program without shared code must give the same slopes after the screen before the page is written.

## Commands

```sh
python -s -E experiments/missed_click_slope.py --rates sperm-whale-dialogues.csv dswp-2014-2016-retagged-maor-2025.csv DominicaCodas.csv
python -s -E experiments/missed_click_slope.py DominicaCodas.csv pacific_coda_data.csv data_MedSpermWhales_RawCodas.csv --count
python -s -E experiments/missed_click_slope.py DominicaCodas.csv pacific_coda_data.csv data_MedSpermWhales_RawCodas.csv --control 6
python -s -E experiments/missed_click_slope.py DominicaCodas.csv pacific_coda_data.csv data_MedSpermWhales_RawCodas.csv --score
```

Needs NumPy. `--control 6` takes about 45 minutes on six processes. `--score` runs once, after this plan is public. Data: S01, S02 and [S28M](../SOURCES.md#s28m-mediterranean-dialects) (CC BY-SA 4.0). No rows included.
