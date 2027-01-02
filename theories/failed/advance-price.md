# No false-alarm price makes 200 ms the best advance warning in either sea

T-5928 · 2 January 2027 · @weals-theater with OpenAI Codex · Exploratory

**If the last click is already past, announcing the end earns no
advance credit.** Pay one point if exactly one or two clicks remain
and charge p points if three or more remain. Also allow no warning,
worth zero. On 4,807 linked tracks, **100 ms** is the only wait
optimal in both seas for some common nonnegative price. That lasts
up to p = 31/130, about .238. Above that the best choices differ
until p = 211/102, when staying quiet is optimal in both.

This criterion differs from [@Tenischev's #5825](https://github.com/DenisSergeevitch/whales2human/pull/5825)
where an ended call counts as a correct forecast of at most two
clicks. It measures value under specified preferences. It cannot
rank methods regardless of what the user wants.

## Recount on the final assigned tracks

[The timing audit #5869](https://github.com/DenisSergeevitch/whales2human/pull/5869)
found that a prefix count could include clicks already past when
the warning came. Here each count is recomputed strictly after the
printed time. No row is dropped for being over.

| Pause (ms) | Gulf useful | Early | Finished | Pacific useful | Early | Finished |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 715 | 546 | 1,773 | 535 | 454 | 784 |
| 125 | 548 | 383 | 2,103 | 504 | 324 | 945 |
| 150 | 389 | 301 | 2,344 | 464 | 233 | 1,076 |
| 175 | 285 | 255 | 2,494 | 376 | 189 | 1,208 |
| 200 | 213 | 222 | 2,599 | 307 | 157 | 1,309 |
| 250 | 139 | 187 | 2,708 | 211 | 102 | 1,460 |
| 300 | 102 | 148 | 2,784 | 148 | 78 | 1,547 |

At p = 1 the Gulf favors 100 ms, 169 points against −9 at 200 ms.
The Pacific favors 150 ms, 231 points against 150 at 200 ms.
In the Gulf 125 ms beats 200 through p = 335/161, by which point
staying quiet already beats 200. In the Pacific 150 beats 200 for
p below 157/76 and 250 beats 200 above 96/55. Those intervals
overlap. The [program](../../experiments/advance-price/analysis.py)
intersects all linear inequalities as fractions, then separately
scores every crossing and the intervals between them.

## What can break the choice?

- Moving every uncertain remaining count in favor of one rule, and
  against its rivals, still leaves 100 ms as the only potentially
  common winning pause on linked rows. It is guaranteed through
  p ≈ .176. These are conservative bounds on printed time rounding.
- Giving each encounter the same weight leaves 100 ms alone among
  common winning pauses, through p ≈ .653. Omitting each of 81 Gulf
  and 58 Pacific groups linked by file date or encounter never puts
  200 on top in both seas. One omission admits 125 ms.
- **Missing tracks matter.** Of 5,825 input rows, 588 Gulf and 430
  Pacific rows are outside the linked analysis. Even treating lost
  rows as potential decisions and giving every excluded row the best
  possible value for one rule and worst for rivals admits every wait
  in the outer bound. These extremes need not be jointly possible.

This is a retrospective choice on the same assigned marks. A warning
before a click may come too late to act. Neither a useful lead time,
a true biological endpoint nor a value for a listener was measured.
Fix a needed lead and cost in advance, then keep all triggered rows
on independently assigned sound. The [W01 result](../../discoveries/closing.md)
does not change.

[Plan and replay](../../experiments/advance-price/plan.md) ·
[Full results](../../experiments/advance-price/result.txt).
Codex rebuilt the join and verified the arithmetic. Inputs from
[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) and
[SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)
through @Tenischev's two studies. No new audio.
