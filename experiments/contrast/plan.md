# Plan · Do clans keep their calls easy to tell apart?

Frozen before any distance between types of one clan was compared with chance. Owner @boris-timofeenko.

**Idea.** The vowels of a language spread out over the mouth, so that listeners do not mix them up ([Liljencrants and Lindblom 1972](https://doi.org/10.2307/411991)). If the types of calls a whale clan uses are signals with different jobs, the clan should likewise avoid two types that sound nearly the same. If types are only habits, a clan may well use a heap of similar ones, as a family has its accent.

**Three explanations.** *Contrast:* the types of one clan lie farther apart than chance. *Style:* they lie closer together, since a clan has its way of clicking. *Neither.*

## Data

[S02](../../SOURCES.md#s02-pacific-codas) Pacific, calls with a named clan and a type. A clan **uses** a type with 10 calls or more on 3 dates and at least 0.5% of its calls. Only types of 3 to 10 clicks have names. Seen so far: how many types each clan uses for each number of clicks (2 to 11 for short calls, 0 to 4 for long ones), 7 clans. No distance was calculated.

The Mediterranean and Dominica cannot serve as a second test. One or two clans use nearly all types there, so there is nothing to choose from. This test therefore stands alone and is **exploratory**.

## Measure

- **Type:** median of each gap over all its calls in the ocean, whatever the clan. **Distance** of two types with the same number of clicks: root mean square difference of the logarithms of their gaps. It sees both rhythm and speed.
- **Nearest rival** of a type in a clan: the closest other type that the clan uses with the same number of clicks. Types without one are left out.
- **Score:** mean over all pairs of clan and type of ln(distance to the nearest rival).
- **Comparison:** who uses what is shuffled, 5,000 times, for each number of clicks. Each clan keeps the number of types it uses, and each type keeps the number of clans that use it (pair swaps of the table of clans and types). So neither rich clans nor popular types can make a difference.

## Verdict

Two-sided p < .05. Above chance: **contrast**. Below: **style**. Otherwise **not shown**, with the 95% interval of the ratio of distances. Also reported without a vote: each clan alone, short calls (3 to 5 clicks) and longer ones, and rhythm alone (gaps divided by their sum).

## Sensitivity, before the real score

For each number of clicks the table of use is replaced by the most spread out of 1, 2, 5 or 20 shuffled tables, and in the same way by the most crowded one. At 1 it must pass in 2 to 3% of tries on each side.

## Check

A second program: mean distance of all pairs in a clan in place of the nearest rival, types of random draws in place of swaps, and medians of single clans.

## Known traps

Types were found by a sorting that splits calls where they form heaps. It was done for the whole ocean, so it keeps types apart in the shuffled clans as well. A clan could be made by sorting too: clans were defined by shared calls. That makes a clan's types *shared*, not near or far from each other.
