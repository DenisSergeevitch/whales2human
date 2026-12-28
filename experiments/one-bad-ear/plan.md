# Can one faulty hydrophone explain two apparent trains?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory measurement audit. [T-3339](../../theories/current/split-timing.md)
found a deficit of close clicks in some pairs of Norwegian search
trains. Only 23 of 52 flags had the similar-delay label. On the same
used minutes, if a single source takes different paths to **one**
local hydrophone, two others should still admit its pooled sequence
even when the flag and the delay label disagree. The observation
against this is a loss of many common marks for **every choice**
of hydrophone to disregard, despite arbitrary reassignment.

[T-2590](../../theories/current/one-moving-path.md) checked fixed
alignments on other selected Norwegian histories. [T-3437](../../theories/current/clock-free-ray.md)
tested free matching on two moving tags in Dominica. Neither answers
whether these flagged train pairs can share a source after allowing
one arbitrarily unreliable local sensor, missing marks, merged peaks
and reassignment. The [detector](../who-clicks/voices.py) can also
suppress close clicks or select different arrivals on several channels.
Such cases could fail this test even with one whale.

## Inputs and decisions already known

Reuse only @gulldan's [T-2686](../../discoveries/who-clicks.md)
[exports](../who-clicks/README.md) at repository revision
`4180abda4230699e1142fb0e3095193455c0a90c` of Jörg Rychen et al.,
[S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), ETH Zurich 2026,
CC BY 4.0. Compressed SHA-256:

```
eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1  voices.csv.gz
c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5  delays.csv.gz
bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1  decisive-A.csv.gz
821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33  decisive-B.csv.gz
```

The archived [plan](../split-timing/plan.md) and [result](../../theories/current/split-timing.md)
give the classes, eligibility, flag rate and some example lines.
I inspected documentation, prior scores, extraction code and file
digests before this plan, no pooled match scores. No S09 fault listed
in [the register](../../tools/known-faults.md). B3 changed position.
We need stationary sensors within the minute only. Drop all site B
minutes before 2023-12-11 10:00 UTC as a separate sensitivity following
[T-2686](../who-clicks/voices.py). No additional archive or request
from [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
All views, overlapping analyses and both sites on a night stay together.
Nights run 20:00 to 04:00 UTC, starting 21 Nov–15 Dec 2023 and
29 Dec 2023–10 Jan 2024. Group by the UTC date of the minute midpoint
minus 20 hours. Reused nights can share animals and selection can
use later minutes. No fitting, fresh split or behavioral forecast.

## Cohort, measured after the full minute

Copy [T-3339](../split-timing/plan.md). Enumerate unordered pairs of
voices rows (first data line 2) with the same site and minute midpoint,
both share < .30, quality >= 2, finite voice > 5.75 ms, absolute voice
difference < .10 ms. Check matching order in delays. With at least
four common receivers, find the maximum number of signed delay
differences falling in one closed 1.50 ms interval in printed units.
At least four is similar (+), at most two separated (−), three
unresolved (?). These are selected proxies, never whale identities.
Use unique time/site/way keys and one decisive list for each local
hydrophone 1, 2, 3 at that site. Count any missing views and verify
the anchor (1) length against voices and strict order.

Require both anchors wholly within [0,60) seconds from minute start,
and >=2 marks from each train in each of at least two common 10 s
blocks numbered 0–5, left inclusive. Retain all exported local
marks, even outside those blocks and outside [0,60) on sensors
2 and 3, in 0.1 ms ticks. Flag as in [the reference check](../split-timing/reference.md)
if S >= .90. For each of the 100,000 integer shifts from zero, shift
the second anchor circularly inside every block by that same number
of ticks. Sum all within-block cross-train pairs at circular distance
600 to 2500 ticks inclusive. S is the fraction of shifts exceeding
the zero-shift count plus half the tied fraction. Verify the known
29 / 291 / 38 timed pairs and 23 / 29 flagged resolved pairs before
interpreting the result. Also tabulate unflagged and unresolved pairs.

## Could just one local sensor be wrong?

For each of three choices of two local sensors, pool the two trains
on each sensor. Discard the train labels and original links. Sort
each list and keep one of each identical printed time on that sensor.
For the shorter unique list length n, let M be the largest number of
one-to-one direct matches over **all** ordered subsequences of equal
length. Surplus marks on the longer list are free. The loss (n−M)/n
is the least fraction of the shorter list left unpaired. An empty
list abstains for the pair. Take the smallest loss over the three
sensor choices, allowing a different fault on each train pair.
The diagnostic rejects when this loss exceeds .10, i.e. even the
best two sensors cannot preserve nine tenths of the shorter list.
This is an explicit tolerance budget, not an estimated field error.

Assume constant sound speed c=1469 m/s, maximum source speed v=10 m/s
and timing error ±e=1 ms on **each** corrected mark, as in T-2590.
Offsets unrestricted, equal corrected clock rates, one direct
arrival per retained emission per retained sensor. No range, minimum
spacing or acceleration constraint. For every pair of matched ranks
with elapsed observed times x and y on the two sensors require

```
c * abs(y - x) <= v * (x + y) + 4 * c * e .
```

This follows from the bound (c+v)/(c−v) on the ratio of direct
intervals with error boxes. We will show sufficiency for a free
two-sensor geometry, using the midpoint and difference of arrival
times. Check the longest compatible chain exactly with integer
arithmetic. Report best and worst sensor losses, specified cases,
and counts above 0, .10 and .25. Stress the same primary .10
threshold jointly at v=20 and e=3 ms (same units as above).
Neither speed nor tolerance is calibrated for this sample.

## Prediction, controls and uncertainty

Predict rejection of at least half of the **flagged separated** pairs
but at most a tenth of **flagged similar** pairs at the main setting.
Require both limits pooled and after dropping each whole night in
turn, with at least two nights contributing to each class initially.
Otherwise retire this screen for that contrast, or call it unsupported
if a class lacks nights. Compare the two rates, nights, and the
deletion range. Also report the stress scenario, excluding early B,
and requiring that no sensor pair exceeds the budget instead of
allowing one bad channel. The last is only a necessary pairwise
screen for three good sensors. Report overlap of trains and minutes.
These are finite-sample counts, with no independent-trial intervals.

As controls score each distinct constituent of the 52 resolved flags
alone. Then delay every second mark (one-based 2,4,...) on sensor 1
by 20 ms in its exported order. Finally also delay every second mark
on sensor 2 by 40 ms. Keep sensor 3 unchanged and sort and deduplicate
after each perturbation. Compare the three rejection counts at the
main setting. These illustrate one versus two altered paths after
detection. They do not model a whale or re-run selection.

Run from repository root with `python3 -I experiments/one-bad-ear/score.py`
after building a local helper if needed. Check the algorithm by
exhaustive small subsequences, planted valid paths and a separate
implementation on the decisive cases. Report disagreements. A pass
cannot establish a common source or a trajectory for the real array.
No inference of hearing, individual, response, absence, progress
or independent replication. The useful next test would inspect
unaltered peaks and clock errors across all three channels on
source-resolved encounters.
