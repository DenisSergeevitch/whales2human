# T02 · Does a change of first voice predict an unusually long run?

[Reproduction and inputs](../../experiments/lead-runs/README.md) · [Original question](../current/shared-rhythm.md) · [Decision history](../../experiments/lead-runs/PLAN.md)

**Verdict — the stronger forecast failed.** A striking change of order
can last at least seven pairs. The evidence does not establish that
an early entry is a special handover signal, an independent change of
pace by the other whale, or a reliable excess over ordinary persistence.
Here a voice leads if its coda reaches a recorder first. Both whales
continue to call. No intent or identity follows from starting first.

## What the forecast had to beat

On [S19A](../../SOURCES.md#s19a-retagged-deployment), start from AB then BA.
At the second onset of BA plus 0.5 s, forecast two further BA pairs.
Compare AB AB followed by AB AB with identical future coverage.
The four-pair comparison uses at most 8 s for each return, with no
intervening coda. A valid run can begin at another pair of the same
recording. The [replay](../../experiments/lead-runs/README.md#unit-prediction-clock-and-exclusions)
keeps the overlapping and disjoint analyses separate.

| Test | After a change | After no change |
| --- | ---: | ---: |
| Main | 17/24 | 64/93 |
| Greedy disjoint windows | 8/13 | 28/40 |
| Split at tied marks instead of dropping affected RECs | 20/34 | 88/126 |
| S01 alternative labels and times | 15/22 | 57/83 |
| May 2018 | 0 eligible | 8/9 |

The main difference is +2.0 percentage points. Resampling whole
recording dates gives a central 95% range of −12.9 to +28.8 points.
Omitting any one date gives −3.4 to +6.7 points. Only seven dates have
both kinds of eligible window. The equal-weight difference there is
+29.7 points, with four positive dates, two negative and one tied.
Sparse denominators give that answer very different weights.
26 March supplies 7/10 switches retained, leaving 10/14 elsewhere.
There are 17 retained cases, 15 known reversions and **46 unresolved**
among all 78 changes. The last group includes eight ends or incomplete
last pairs and 38 other breaks. No inference of silence. Only one of
the 17 has six subsequent codas with no overlap after the opening pair.

## Can the opening predict three first starts by B?

Score sooner, at the second onset of the **opening** pair plus 0.5 s.
Define early entry as at most half a second after A. The original
effect looks sizeable. Early and late groups have different follow-up.

| Opening | All | Next observable | Changed | Three next pairs observable | Changed in these | B first on all three |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Early B | 360 | 198 | 61 | 59 | 18 | 13 |
| Later B | 226 | 122 | 17 | 58 | 6 | 4 |

Before a change, 13/59 vs 4/58 gives +15.1 points (whole-date central
95% range +4.4 to +25.3). **After** a change, 13/18 vs 4/6 gives
+5.6 points (−47.8 to +31.9 in 48,349 defined resamples).
With at least two prior A leads including the opening, 6/9 changes
last. With at least three, 0/2. Both hits in the 26 windows with
three complete prior and three following pairs have the same sequence
BBB A BBB. On 26 March, rows 1614 and 1697 can be read equally well as
one interruption of B. A special forward cue is unnecessary.

A two-bin forecast fitted on other dates improves pooled Brier loss
from .127114 to .122308 but worsens equal-date loss from .158863 to
.162289 and disjoint-window loss from .136479 to .137016. Fit on the
seven earlier development dates, it improves .130342 to .120465 later
(6 successes in 39), then worsens .019888 to .026502 in May (0 in 9).
Adding A's click count, first gap and gap change available at 0.5 s to
history and entry lag worsens the date-held-out pooled loss from
.132316 to .134533. Censoring A at B's onset also fails (.134636).
These features and cutoffs had already been examined in related tests.

## Can two clocks do this?

The interval from opening to takeover is necessarily shorter for B.
Extrapolating that interval predicts all 24 will hold. Restarting at
takeover with the older pre-opening intervals gets 12/18 right compared
with 13/18 by always predicting retention. Seven of the 17 successful
leaders keep the initial cushion without a shorter summed interval over
their next two returns.

In the subset with intact two-label recordings and enough calls in both
streams, 9/12 persist (75%). Across 4,999 circular shifts of one intact
train, only three draws cover every observed positive-support date.
The median number of covered changes is five. The pooled upper tail is
.321 among nonempty draws. A second, exact integration conditions on
the same number of observable changes per REC, rebuilding pairings.
This stringent conditioning is rare. Relative phase alone then yields
71.24% or 73.96% according to which train is shifted, upper tails .530
and .619. A rigid ±2 s shift gives .343. The earlier forecast in this
subset (8/31 vs 1/38) has conditional upper tails .129 and .233 under
the two circular controls. They preserve the realized spacings but
can break shared activity. Neither the independence of the two whales
nor a causal exchange can be established with these surrogates.

## Two receivers and a failed match

On 1 April 2015, records sw091b002_13142 rows 2754–2769 and
sw091a003_15145 rows 2684–2699 show **AB then seven BA pairs**
over 31.605 s. Both receivers show a first lead of 60.4 or 64.7 ms
followed by gaps of 437–969 ms in the opposite direction. In all seven
later pairs B finishes before A starts. The previous five A leads are
in another block, separated by an unmarked 13.06 s gap and further calls
including an unmatched B 3.85 s before the opening. Do not join them.

The strict individual-fingerprint test failed. With assignments sought
jointly across contiguous sets before consulting labels, the first eight
calls have a unique match using gap tolerance 2 ms. No wrong-day hit in
147 comparisons of successful eight-call windows. The first twelve link
but coda 13 misses by a 2.3122 ms discrepancy. No 16-call assignment
passes both the original gap and offset-spread gates. At 3 ms there are
48 assignments, only one with a spread within 20 ms. Pulse spacing
separates only 1/24 original windows, the first eight in this example
on one tag only. It fails on the other tag and over the full sequence.

Masking click one **after seeing this failure** gives another way to
check the source split. Using clicks 2–5 only, 1/14 same-day windows
and 0/1,856 wrong-day windows match. Only one and 466, respectively,
have all five-click codas. Two clusters of per-coda median cross-tag
time differences are separated by 3.863 ms edge to edge. They reproduce
both 16-call partitions up to relabelling. A fixed boundary from the
previous 12 calls also classifies these 16, with two errors and two
abstentions on the seven preceding calls. The recordings may share
annotations. The [tag wearers](../../SOURCES.md#s-t18-tag-wearers)
are TBB and Sam. The 16 complementary focal flags support attribution
without independently localizing either emitter.

If these are direct arrivals on the two sources' own tags, the lag at
the later caller's tag minus its local propagation time and both marking
errors is a lower bound on the emission lag. The other path time is
nonnegative. With assumed own delay ≤15 ms and absolute marking error
≤3 ms per click the opening margin is at least 39.4 ms and the later
end-to-start gaps at least 94.29 ms. No inter-tag clock synchronization
enters that bound. Without the assumptions, a relative shift of 61 or
65 ms erases the initial change. For this selected stretch every rigid
shift retaining these pairs and that initial reversal also retains all
seven wins. This uses future intervals, so it is a challenge to the
mechanism. It cannot be used prospectively.

A counterexample on 29 April 2014 shows why two tags matter. The aligned
eight starts in sw119a001_3559 rows 3538–3545 and sw119b001_1690 rows
3632–3639 give ABBB vs AABB. The second pair's roles disagree. These
nonfocal calls have similar onset offsets but a gap discrepancy up to
19.85 ms. This loose match does not meet the strict fingerprint rule.
Removing the date leaves 16/23. No preferred label was substituted.

## A second day with audio

On 2 March 2015, sw061b001_513 rows 69–82 give **AA then BBBBB** in
31.696 s. Each of seven pairs has exact overlapping PCM between two
[S07](../../SOURCES.md#s07-wham-clips) crops. There are 2.41–4.43 s
gaps between their unions. The two channels are from one receiver.
Two pulses in row 69 coincide with louder pulses of row 70 and removing
those disputed marks preserves both onsets. Peaks in the close second
pair are about 12.1 ms apart on both channels. If the local path is no
longer than the remote path and errors are ≤3 ms per mark, at least 6 ms
remain. A 15 ms own-path cap by itself permits a reversal. The later
five leads require remote minus local propagation time below 191.3 ms
in the tightest pair, about 287 m at [1,500 m/s](https://oceanservice.noaa.gov/facts/sound.html).
No distance measurement is available.

Withhold an entire pair at a time and local level plus spectra recover
14/14 coda labels. Train on earlier other clips on the same day and the
same feature family gets 7/14. A loud local train and a quiet second
train can be distinguished here without proving a single stable second
individual. A shallow example in sw061b001_3872 rows 114–125 has two A
leads, three B leads and a return to A. In the last pair, rows 124–125,
A starts at 3966.4483 s and B at 3966.6285 s. In sw061b001_124 row 16 starts
an ABAA reversion. The archive does not give full coverage between calls.

Both main examples occur during descent. The exploratory depth and speed
rule (>10 m, ≥0.9 m/s down) gives 4/4 retained vs 13/20 outside it.
With both example dates removed there are just 2/2 vs 11/15, with no
remaining descent opportunity to check a five-pair lead. A shared dive
remains a plausible common driver. A near-surface case also exists.

## What would change the verdict?

The [archive search](../../experiments/lead-runs/search.md) found no
new qualifying set of encounters. The planned requirements included
three fresh informative dates, 20 covered changes, positive excess
after every date omission, adequate surrogate support and a source
and path audit. Keep the timing examples and retire the specific
forecast. A decisive test would track both whales continuously, blind
the caller assignment to the later order, and predict a deviation from
A's previous interval after B's sound could have arrived. Require the
advance over own pace to survive held-out encounters and shared motion.
