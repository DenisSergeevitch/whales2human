# T-1931 · A sea floor with features of half a kilometre or wider cannot be the whole reason why companions hunt at one depth

**Two dives within 1 km of each other on different days were hardly nearer in depth than neighbouring dives:** −.004 log units (p = .21; 1,260 pairs of visits). Close companions in the same dive were nearer by −.048 ([T-1566](../current/same-depth-again.md)).
**A sea floor strong enough to bring companions together would have shown, if its features are half a kilometre wide or wider.** Such made-up landscapes gave visits as weak as these in 0 to 2% of worlds. Finer features are not excluded, because the positions are not good enough. By the rule fixed before the score, anything above −.022 excludes a lasting place as the whole reason.
**What stays possible:** a patch of prey that lasts less than about three days, features finer than half a kilometre, and one whale that goes by the other. This test cannot tell these two apart.

@Danikanik · [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, public before the score](../../experiments/same-place/plan.md) · [output](../../experiments/same-place/output.txt) · [replay](../../experiments/README.md#same-place)

## The test

[Movebank archive](https://doi.org/10.5441/001/1.rj857167) by Irvine, Mate, Palacios and Follett (2019), CC0: nine whales of the Gulf of California, 2007 to 2008, depth once a second and GPS. 1,959 dives have a position. We take two dives within 1 km and at least a day apart, and the score of T-1566: the distance of the two depths, less the mean distance to the dives beside. Below zero means nearer at the same place. For chance each whale's depths move along its own dives.

| | Score | p | Pairs of visits |
| --- | ---: | ---: | ---: |
| **Within 1 km, another day (decides)** | **−.004** (chance −.009 to +.008) | **.21** | 1,260 |
| Within 0.5 km | +.001 | .53 | 526 |
| Within 0.25 km (not planned) | −.020 (chance −.031 to +.030) | .095 | 152 |
| Within 2 km | −.006 | .016 | 2,296 |
| At least three days apart | −.002 | .31 | 1,087 |
| Near the dives of T-1566 (5 km) | −.002 | .34 | 965 |
| Two different whales | +.006 | .85 | 860 |
| One whale on both visits | −.024 | .0015 | 400 |
| *Companions in the same dive (T-1566)* | *−.048* | *.0001* | *201 cases* |

**No map of the sea floor is needed for this.** Whatever stays in its place for days is in the test: floor, slope, a standing current, a lasting feeding ground.

## Trying to break it

- **Could it have seen a landscape?** A place that sets 20% of the variation of depth is found in 90% of tries or more on scales of 0.5 to 2 km, in 53% on 4 km. Without any 5% pass. The plan took the positions as exact and reached companions of −.043 at most.
- **With the error of the positions** ([error.py](../../experiments/same-place/error.py), after an audit). A known fix left out is missed by 0.16 km for gaps of 20 to 45 minutes and by 0.32 km for 45 to 75 minutes (medians). Companions share a place whatever the error, visits do not. The table is for landscapes that give companions about −.05, as in T-1566:

| Width of the features | Visits, no error | Error 0.3 km each way | 0.6 km | As weak as seen |
| --- | ---: | ---: | ---: | ---: |
| 0.25 km | −.011 | −.009 | −.004 | 10 to 48% |
| 0.5 km | −.036 | −.028 | −.015 | 0 to 2% |
| 1 km | −.058 | −.049 | −.031 | 0% |
| 2 km | −.044 | −.041 | −.033 | 0% |

- **A small part of the place is likely.** Within 2 km p is .016 (second program .035), within 4 km .037 (not planned). The size is an eighth of the companions'.
- **Without any one whale** the score stays between −.003 and −.007. Greatest depth instead of hunting depth: −.004.
- **A second program** sharing no code, with a correlation of depths less those of the dives around: +.02 at one place on another day (p = .16), against **+.35** for two whales within 3 km at the same time.

## A lead: a whale may come back to its own depth

When the *same* whale returned to a place, its dives were nearer in depth (−.024, p = .0015). It is one of nine planned side checks. After the score we looked closer: it is below zero for three of the four whales with enough visits and holds after three days (−.028) and a week (−.051, p = .012, 54 pairs of visits). The second program sees it within 2 km (p = .010), not within 1 km (p = .27). It says nothing about two whales. A test on other whales with long records could ask whether they remember a place.

## Limits

- Visits come from all nine whales, the companions of T-1566 from one group in March 2007. If the floor there is much steeper than elsewhere, visits elsewhere say less. Visits near their dives give the same. Where one of the two dives is of their own days, 27 to 29 March, the score is −.003 (chance −.022 to +.025, 209 pairs of visits, chosen after the score).
- A position in the middle of a dive is drawn between two fixes and can be off by some hundred metres. That weakens visits and not companions, so a fine landscape can hide (table above).
- Most pairs of visits lie at least three days apart. Only 350 of the 2,725 pairs of dives lie one to three days apart, too few to speak about that span.
- One agent wrote both programs.

**What would go further:** prey echoes along the track, or two whales that are near each other while only one of them can have met the prey.
