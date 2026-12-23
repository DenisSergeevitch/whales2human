# Plan · Does the accent of a clan change with distance across the Pacific?

Frozen before any difference between places was compared with their distance. Owner @boris-timofeenko.

**Idea.** Human dialects change from village to village. Neighbors speak alike, and the farther apart two villages lie, the more they differ, because people learn from those they meet. A whale clan is spread over a whole ocean. If its calls are passed on from group to group, groups 10,000 km apart should differ more than groups 500 km apart. If all groups of a clan meet and mix, or if calls are fixed from birth, distance should not matter.

**Two explanations.** *Dialect chain:* inside a clan, the difference between two places grows with their distance. *One clan, one voice:* it does not.

## Data

[S02](../../SOURCES.md#s02-pacific-codas) Pacific, calls with a named clan and type. A **site** is one clan in one place of the catalogue with 30 calls or more. Seen so far: the list of sites (45 in 7 clans, 18 of them of the Short clan), with numbers of calls, years and positions, and how many types two sites share. No difference between sites was calculated.

Most sites have one to five dates. So a site is often one group of whales on one day, and two sites differ for that reason alone. That makes noise and no link with distance.

## Measure

- **Distance:** great circle between the median positions, as ln(km + 100).
- **Form:** for types with 5 calls or more at both sites, root mean square difference of the logarithms of the median gaps, mean over types. Pairs of sites with 3 shared types.
- **Choice:** half the sum of differences between the shares of all types (0 the same mix, 1 nothing in common). All pairs of sites of a clan.
- **Held constant:** a level for each clan, the noise of small samples (square root of 1/n + 1/m, n and m the calls of the two sites), and the years between the two recordings (square root).

## Score

Slope of the difference on distance after removing what is held constant, pooled over clans. Comparison: the positions of the sites are dealt out anew among the sites of each clan, 5,000 times. A pair of sites is not independent of others, and this respects it.

- Each measure two-sided p < .025. Above zero: **dialect chain**. Not above: **not shown**, with a 95% interval for the change from 500 to 10,000 km.
- Reported without a vote: the Short clan alone, all others together, and only pairs recorded less than 5 years apart.

## Sensitivity, before the real score

At dealt positions a rise of 5, 10, 20 and 40% of the mean difference from 500 to 10,000 km is added. Count how often it is found.

## Check

A second program: ranks inside each clan, median over types, no regression, pairs split into near and far halves.

## What it cannot tell

Clans were named by the types that groups share, so sites of one clan share types by definition. That hides differences in *choice* and not in *form*. The map does not know the ways whales swim.

**Noted before the real score.** The planted sets show a strong test for *choice* (a rise of 20% is found in 98% of tries, 10% in 44%) and a weak one for *form* (40% in 38%). A miss for *form* will say little.
