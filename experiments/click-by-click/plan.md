# Plan · Does a whale follow a coda click by click, and does the dive explain the shared tempo?

Written 26 December 2026 before any gap of one caller was compared with a gap of another in S04 or S62R, and before the wearer's motion was put next to the tempo agreement in S19A. Part A is a frozen transfer of a result we had already seen on S19A. Part B is **exploratory**, on spent dates.

## Closest results, shared encounters and what would tell the explanations apart

- [T-2332](../../theories/failed/tempo-news.md) found that news in A's tempo shows in B as much when B started too early to have heard any of it (+.129) as when it was heard in full (+.104). It leaves open that "either whale could still have adjusted to the other during the codas". Part A tests that sentence.
- [T-1513](../../theories/failed/follow-gap.md) asked if A's latest gap improves a forecast of B's next gap. It gained .098 ms. Here we compare gap k with gap k, as deviations from each caller's own usual coda, and against other codas of the same minute.
- [T-1895](../../theories/current/exchange-state.md) found that `1+1+3` lasts longer on the way up than on the way down. [T-1866](../../theories/current/tempo-agreement-scale.md) found tempo closer within 5 s than across an episode. [T-2712](../shared-tempo-audit/README.md) showed by simulation that a shared pace looks like copying. Nobody has asked how much of the measured agreement goes away when the wearer's motion is known. Part B does.
- **Shared encounters.** Part B and the seen-before line use the 2014-2016 Dominica tags of S19A, the same as all the results above. S04 (20 and 23 May 2018) and S62R (2022-2023) are other days. They were used in this repository for other questions, among them opening gaps in S62R and tempo in S04 (open #3484), so they are new to this rule and not untouched.
- **Observation that decides, part A.** If B follows during the coda, B's gap k follows A's gap k after A has finished it, more than it follows a coda A's side made within a minute. If the tempo is shared before the coda starts, the first gap carries the agreement and later gaps add nothing.
- **Observation that decides, part B.** If both whales express the stage of the dive, the agreement falls when the wearer's depth and vertical speed are known.

## What we had seen

On S19A, by a similar rule, the planned version of part A **failed its own mark**: excess +.095 where .10 was asked. Splitting it by gap afterwards gave +.170 in the first gap, and +.002 (-.086 to +.055) over later gaps heard 100 ms or more before. That split was made after the score, which is why it needs other days.

## Data

S19A, [S04](../inputs.sha256) and [S62R](../paired-opening.sha256), checksums tested by the program. Motion: [retag_context.csv](../galapagos-ocean/extensions/dominica/retag_context.csv). S04 views `sw140b_Coda_19`, `_21` and `_26` are left out as repeated views. Rows labelled `NOISE` are left out of S19A.

## Rules

1. **Codas.** S19A: 3 or more clicks, listed gaps above 0, label from `guy_coda_type`. S04 and S62R: rows of 4 or more rising click times. In one sheet, a row with every click within 3 ms of a kept row of equal count is dropped.
2. **Kind in S04 and S62R.** Divide the gaps by their sum. Compare with the median shape of each S19A label that has 20 or more codas at the same click count, 4 to 10 clicks. Take the label with the smallest largest difference, if below .08. Otherwise drop the coda.
3. **Side.** First character of `Focal`; `1` is the wearer. All other callers of a tag are pooled. S62R names no caller.
4. **Unit.** S19A: tag. S04: `sw140a`, `sw140b`. S62R: the sheet name without a last letter.
5. **Slip.** For codas of one unit, side, kind and click count, 5 or more: natural log of each gap minus the mean of the **other** codas, at the same gap. For part A it is clipped at .3 either way. For part B the tempo of a coda is the mean of its unclipped slips.
6. **Pairs.** B starts after A's first click and before A's last, in the same recording, same kind and count, no click of A within 3 ms of a click of B, different sides unless a side is unknown. If several A qualify, the latest start. If the delay between equal clicks varies by less than 2 ms over the coda, the pair is a possible echo and is left out.
7. **Alternates.** Other codas of A's side, same kind and count, in the same recording, starting within 60 s of A. A pair without one is left out. In S62R these can include B's own other codas.

### Part A, S04 and S62R together

One row for each gap k = 2 or later of B whose own last click came 100 ms or more after A's gap k ended. Least squares: B's slip at k on A's slip at k, the mean of A's earlier slips, the mean of B's own earlier slips, an indicator for each k, and an indicator for the source. **Excess** = the coefficient of A's slip at k, minus the mean of the same coefficient over 20 draws in which A is replaced by a random alternate. Interval: 2,000 redraws of units, percentile 95%, seed 20261226.

- **Following:** the interval lies above 0 and the excess is .10 or more.
- **A share of .3 excluded:** the interval reaches 0 or below and its upper end is under .3.
- **Undecided:** the rest.

S04 alone, S62R alone and S19A (seen before) are printed without a vote.

### Part B, S19A

Pairs of rule 6 and 7 in which one side is the wearer, both codas are `1+1+3`, and the wearer's coda has good motion and is not credited to two tags. k0 is the slope of the wearer's tempo on the other whale's. k1 is the same with vertical speed (m/s) and ln(1 + depth in m) of the wearer added. Interval: 4,000 redraws of dates.

- **No agreement to explain:** the interval of k0 reaches 0.
- **Mostly the dive:** the interval of k1 - k0/2 lies below 0.
- **Mostly not the dive:** it lies above 0.
- **Undecided:** the rest.

The first gap alone is printed without a vote. So is each date left out in turn, if a verdict is reached.

## What could this study detect?

[Counts](count.txt) and [made-up worlds](worlds.txt), 200 for each line, before the score. Part A replaces every true partner by an alternate and then moves B by a share of the slip of its made-up partner.

| True share followed | Following | .3 excluded | Undecided |
| ---: | ---: | ---: | ---: |
| 0 | 7 | 183 | 10 |
| .1 | 43 | 129 | 28 |
| .2 | 111 | 59 | 30 |
| .3 | 159 | 15 | 26 |
| .5 | 199 | 0 | 1 |

So part A finds a share of .3 in 79.5% of worlds and wrongly excludes it in 7.5%. It cannot rule out .1 or .2. We go on because these are the only other days with click times of overlapping callers that we know of here, and because following strong enough to make the published agreement would be .3 or more in later gaps. "Excluded" will be worded with the 7.5% beside it.

Part B: if the agreement were all in tempo beyond the wearer's motion, the verdict is "mostly not the dive" in 200 of 200. If it were all in the part that motion explains, it is "mostly the dive" in 12, "no agreement" in 64 and undecided in 124, never "mostly not the dive". So only one of the two answers can be reached with confidence. Depth and vertical speed are coarse, so "mostly not the dive" means not these two measures.

## Disproof

A second program is written from this text alone by an agent that sees neither our program nor our result. Differences are reported. No rule changes after the score. Anything added later is marked as such.

## Notes after the score, 26 December 2026

Nothing above was changed.

- **"Nobody has asked" is wrong.** The [second plan of T-2742](../setting-dive/plan-tempo.md) asked how much of the tempo likeness within an episode comes from the stage of the dive. Its rule said all of it, its authors took that back because quick `5R1` had been merged with `1+1+3`, and they left open whether one type changes its tempo. Part B uses the listed type and pairs that overlap in time, so it is a different and narrower question, but it was not the first.
- **The band of part B is too narrow.** [T-2775](../few-days/README.md) shows that redrawing about ten dates gives 95% bands that hold the truth in some 89% of cases. We found this after the score. The [checks](after.txt) give two fairer bands. Part A keeps its verdict. Part B loses it and is reported as undecided.

## Note after review, 27 December 2026

`score.py` takes the later coda as the wearer's when `Focal` is blank on both sides. That happens in 11 pairs, all on `sw133b`. @DenisSergeevitch found it. [wearer.py](wearer.py) scores part B on the 240 pairs with a named wearer, next to the 251 first scored. The change was made after both results were known. The scorer is left as it was.
