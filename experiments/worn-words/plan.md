# Plan · Do common calls wear down like common words?

Frozen before the length of any type was compared with how common it is. Owner @boris-timofeenko.

**Idea.** Words that people say often get shorter with use. *Good day* becomes *g'day*, and speakers of one language shorten a word that speakers of another say in full. Many whale clans share the same types of calls but use them at very different rates. If calls are handed on by use, a type should be **shorter in the clan that uses it more**. Comparing one type between clans removes the obvious objection that short types are simply other types.

**Two explanations.** *Wear:* inside a type, length falls as its share in the clan rises. *No wear:* the length of a type in a clan has nothing to do with its share.

## Data

| Role | Source | Cells |
| --- | --- | --- |
| First test | [S02](../../SOURCES.md#s02-pacific-codas) Pacific, calls with a named clan and a type | 167 cells of 39 types in 7 clans |
| Second test | [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`, clan EC1, without `NOISE` types and unit `ZZZ` | 79 cells of 12 types in 10 units |

A cell is one type in one clan, or in one unit of EC1. The Pacific needs 10 calls on 3 dates, Dominica 5 calls on 2 dates. A type needs 3 cells. Seen so far: these counts, and how many calls and dates each clan and unit has. In [#1421](https://github.com/DenisSergeevitch/whales2human/pull/1421) we found a lead that calls of one type became faster over four decades. Wear would be one reason for that. We did not look at how common the types are.

Close work: [T-1298](../../theories/current/longer-faster.md) asks whether calls with more clicks have shorter gaps (Menzerath's law). Zipf's law of abbreviation compares different types with each other. Neither compares one type between groups.

## Measure

- **Share:** ln(share + 0.001), where the share of a type is averaged over the dates of the clan with 10 calls or more, each date once.
- **Length:** mean of ln(duration) on each date, then the mean over dates.
- **Score:** slope of length on share after removing a constant for every type and a constant for every clan, cells equal. Given as the change of length when a type is ten times as common.
- **Comparison:** hand the whole list of shares of one clan to another clan. The Pacific has 5,040 such orders, all are used. Dominica gets 20,000 random orders. Clans, and not cells, are therefore the units.

## Verdict

- **P1.** Pacific slope below zero, one-sided p < .05.
- **P2.** Dominica slope below zero, one-sided p < .05.
- **Wear supported:** both. **Lead:** one. **Not shown:** neither. A slope above zero with two-sided p < .05 in both would be the opposite rule and is reported as such, without a claim.

## Sensitivity, before the real score

At random orders of the shares, shorten the calls by 0, 2, 5 and 10% for every tenfold rise of the share and count how often P1 and P2 pass. At 0 it must be about 5%.

## Check

A second program without shared code: medians, and pairs of clans. For every type and pair of clans, does the clan with the larger share have the shorter calls, after each clan's typical speed is removed? The same handing over of shares gives p.

## What a pass would not show

Seven clans are few. Types come from a sorting by rhythm and speed, so a type in a clan where it is rare may hold strays of other types. Wear is one reading. A type could also be shorter where it is common because it is made in another situation there.
