# Nine pairs account for 21 shared-control conflicts

[Plan](plan.md) · [Code](support.py) · [Group and omission counts](support.csv) · [Original audit](../../discoveries/company-identity.md)

In each of nine recordings, two direction tracks matched at least one
of the same lone tracks by pulse spacing. **All nine pairs stayed at least
15° apart at three common window centres spanning one minute.** Gaps in
the track summaries cannot explain these particular conflicts. If the
directions represent different whales, an identification system should
abstain from assigning the same individual to both. The check cannot
choose which match to keep. Both could be wrong.

| Reused panel | Shared controls counted per pair | Distinct pairs | Links removed | Links left | Company appearances left |
|---|---:|---:|---:|---:|---:|
| Eleven spent groups | 21/21 | 9/9 | 42 | 365/407 | 260 |
| Northeast Channel 2022 development | 26/29 | 12/14 | 48 | 148/196 | 106 |

Each row removes links only for supported cases. Three development
cases lacked a complete triple. The 365 remaining test links cover
105 group-dates and 56 recorder-weeks. These are counts of retained
candidates, with no confirmation of identity. Eleven test cases came
from one Georges week. Across 57 single-week omissions every remaining
case passed (10 to 21 cases, six to nine pairs, four or five groups).
Omission numbers follow sorted group and week keys. Neither repeated
controls nor overlapping windows count as independent evidence.

## What the recording can tell us

The [beam tracker](https://github.com/DenisSergeevitch/whales2human/blob/8d2b836245a5619f098f2ba48526efda2dee8cf8/experiments/adeon/far.py#L55-L84)
uses 60-second windows every 30 seconds. Adjacent windows share half
their time. The first and third windows are disjoint. A common centre
does not require simultaneous clicks. Persistent reflections or tracking
artifacts could also produce two directions. The [earlier direction
review](../whale-minutes/studies.csv#L98) found no material dependence
for #2389. We still use the same recorder and reused tracks.

[Doubling both requirements](persist.md) left only three of nine pairs
at 30° over two minutes. Only six pairs had enough coverage to attempt
that span. All six passed at 15°. Requiring consistent angular order
alone changed no count.

[Shifting one track](shift.md) by ±30 or ±60 seconds tied zero
on every comparison with identical available starts. The separation
persists over nearby windows. Exact timing adds no discrimination here.

[Changing the estimated vertical](tilt.md) by 10° in six ways still
gave two separated tracks at a common original triple in every test
recording. The track indices can change. This tests the presence of
two directions in the scene, without tracking the original pair
across calibrations.

## Replay from the repository root

Use Python 3.11 and Git with the [pinned revision and table mappings](../recheck-company-identity/plan.md)
available locally. No new download or annotation is needed in a full clone.
The input reader checks Git blob IDs. [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings)
by the University of New Hampshire and JASCO Applied Sciences, [NOAA NCEI](https://doi.org/10.25921/3xxc-dy12),
2025. We reuse @abarsegov and earlier contributors' derived pulse, pace
and bearing tables through @SeiOkami's #3130. Only aggregate outputs
are supplied. [#3603](https://github.com/DenisSergeevitch/whales2human/pull/3603)
studies indirect links. This test checks the direct exclusion premise
without reassigning identities or rescoring behavior.

```sh
for check in support ind shift persist tilt
do
  python3 -IB "experiments/coepoch/${check}.py" || exit 1
done
git diff --exit-code -- experiments/coepoch
```

The [independent recount](ind.md) uses control-set intersections
and decimal angles. It verified all 7,558 pace rows against the
bearing tracks and reproduced both panels and the omission ranges.

## Second extraction

[Matching by track times alone](transfer.md) recovered measurable pulse
spacings for five of 21 shared cases. Three still met both spacing tests
at printed precision, two throughout the rounding intervals. Thirteen
cases were outside catalogue coverage.

[Follow-up on click delays](lag.md) found a selection problem. The
catalogue filters delayed copies before export. A negative result on
the surviving pairs cannot resolve the echo alternative.

[Fixing the delay tie](tie.md) recovered all nine artificial drifting
copies. Independent clocks also passed. Abstaining on competing delays
removed those false flags at the cost of all flagged regular copies.
