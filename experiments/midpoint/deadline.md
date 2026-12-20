# Did the sound leave its source before the forecast?

A pulse can arrive on a recorder in the future and already have
been emitted. In the [C1 construction](slip.md#one-exact-construction)
the prediction comes 60.3425 ms before recorded arrival, but
33.4075 ms after emission. This suggested a separate audit. Can
we bound the latest possible emission from **only the earlier
recipient track** and the later primary arrival?

This audit was [specified after seeing the forecasts](../sonar-midpoint-plan.md#a-clock-audit-prompted-by-the-c1-example).
We did not change them, censor difficult returns, choose new
windows or require a particular cue match. The [same S09 data](../../SOURCES.md#s09-whalesonic)
and [measurement limitations](audits.md#calibration) apply. A result
here concerns the clock on the released recordings. It does not
establish that two animals communicated, or even that the recipient
track belongs to one animal.

## A deadline before the next click

Use the [previous motion model](angular-limit.md#model) and the
[earlier three-mark search](prior.md). Denote the forecast time
on the primary clock by I. Let Lᵢ bound the primary direct range
plus half its own excess for a previously matched pulse Bi. Use
raw primary times tᵢ and the companion's matched times. If t₅ is
the measured primary B5 arrival, the previous propagation
calculation, now taken to B5, gives the direct range bound

    s₅ ≥ Lᵢ − H/2 − vH/(c₀−v) − K (t₅−tᵢ+2ε)
    K = u + v(c₀+u)/(c₀−v) = c₀(u+v)/(c₀−v).

This follows from station movement up to u times the true elapsed
reception time, source movement up to v times the maximum elapsed
emission time, and a possible excess H on Bi. No angle is needed.
For the actual B5 emission time e₅,

    c₁ (t₅+ε−e₅) ≥ s₅.

Rearrange and compute the following number from earlier data.

    Dᵢ = I + [Lᵢ − H/2 − vH/(c₀−v) − K(I−tᵢ+2ε) − c₁ε] / (c₁+K)
    I−e₅ ≥ (1+K/c₁)(Dᵢ−t₅).

For a B5 emitted at or after I, the measured arrival cannot be
earlier than Dᵢ. The factor is 1.016730568. We need no sample of
B5 to set Dᵢ. To compare it with an actual outcome, we still
need the primary B5 assignment. A nonpositive difference is
inconclusive. An early emission does **not** invalidate a forecast
whose target is recorded arrival.

[deadline.py](deadline.py) expresses this through the equivalent
B4 range calculation and transports it forward at K metres per
second of recorded time. It repeats the prefix search on the
previously strong B1–3 rows. It verifies the route counts and
all the old phase floors where available. Keep the minimum over
all broad routes of the largest Dᵢ on each. As before, allow
one bad match per route or just one correct isolated candidate
anywhere. No A match, orientation or second direction tree is
needed. Test H = 50 m with the same past spacing bands, then
H = 0 m on the same matches.

[deadlinecount.py](deadlinecount.py) joins the old outcomes.
Count only differences exceeding 1 ns. A lead over 50 ms places
emission before cutoff. A lead greater than I minus the measured
A4 time plus ε places emission before even the earliest possible
A4 reception **at the primary station**. This compares clocks.
It does not tell us when the sound reached an animal.

## Check the inequality

[An independent calculation](deadlinecheck.py) iterates moving
arrival times on 200,000 artificial scenes. Of those, 36,080
emissions were at or after issue. No violation occurred. In a
collinear case with true emission exactly at issue the deadline
is only 0.06436 ms short of the measured arrival. Omitting, in
order, vH/(c₀−v), H/2, 2Kε or c₁ε alone would give a false
exclusion by 0.278, 16.219, 0.034 or 2.886 ms. With issue moved
80 ms later the calculation guarantees 79.935 ms of lead.

## Predictions and arrivals

We first established deadlines for all earlier strong B matches
without reading the target tables. In B there were 388 actual and
318 shifted rows. In C there were 510 actual and 352 shifted rows.
The following are predictions that fall **earlier** than the first
permitted recorded time of a post-issue emission. The denominator
does not require a score. The phrase “B match” refers to the
candidate recipient stream regardless of recorder letter.

| Strong earlier history | Median | Adjusted | Last |
| --- | ---: | ---: | ---: |
| B, 388, H = 50 m | 83 | 82 | 88 |
| C, 510, H = 50 m | 122 | 123 | 123 |
| B, two correct of three | 79 | 77 | 74 |
| C, two correct of three | 113 | 114 | 113 |
| B, direct paths | 90 | 91 | 97 |
| C, direct paths | 133 | 136 | 135 |

All last-gap predictions here are after issue on the **recorder**
clock. The timing concern applies to all three predictors.

### Join to the recorded B5

Among 424 B scores the full search fit 382, and 314 had strong
support. Among 563 C scores those counts were 502 and 418.
The table counts original scores whose assigned emissions must
already have occurred **if** the input matches and bounds hold.
“Before cue” allows the full 3 ms error on the primary cue.
“Win” means smaller error than the median. Keep all outcomes
in the original score regardless of these retrospective flags.

| Set | Tested | Before issue | Before cutoff | Before cue at recorder | Already emitted among wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| B, 50 m | 314 | 72 | 47 | 16 | 28/134 |
| C, 50 m | 418 | 101 | 66 | 26 | 47/178 |
| B, two of three | 314 | 61 | 39 | 16 | 24/134 |
| C, two of three | 418 | 95 | 57 | 25 | 43/178 |
| B, direct | 314 | 79 | 53 | 18 | 31/134 |
| C, direct | 418 | 116 | 73 | 28 | 58/178 |
| B, also separated earlier A and B, 50 m | 147 | 34 | 22 | 3 | 11/61 |
| C, also separated earlier A and B, 50 m | 229 | 48 | 32 | 11 | 23/92 |

[A second calculation](deadlineverify.py) reopened the prefixes
of all 72 and 101 positive rows. It reused the waveform matcher,
recomputed the timing gates in samples and propagated the range
from each earlier pulse straight to the observed B5 with integer
and rational arithmetic. All 173 lower bounds agreed within
0.000001 sample. This checks the arithmetic conditional on the
same detections. It cannot verify which sound belongs to whom.

Using the measured cue timestamp without subtracting its error
would give 16 and 27. With just one correct isolated candidate
at 50 m **or** direct paths, neither set forces any past emission.
A receiver can register the cue after it reaches the animal.
Even the strict before-cue counts cannot by themselves rule out
a response.

Median lower bounds among the 72 and 101 positive rows were
76.15 and 82.88 ms. The largest B example (January 11, offset
6300 s, B4 sample 17872704) arrived 26.08 ms after issue but
its emission must precede it by at least 295.70 ms under these
assumptions. The largest C example (same day, offset 9900 s,
sample 8512652) gives 22.44 and 331.08 ms. At C1 the original
assignment gives 322.46 ms before issue. The alternative
[stationary example](slip.md) gives only 33.41 ms. Its earlier
B links are outside this original matched set.

| Group | B before issue / tested | C before issue / tested |
| --- | ---: | ---: |
| Nov 30 | 0/1 | 2/3 |
| Dec 1 | 0/1 | 0/6 |
| Dec 15 | 7/35 | 1/50 |
| Dec 18–19 | 0/1 | 0/0 |
| Jan 1 | 3/51 | 9/32 |
| Jan 4 | 0/0 | 0/2 |
| Jan 11 | 62/225 | 89/325 |
| Without Jan 11 | **10/89** | **12/93** |

Other groups had zero tests. The 72 and 101 flags span 11 and
nine slices. Sorting by file and B4 time and greedily skipping
any reused primary A or B history mark leaves 47 and 57. Outcomes
can themselves enter later histories. The dates and views are
not independent encounters.

## The shifted checks are a serious warning

On common coverage count once per return and backward shift.
At 50 m B gives 200 flags among 882 strong real checks and 90
among 243 strong displaced checks out of the same 1045 pairs.
C gives 286/1105 and 94/270 out of 1328. Restrict both sides
to those strong on **both** alignments and B yields 40 versus
82 flags on 223 comparisons. C yields 71 versus 86 on 238.
The clock calculation needs a credible matched route. False
alignments readily make it look too late to predict. These are
conditional warnings, not estimated rates of past emissions.

To test behavior on new recordings one needs an independent local
emission clock. The original recorder forecast loses on its own
terms even without this additional concern.
