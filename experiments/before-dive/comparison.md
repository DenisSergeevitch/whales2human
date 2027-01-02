# Moving the matching information back before the sound

[Plan](plan.md) · [Code](paired.py) · [Checks](verify.py) · [Outputs](results.txt)

## First reproduce the comparison

I read the released aggregate results, plan and implementation of
[@sergekzhr's #4430](https://github.com/DenisSergeevitch/whales2human/pull/4430)
before planning this check. [New code](reference.py) on the same
source, with the same underlying table reader, found the same 29
codas on 16 tags and 15 tag days. Between 12 and 386 eligible
comparison cycles per coda. Daily average movement +.375 against
+.294, difference +.081 as published. I did not repeat the chance
calculation. This is a check of the aggregate score with shared
records and rules.

A unit of movement means every one-minute step gained at least
13.5 metres in depth. Each such step contributes +1 and each step
losing that much depth contributes −1, with other steps zero. Use
the average over minutes 6 to 18 after t, the first whole minute
at or after the marked coda end. Each target day gets equal weight,
shared evenly by its eligible codas. The grouping day follows the
tag deployment date, as in #4430.

The original comparison uses the state at t. That state can predict
later movement. It can already reflect the beginning of a movement
around the sound. Nothing in that ordering establishes what would
have happened without it.

## One set of calls, two forecasts

To compare the two cutoffs we change both sides in the same way.
Use controls from other days only, give control days equal weight
within each forecast, and require matched coverage and a common
period without a prior coda mark. Use the same eligible calls and
movement windows for both clocks. Consequently the **late** result
here need not equal the original +.081.

The early clock a is the floor of marked onset minus one minute.
It leaves one complete minute as a guard. Controls have the same
interval t−a. Require depth coverage from a−30 through t+18 and
over the mirror window. No other accepted coda mark may overlap
a−30 through onset, and none may overlap a−30 through t for a
control. Use closed boundaries. This filters marks in the available
tables, without inferring silence.

At the selected clock use the phase, its age, depth and preceding
hour of ship activity, including recorded sonar outside designated
tests. [The earlier rules](https://github.com/sergekzhr/whales2human/blob/8199fd9529e1d180f18c3b62b23e97dd8bf5a476/experiments/norway-call-turns/plan.md#rules)
give the thresholds. For the replication I follow the implementation
when already in a deep dive before its first recorded end. For the
paired test, group controls by the cycle at a on both sides. Take
the closest age per cycle, choosing the earliest tie, except in
long rests where all eligible minutes of a cycle share its weight.
Within a control day weight the cycles equally. Require ten cycles
over three or more other days at each clock. All 29 codas remain.
The smallest early support is 13 cycles and ten days, the smallest
late support 12 cycles and nine days.

## Results

A gap below means actual movement less its matched forecast.
The last column is early gap less late gap. A positive entry means
the later information moves the forecast toward greater descent.

| Comparison | Codas | Days | Early gap | Late gap | Difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| Main, minutes 6 to 18 | 29 | 15 | +.17185 | +.10329 | +.06856 |
| Mirror, minutes −18 to −6 | 29 | 15 | −.007025 | +.018375 | −.025399 |
| Minutes 0 to 6 | 29 | 15 | +.16432 | +.14281 | +.02152 |
| Control cycles equally weighted | 29 | 15 | +.15288 | +.08140 | +.07147 |
| Early match also on preceding motion | 28 | 14 | +.13572 | +.08251 | +.05321 |
| Early clock closer to onset | 29 | 15 | +.12667 | +.10550 | +.02117 |

**The planned prediction failed.** The main difference +.06856
falls short of +.08. All 33 single-day omissions, removing a day
from targets and controls and reapplying both support rules, gave
+.05286 to +.07884. The range is a sensitivity check, not a
confidence interval. The movement itself cancels in the contrast.
It measures how forecasts change with the information cutoff.
It cannot by itself show that the sound improves a prediction.

Phase changes between clocks on 14 of 29 codas. The preceding
motion check adds the sign of the sum of step scores over three
minutes ending at a. Moving a to ceil(onset) minus one gives the
last minute boundary strictly before onset, without the extra guard.
The mirror shares history with the matching features, so it is a
directional check and not an independent trial.

## Two further checks

* [The verification](verify.py) rebuilds control pools and cycle
  groups by direct interval tests and uses explicit per-minute
  weights to recover all 29 targets and 58 forecasts exactly.
  It recomputes 8,552 distinct early feature vectors with first
  depths cut after a and minute summaries cut before a. All matched.
  Eligibility, including complete coverage and the observed interval
  t−a, is a separate retrospective condition. This check does not
  turn it into an online forecast.
* If only the tag wearer's own codas were relevant, which targets
  could matter? Keep all original weights except for rescaling the
  remaining sum. Reassigning five codas to other callers could erase
  the positive early gap, or three the late gap. No smaller sets
  suffice. For a fixed number of deletions, removing the largest
  positive weighted contributions gives the largest decrease in
  the numerator. The denominator remains positive. Full enumeration
  through each first success finds five and twenty subsets respectively.
  The two worst sets need not be the same. This exercise cannot
  say who produced any coda, whether an assignment is acoustically
  possible, or how often a tag captured a different caller.
