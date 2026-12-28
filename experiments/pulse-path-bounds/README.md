# Do two pulse profiles require different arrival delays?

**No under the stated clock and marking allowances.** On 1 April 2015,
42 series on sw091a/b admit a common delay within each excerpt at 1 ms
error per link. The pulse classes can differ by **-0.922 to +2.234 ms**
(short minus long). All three mixed blocks allow zero. The
[planned](plan.md) requirement for two positive blocks fails.

[#747](../../theories/current/pair-voice.md) shows that pulse spacing
tracks the caller credits on this date. [#3004](../recheck-reciprocal-range/README.md)
found six lags compatible with one path. Here we discard caller credits
from selection and group by later pulses, including links without
exclusive credit if eligible. We ask whether *all* retained first-click
lags can be reconciled at once. No positions or speakers are assigned.
Both a single delay and a class difference are possible. This leaves
the pulse association intact and does not validate a listener label.

## One encounter, not 42 independent tests

Reuse [Assayag, Gero, Paradise and Diamant with DSWP, S19A](../../SOURCES.md#s19a-retagged-deployment).
The [parent scorer](../recheck-reciprocal-range/score.py) finds 247
complete marks of 4 to 41 clicks. Of 88 equal-length pairs matching
every interval within 2 ms, 60 fall within 1.5 s of the modal rounded
clock difference and all are unique. Split before exclusions at changes
of recording pair or gaps over 120 s on either tag. Exclude 12 links
with within-recording overlap. Only overlap and tie reasons are used from
the parent's attribution function. The cut was informed by the published
2.917 and 3.108 ms wearer references. It uses no individual test credits.

For each view take the median within-click pulse interval on clicks
after the first. Require three values in (0,65535), median within 25%
of 3 ms and strictly to one side. Five links lack a usable classification
and one disagrees. There are 20 short and 22 long. Both views of a
physical series count once. Timing still enters matching. Annotation
choices can affect both measures even across clicks.

| Block in time order | Short | Long | Allowed difference in ms |
| --- | ---: | ---: | --- |
| 1 | 6 | 1 | -1.143 to 2.341 |
| 2 | 0 | 6 | unrestricted |
| 3 | 3 | 2 | -2.033 to 2.833 |
| 4 | 0 | 2 | unrestricted |
| 5 | 0 | 6 | unrestricted |
| 6 | 4 | 5 | -0.922 to 2.234 |
| 7 | 7 | 0 | unrestricted |

## What precision would separate the explanations?

Keeping the clock allowance fixed, one delay needs at least **0.538890 ms**
uniform error per lag. Two delays still need **0.493908 ms** because
two long-profile links in block 2 disagree (S19A a lines 2622 and 2626,
header 1). Only the narrow band between those floors admits two delays
while excluding one. Below both, neither fixed model fits.

For example, **post hoc** at 0.5 ms the common difference must be
+0.078 to +1.234 ms. The lower limit comes from lines 2669 and 2665,
the upper from 2673 and 2674. Remove their block 6 and the two floors
coincide at 0.493908 ms. At the planned 1 ms every block omission keeps
zero feasible. Doubling error and clock rate gives -3.256 to +4.267 ms.
Using all pulses gives the same limits as primary with 42 links
(four unassigned, two disagreements). Using the last lag and preceding
pulses gives -0.920 to +2.215 ms on 41 (four and three respectively).
Full [omissions and limiting pairs](output.txt) use a-tag line locators.

## Calculation

Write each b minus a lag in ms as a free block level including clock
origin, plus a common contrast x for short profiles, clock movement and
error bounded by e. Within blocks allow clock differences up to
R = 0.05 times (absolute a-time separation in seconds + 0.002), following
the sensitivity assumptions in #3004. Double both rate and padding in
the doubled run. For short minus long observed difference d, intersect
[d - R - 2e, d + R + 2e]. For a like pair require |d| <= R + 2e.

These pair conditions suffice. After removing x, each reading gives
an interval for its clock level. At each point take the maximum over
all lower endpoints minus the allowed clock distance from there.
The triangle inequality makes that envelope obey the clock bounds.
The pair conditions keep it below every upper endpoint. This fits
the padded inequalities, without claiming the clock was measured.
Removing padding entirely still permits zero (one-delay floor 0.538940).

The one-delay floor is half the largest positive |d| - R. The two-delay
floor is the larger of the like-pair floor and one quarter of the positive
gap between largest d - R and smallest d + R across unlike pairs.
[Independent optimization](check.txt) fits a separate clock variable at
every observation by linear programming. It shares the input extraction.

## Replay and limit

Use Python 3.10+ from the repository root. FILE is the original
dswp-2014-2016-retagged-maor-2025.csv at aab40e2, checked against
SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
Separate data terms unclear. No original rows or waveforms redistributed.

```
python -I experiments/pulse-path-bounds/bounds.py FILE
python -I experiments/pulse-path-bounds/check.py FILE
```

The second command requires NumPy and SciPy and checks 60 panels plus
four synthetic cases. No manual alignment. Same used date across S01
and S19A, no training or held-out test. Pulse class is known only after
the series. Echoes, marking bias, a moving source and source-to-tag
geometry remain open. Seek blind direct-arrival picks and measured clock
error in blocks 2 and 6 before using delay to identify a recipient.
