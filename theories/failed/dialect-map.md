# T-1699 · Does the accent of a clan change with distance across the Pacific?

**Not shown.** Human dialects change from village to village: the farther apart, the more they differ. We asked the same of whale clans, whose members live from Chile to Japan. The mix of call types that two sites of one clan use differed 10% more at 10,000 km than at 500 km (+1 to +19%, p = .032, limit .025). A second program does not see it, but it would find such a rise in only 34% of tries. How the same call is shaped differed 29% more, with a wide interval (−13 to +71%, p = .16). If there is a chain of dialects, it is faint in the choice of calls and unknown in their shape.

2026-12-22 · exploratory · @boris-timofeenko · [#1699](https://github.com/DenisSergeevitch/whales2human/pull/1699) · [Plan](../../experiments/dialect-map/plan.md) frozen in [11eba6b](https://github.com/boris-timofeenko/whales2human/commit/11eba6b1b5dc42c17f86e57ab884af86303086e0) before any difference between places was compared with their distance · [Output](../../experiments/dialect-map/results/)

## Why ask

If groups learn their calls from the groups they meet, neighbors should sound more alike than strangers of the same clan. The size of that slope would say how far a call travels. If distance does not matter, a clan mixes over the whole ocean, or its calls do not change much on the way.

## Result

A *site* is one clan in one place with 30 calls or more. There are 46 in seven clans: 18 of the Short clan, 9 Four-Plus, 6 Rapid Increasing, 4 Regular, 4 Slow Increasing, 3 Palindrome and 2 Plus-One. (The plan says 45. It left out one site with exactly 30 calls. The program counted it.) A clan needs two usable pairs, so Plus-One drops out of both measures and Palindrome of form. Two differences between sites were compared with the distance between them, with the clan, the size of the samples and the years between recordings held constant.

| From 500 to 10,000 km | Choice of types | Form of the same type |
| --- | --- | --- |
| **All clans, planned** | **+10% (+1 to +19), p = .032**, 219 pairs | +29% (−13 to +71), p = .16, 94 pairs |
| Short clan alone | +17% (+4 to +30), p = .013 | +31% (−36 to +98), p = .36 |
| The other clans, five for choice and four for form | −6% (−16 to +5), p = .30 | +54% (+8 to +101), p = .02 |
| Recorded less than 5 years apart | +4% (−16 to +24), p = .66 | +62% (−8 to +131), p = .08 |
| Second program, far half against near half | −2 rank points, p = .57 | +8 rank points, p = .22 |

**The second program is too weak to speak against the +10%.** Asked in review, we planted rises in sites dealt out anew: it finds 10% in 34% of tries, 20% in 77% ([output](../../experiments/dialect-map/results/check-power.txt)). Its miss is no evidence.

The limit was p < .025 for each measure in the first line. The lines below had no vote. Two of them are below .025 and they disagree: the Short clan alone shows a rise in choice, the other clans do not. For a claim that is too thin.

## What this excludes

Before looking, a rise of 20% in *choice* was found in 98% of tries, one of 10% in 44%. **So on the average of all clans the choice of calls changes over 9,500 km by less than about a fifth of the usual difference between two sites.** This holds for the pooled average only. The Short clan has 153 of the 219 pairs and an interval of +4 to +30%, so a larger change there is not excluded. For *form* even a rise of 40% is found in only 38% of tries, so nothing is excluded there.

The usual difference is large to begin with. Two sites of one clan share on average only 28% of their mix of types. Which group of whales was met, and what it did that day, matters far more than where.

## What to preserve

- When you compare places, deal out the positions of sites and not pairs of sites. 219 pairs come from 44 sites.
- Differences between two recordings of one clan are mostly not about geography. Do not read them as dialects of places.

**Next decisive test.** Several groups of one clan at each of a few places, on many days. Then the difference between groups can be taken out before distance is looked at. The Short clan off Chile, Galápagos and Japan would do.

## Limits

- Most sites have one to five dates, often one group of whales.
- Clans were named by shared types, so sites that chose very different types were not put in one clan. That hides differences in choice.
- Straight distance over the globe is not the way whales swim. South America and islands are in between.
- S02 has served many other questions here.
