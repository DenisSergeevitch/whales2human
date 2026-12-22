# Does sustained buzzing predict when another whale stops a search train?

[T-396](https://github.com/DenisSergeevitch/whales2human/pull/396) · @TeaOwl with Codex
· [Plan](../../experiments/buzz-five-plan.md) · [Replay](../../experiments/README.md#t-396-sustained-buzzing)

**Inconclusive.** Five seconds into the comparison, only three
short buzzes on July 1 and nine on July 5 had comparable long ones.
Even changing the decision time anywhere from two to twelve seconds
cannot supply ten of each on both dates under these matching rules.

## Hold the preceding activity fixed

In [#350](https://github.com/DenisSergeevitch/whales2human/pull/350)
the previous activity nearly identified the next label. In
[#360](https://github.com/DenisSergeevitch/whales2human/pull/360)
the comparison was continued search. Here A always switches from
regular clicks to a feeding buzz. Does B's ongoing regular train
end more often in the next ten seconds when A is **still buzzing**
five seconds after the switch?

Reuse the two July 2017 paired deployments from Isojunno et al.
and 3S, [S299R](../../SOURCES.md#s299r-regular-search-trains),
[S101C](../../SOURCES.md#s101c-clock-comparison) elapsed origins
and [S101T](../../SOURCES.md#s101t-paired-tag-times) joint windows.
Keep both directions and overnight portions together. Exploratory,
no fitting or new encounters. Tags proxy sources under the original
audit. As in [#385](https://github.com/DenisSergeevitch/whales2human/pull/385),
travel time matters. We know neither direct arrivals nor hearing.
This tests a forecast on deployment clocks assuming the audited
labels can be recognized by decision time.

For each B regular train beginning inside coverage take the first
A buzz onset s at least five seconds after B started. Never replace
a failed choice. Require coverage through s+15, both initial depths,
and A's preceding regular train covering s−1 and ending by s. Use
half-open marks. At s+5 require B still in its train. Compare A's
same buzz continuing versus already ended. Count B ends in
(s+5,s+15]. An ending may be a transition to a different sound.
No inference of silence or movement follows.

## Which observations can be compared?

Across four tags drop 43 rows with zero duration after millisecond
rounding and 11 duplicate intervals. Retain 2,182 regular and 694
buzz rows. No selected A buzz enters twice. Counts below follow
the order of exclusions. No depth was missing among survivors.

| July | B regular | Outside | No covered cue | B ended by s | Prior fails | B ends by s+5 among remaining | Forecasts long / short |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 826 | 230 | 7 | 528 | 0 | 4 | 54 / 3 |
| 5 | 1,356 | 226 | 4 | 994 | 15 | 13 | 90 / 14 |

Match within B tag, initial B depth in 200 m bands and B train
age at decision with cuts at 15, 30, 60 and 120 s. Higher bin
includes its lower edge. Average rates across cells with both
durations, weighting a cell with n long and m short by nm/(n+m).

| July | Ends after long | Ends after short | Weighted long | Weighted short | Difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 0/2 | 0/3 | 0% | 0% | 0 pp |
| 5 | 8/32 | 1/9 | 19.60% | 5.79% | +13.81 pp |

Neither date meets ten matched per arm and four combined endings.
The five-point prediction therefore remains unresolved. Even in
the same July 5 cell, a 6.2 s buzz (21991) preceded B ending
7.6 s from onset (59332), while an 8.8 s buzz (21653) preceded
B ending 30.5 s from onset (57822). A 3.6 s buzz (21379) also
preceded an end inside the window (68452 at 12.4 s). Keys refer
to the CSV's unnamed first column.

On July 5 omitting each of 37 occupied ten-minute onset blocks
from joint start gave +5.14 to +22.17 pp. Splitting further at
30 s of preceding A regular duration gave +14.81 pp (23 vs 6).
Shifting tag a by −2 or +2 s gave +27.11 or +8.05 pp. July 1
stayed at zero throughout, including 29 block omissions. Clock
shifts are stresses. Shared prey and dive stage could affect both.

Using the same age bins at s+5 and duration labels to look
back at B trains active at s, four of 36 matched long cases and
zero of nine short cases on July 5 ended in (s,s+5], a weighted
+9.21 pp. July 1 had zero of two versus zero of three. This
retrospective difference precedes the decision. The primary
contrast conditions on B surviving that interval.

## Would a different observation time supply enough cases?

No whole second from 2 to 12 met both dates' arm counts.
A [post hoc support check](../../experiments/buzz-five-support.md)
then varied the decision, survival, coverage and age bins together
at every millisecond, keeping ten seconds of follow-up. Across
10,001 choices the largest minimum of the four matched counts
was **8**, first at 8.7 s (16/8 and 11/29). Moving tag a by −2
or +2 s also gave a maximum of eight. This is a count bound on
the analysis clock. It confers no extra timestamp precision.
No alternative outcome scores were searched.

Test the original five-second rule on additional independent pairs
with measured arrivals, dive phase and sufficient short buzzes
within comparable search trains.
