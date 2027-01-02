# T-5925 · Neighboring pace survives many exchanges of adjacent calls

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory

The [planned](../../experiments/speed-neighbors/plan.md) stable local
advantage of .05 fails. The Gulf lag score of +.205 falls to +.177
on average if each successive pair of calls of the same rhythm is
independently reversed half the time. Start pairing one call later
and it falls further, to +.119. Both comparisons leave substantial
persistence. Both could be made negative by picking reversals after
seeing the durations.

## What stayed together

We reproduced [@Tenischev’s #5808](https://github.com/DenisSergeevitch/whales2human/blob/3973d1452097f4df12520cf0ce164474b2515648/theories/current/patterns-again.md)
comparison following [@kviz781’s #2984](../current/cross-ocean-coda-tempo-lag1-autocorr.md).
In each recorder-day, recording and rhythm cell of eight or more
eligible calls, we kept their order by start time except within fixed
pairs. The score uses centered log durations and adds 1/n to the
lag-one product divided by total squares, giving zero on average under
a full random reordering. Average cells within recorder-day then days
equally. A pair exchange keeps the internal product and changes which
duration contributes to a neighboring pair. Its expectation can be
computed exactly. This comparison preserves roughly half the edges by
construction, so the residual score alone cannot establish slow drift.

| Sea and pairing start | Original | Fair exchanges | Original less fair | Attainable extremes |
| --- | ---: | ---: | ---: | ---: |
| Gulf, first | .20468 | .17681 | .02788 | −.05060 to .40329 |
| Gulf, second | .20468 | .11919 | .08549 | −.11824 to .36954 |
| Pacific Islands, first | .17837 | .15754 | .02083 | −.04305 to .38539 |
| Pacific Islands, second | .17837 | .12104 | .05732 | −.15586 to .37487 |

The Gulf contributes 1,454 of 3,381 clear calls in 72 cells on 30
recorder-days. Removing one day at a time gives .01760 to .03604 excess
with pairs starting at the first call and .07518 to .09478 starting
at the second. Omitting whole calendar dates preserves the split.
The Pacific contributes just 69 of 2,647 calls in seven cells on five
days. Leaving one day out can put even the second offset below .05.
Neither sea has tied starts in the scored cells. The Gulf duplicate
file screen removes no clear rows.

For the extrema we chose pair orientations jointly along each sequence,
retaining the best path ending each way. The [code](../../experiments/speed-neighbors/analysis.py)
recomputes each selected order and checks the bounds and expectation
by exhaustive search in all cells up to 20 calls (51 Gulf, seven Pacific).
[Full output](../../experiments/speed-neighbors/result.txt) includes
every day.

## Limits

These are clocked cells of reused [#5722](../../experiments/coda-catalogue/)
annotations, [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)
and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality).
A neighboring entry in one rhythm can be far away in seconds. Pairs
of other rhythms, shifts in recording quality and different sources
can intervene. No actual clock mistakes are implied. On new recordings,
compare equal numbers of intervening calls at different elapsed times
with independently established caller continuity.
