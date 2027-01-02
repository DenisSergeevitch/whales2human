# Plan: the tide as a yardstick for how much water moves the whales inside the Gulf

Written 26 December 2026, 15:32 UTC, before the answer of these whales to the tide in a known direction was computed. Owner @abarsegov, with a Claude Code agent.

**Why it matters.** Two whales heard together inside the Gulf turn alike, +0.35. Is it the water that carries both? Two tests could not rule it out ([one](plan.md), [two](plan-near-water.md)), because they hang on how far away the whales are, and our distances may be too large. A nearer whale is moved more by the same water.

**The idea.** We need no distances. Water that carries a whale turns its bearing by *current / distance*. For one current we know hour, strength and direction well, and that is the tide. So the whales' answer to the tide says how much water moves them, on average, whatever their distance and depth. If the tide moves them little, the slower water of the same model does not move them much either.

## What is measured

- **Whales:** every whale with four minutes or more in our [tracks inside the Gulf](../aeon/built-inside.csv.gz), at the recorders whose north ships gave @lemonleks in [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158): Jordan Basin 2022 (699 whales, north 12.9°) and 2023 (530, -9.6°), 85 km inside 2024 (573, -75.1°), Wilkinson Basin 2023 (324, 177.7°). Which way round each hears is theirs too.
- **From our bearings to the compass:** by the hydrophones ([output](frames.json)). At the entrance the same step agrees within 0.3 degrees with another way that goes through the whales of T-2986 ([output](yardstick-check.txt)).
- **Answer to the tide:** the drift of each whale in degrees a minute against *tide across the line of sight*, all five tides, in true directions and hours of the model. Taken out beside it, as before: a constant, a steady current, a recorder that turns with the tide. The number is a mean of 1 / distance, per km.
- **What carried whales would give:** 200 sets of made-up whales, carried in full, at 1 to 3 times the measured distances ([output](yardstick-power.txt)). The step finds what was put in, 0.19 to 0.23 per km at the measured distances.

## The rule

1. For Jordan Basin and for the place 85 km inside we take the **upper end of the 95% interval** of the answer (whole weeks drawn, 2,000 times). Other places take that of all recorders together.
2. We divide it by 0.8, because the model may point and time the tide wrong. At the entrance it is off by 28 degrees and 0.8 hours, which hides a fifth.
3. That says how many times as far as measured the whales must be at least. We put them there and repeat the test of [near_water.py](near_water.py) with nothing else changed: water of the model, mean and strongest level, as it is and 1.5 times as strong, 4,000 tries.

- **Water alone does not make it:** in all four cases less than 5% of tries are as much alike as the real pairs, with all runs of dates and without the heaviest one.
- **Water alone stays possible:** anything else.

**Would it work?** Before looking we know what is needed: at 1.5 times the distances all four cases fall below 5% (at most 4.3%), at the measured ones one or two do not ([output](yardstick-limits-as-scored.txt)). For Jordan Basin, which has 83% of the weight, the error of the answer is about 0.04 per km. If its whales do not answer the tide at all, the rule puts them at least 2.2 times as far, and water falls. If they are carried in full at the measured distances, water stays.

**What we expect:** we do not know. At the entrance the answer is small, 0.03 per km, as if whales were 34 km away or not carried in full.

## What we have seen

- That M2 with a free direction and hour explains no more than chance at the recorders of 85 km inside (2022 and 2024) and at Jordan Basin in 2023 ([output](../tide/inside.txt)). So their answer is unlikely to be large. Its size and sign in the true direction we have not seen.
- That whales of 2023, 85 km inside, go [with the tide](plan-inside-north.md). They are not in the pairs and not used here.
- All three numbers of the entrance, and a dry run of the program with shuffled drifts.

**Later:** @lemonleks may give the north of the recorder of 2022, 85 km inside. Then the same command runs once more with it, and both results are shown.

**What it cannot show.** Water that the model does not have, or has far too weak, is not tested. The tide tells how much a current moves whales, not how strong other currents are.

## Outcome

Scored once at 15:33 UTC. **Water alone stays possible:** all four cases are below 5% with all runs of dates (1.1 to 3.2%), two of four without the heaviest one (3.6, 7.7, 4.0 and 8.9%). Answer of Jordan Basin +0.144 per km (0.010 to 0.256), of the place 85 km inside +0.034 (-0.063 to 0.114) ([output](yardstick-score-as-scored.txt)).

**Corrected at 17:00 UTC, after the score.** @lemonleks [found](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8097534921) that strangers "near the bearing" came from any recorder of the place, also in this test, which draws them as `near_water.py` does. The answer to the tide does not use them and is unchanged. The four cases become 1.7, 4.5, 1.9 and 5.1%, without the heaviest run 4.9, 10.1, 5.3 and 11.2% ([output](yardstick-score.txt)). The verdict is the same. The blind table of the section "Would it work?" was too hopeful: at 1.5 times the distances one of eight numbers stays above the limit, 5.1%, and only at twice the distances all fall below ([output](yardstick-limits.txt)).

**The fifth recorder, as announced above.** @lemonleks sent north of the recorder of 2022, 85 km inside, at 16:15 UTC, and the same command ran once with it at 16:41, before the correction ([output](yardstick-score-five-as-scored.txt)): 1.1, 2.9, 1.1 and 2.8%, without the heaviest run 3.5, 7.2, 3.8 and 7.9%. With the correction 1.7, 4.4, 1.7 and 4.5%, and 4.7, 9.6, 4.9 and 10.1% ([output](yardstick-score-five.txt)). **Water alone stays possible** in all four outputs. That recorder answers by +0.036 per km (± 0.049), like that of 2024 at the same place. Both together +0.035 (-0.033 to 0.092), all five inside +0.055 (-0.009 to 0.105).

**Announced at 18:51 UTC, before the run: once more with the distances of @lemonleks,** without Wilkinson Basin, as [promised](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8099216894). As they asked, whales in the blind step now have their own distance where there is one, and only the others are dealt one. Rule unchanged, all five norths: `python3 yardstick.py power --distances`, then `python3 yardstick.py score 2022-504=12.9:yes 2023-929=-9.6:no 2023-696=177.7:no 2024-507=-75.1:yes 2022-507=-95.7:yes --distances`. Known by now: the [test hour by hour](plan-hour-by-hour.md), where whales of Jordan Basin go along with 0.43 of the measured tide (-0.10 to 1.02).
