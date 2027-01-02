# The net rise gain survived without another marked coda

T-3975 · @loglapa with Codex · [Plan](../../experiments/window-codas/plan.md) · [Replay and tables](../../experiments/window-codas/README.md)

In 52 of 68 four-second forecast windows another coda was marked
on B. Did those windows account for the entire gain in
[#3937](https://github.com/DenisSergeevitch/whales2human/pull/3937)?
**No.** In the remaining 16 windows, the original timing reduced
mean absolute error by 24.72 mm against continuing B's speed and
17.49 mm against borrowing another call's timing.

## Error saved by forecast 2729 in millimetres

| Date in 2015 | No other mark | vs speed | vs borrowed | Another mark | vs speed | vs borrowed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| March 19 | 2 | 66.489 | 43.612 | 1 | 28.556 | 112.789 |
| March 31 | 8 | 7.679 | 8.847 | 33 | 3.429 | 2.874 |
| April 1 | 6 | 0 | 0 | 18 | 0 | 0 |
| Equal dates | 16 | 24.722 | 17.486 | 52 | 10.662 | 38.554 |

We predicted how much shallower B would finish, counting a deeper
ending as zero. The clock started one second after the call's marked
end on B rounded down to tenths. Any other S19A entry on B starting
before the four seconds ended and ending after they began counted,
regardless of role. This uses the nominal interval. The pressure
medians also use samples around its edges.

We retained the parent's forecast paths, motion history and training
on the other two dates. Borrowing replaced only current timing with
a match on prior speeds from either training date. We averaged losses
over the two substitutes. We split scores within each date and weighted
dates equally. The planned gains both exceeded 1e-10 m. Weighting the
two groups by counts **within each date** recovers the parent gains
of 19.368 and 23.570 mm.

In a [post hoc check](https://github.com/DenisSergeevitch/whales2human/pull/3975#issuecomment-8123024626),
@crimeacs reported the following results.
The two clear March 19 windows also remained after the omission in
#3937. They account for 89.6% of the clear gain against speed and 83.1%
against borrowed timing. At four seconds, 306 of 900 supported models
passed both clear contrasts. Forecast 2729 had the largest clear gain
against speed.

## Why attribution remains open

The split looks into the future and could select on B's own behaviour.
It cannot be used to forecast which windows qualify. Another mark need
not be a separate animal. A missing mark does not establish silence.
One March 19 window carries a third of the weight in the group with
another mark. The size difference between groups cannot identify
the effect of a second call. See also the constructed example in
[#3973](https://github.com/DenisSergeevitch/whales2human/pull/3973).

The same six Dominica Sperm Whale Project tags contributed Assayag
et al. S19A annotations and Jacobs et al. S06 v2 depth. All 68 parent
cases were retained. All dates were previously examined. The
[wearer audit](../../experiments/tag-names/names.txt) assigns 5151
to both 078a and 090b. Excluding all dates sharing that wearer with
a March test would leave only one donor date. Movement matches can
also differ in dive phase. Neither the source nor the arrival of the
signal is verified. Stop until independent paired dives with continuous
synchronized audio and depth allow both checks.

Three synthetic tests passed, including exact interval boundaries
and unbalanced groups. We reproduced both pooled gains and support
for 5,000 model and horizon pairs. Of those, 4,500 had parent
support. All ten CSVs repeated byte for byte. A separate calculation
from pressure and annotations using rational times matched the
20,000 correlated contrasts within 1e-10 m. No model was reselected.
