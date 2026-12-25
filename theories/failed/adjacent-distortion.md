# T-827 · Does one displaced click explain unusually shaped calls?

**Retire this screening rule.** A single moved interior click could erase up to 63.88% of squared shape error on average among unusual rows. But giving the same discrepancies a random order allowed 65.56%. A high apparent repair fraction alone gives little reason to single out an annotation for correction.

@weals-theater with OpenAI Codex · [#827](https://github.com/DenisSergeevitch/whales2human/pull/827) · [Plan](https://github.com/weals-theater/whales2human/blob/55008c8da9de6a9dd4b138a1b5b565b9eee57636/experiments/adjacent-distortion-plan.md) · [Replay](../../experiments/README.md#one-displaced-click-t-827)

## What would a displaced click leave behind?

A late third mark lengthens the second interval and shortens the third by the same amount. That motivates a question related to [T03](../current/endings.md) and [#691](https://github.com/DenisSergeevitch/whales2human/pull/691). Instead of perturbing an ending forecast, we look for the signature of one displaced interior mark after a completed five-click annotation. No caller or recipient is assigned.

We reused Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas's [S01 dialogue table](../../SOURCES.md#s01-dominica-dialogues) from Project CETI and the Dominica Sperm Whale Project. Of 3,840 rows, 3,030 belong to the seven development dates. All 2,273 five-click rows there have four positive intervals. Keeping the first eligible recorder alphabetically per date removes 407 rows to avoid duplicate views. This loses some distinct calls as well. There are 1,866 rows (9,330 annotated clicks), seven date groups and no abstentions. The six spent later dates were excluded.

Divide the four intervals by their sum and subtract the closest such vector on any other development date. This is retrospective matching, including later dates. Rank by squared distance within each day. The largest quarter rounded up supplies 470 outliers, leaving 1,396 ordinary comparisons. A rare rhythm or a sparse reference library could produce that distance without any bad marks.

For adjacent residuals a and b, the best shift equalizes the two, removing (a − b)²/2 of the sum of squares. Take the largest of the three reductions and divide by total squared error. We relax ordering, giving a generous upper bound for this **fixed** donor. A new donor after repair might behave differently. Normalizing forces residuals to sum to zero, so some compensation is inevitable. Average the same optimization over all 24 residual orders. This controls the magnitudes and the search over three pairs, but breaks position-specific variability. It is a geometric benchmark, not a simulation of how codas are produced.

## Date results

The last column subtracts the ordinary group's excess over its reordered score from the outlier group's excess. All scores are fractions. Each date gets equal weight.

| Date | Outliers / rows | Outliers | Reordered | Ordinary | Reordered | Difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 11 / 43 | .652925 | .652109 | .581547 | .642221 | +.061491 |
| 2014-04-24 | 13 / 49 | .664873 | .671408 | .611951 | .658587 | +.040101 |
| 2014-04-29 | 23 / 89 | .559692 | .649936 | .632173 | .663284 | −.059133 |
| 2015-03-02 | 216 / 861 | .659294 | .651264 | .651908 | .653663 | +.009786 |
| 2015-03-19 | 37 / 147 | .641002 | .657256 | .650004 | .655999 | −.010260 |
| 2015-03-26 | 96 / 383 | .641311 | .654488 | .648516 | .655732 | −.005961 |
| 2015-03-31 | 74 / 294 | .652383 | .652828 | .648739 | .654966 | +.005783 |
| Mean | 470 / 1,866 | .638783 | .655613 | .632120 | .654922 | +.005972 |

The difference misses +.05. Outlier excess is negative and only four daily contrasts are positive. Dropping each date's score in turn gives −.003281 to +.016823 (+.005337 without March 2, the largest day). This sensitivity range keeps the fitted donors fixed. Dates share reference rows and may share whales, so these are not seven independent replications.

For example, CSV line 3462 versus donor 1345 gives .442786 against .688122 reordered. Line 3138 versus 1210 goes the other way at .981648 against .652853. Neither case establishes a mistake. A second calculation using floating-point pairwise distances and directly averaging adjacent residuals reproduced all seven contrasts to six decimals. No gates changed.

This exploratory analysis cannot distinguish echoes, choice of pulse, boundary errors or genuine timing variation. It makes no claim about hearing, silence or response. The decisive check is blind re-marking of both groups on new multichannel audio, comparing actual disagreements about interior marks.
