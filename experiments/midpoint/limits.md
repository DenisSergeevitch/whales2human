# Could another adjustment size work on these very same returns?

[Forecast](../../theories/failed/sonar-midpoint.md) · [Replay](README.md) · [Decisions and changes](../sonar-midpoint-plan.md)

These are post-score inequalities on fixed assignments. They address
the objection that a different strength of adjustment would have won.
They give no confidence limit for a population. They say nothing about
a nonlinear rule, a different clock or a separately chosen multiplier
for each day.

Run `python3 -I experiments/midpoint/bounds.py`. It uses the standard
library and [our residuals](scores.csv). The four sets are H for
[S08](../../SOURCES.md#s08-hawaiian-array), B, C (companion including
Rec-A on December 1) and X (extra exposure) for
[S09](../../SOURCES.md#s09-whalesonic). Their scales are 500 and 100
samples per ms respectively. The two offsets are in samples. The last
column is 20 times the adjustment in samples. Empty returns are
unresolved. The table includes the 15 processing misses separately,
omits pre-cut returns and requires a full issue clock. Rows are sorted
within set and date with no recorder timestamps. Pass the path to a
full replay as an argument to check every row. Add `--emit` to
regenerate the CSV on standard output.

## Scored returns only

Let P be the median of B's three previous intervals, L the latest,
a the time of the A cue from B's anchor, and Y the first accepted
return from the same anchor. Set e = Y − P and d = (2a − P)/20.
Angle brackets mean average within each scored day and then across
days. A positive gain is a reduction in absolute error.

    G(t) = ⟨ |e| − |e − td| ⟩

The proposal fixes t = 1. G is concave. Call its right derivative at
zero h and its left derivative at one k. They average d sign(e) and
d sign(e−d), taking −|d| and +|d| respectively at ties. Therefore

    G(t) ≤ min{ ht, G(1) + k(t−1) }     for t ≥ 0.

If h ≤ 0, no positive t can improve on P. If h > 0 > k, the
intersection gives an upper bound h[G(1)−k]/(h−k). In ms, with
positive upper bounds rounded **up** to the nearest 0.001 ms,

| Set | G(1) | h | k | Gain at any nonnegative t, at most |
| --- | ---: | ---: | ---: | ---: |
| H | −1.746212 | −1.746212 | −1.746212 | 0 |
| B | −2.464787 | −1.914365 | −3.000670 | 0 |
| C | +0.366399 | +0.614164 | −0.607602 | 0.490 |
| X | −0.295726 | +0.571984 | −1.042800 | 0.265 |

The narrow miss on C is a statement about these rows. Forcing t to
vary by recording, changing the origin from P to L or reversing the
sign changes the question. The script prints the last two controls
separately. For the preplanned last-gap control replace e with
Y − L but keep d unchanged. At the specified size the gains over
L on H, B, C and X are −4.903671, −2.842274, −0.554193 and
−0.416512 ms. For any shared nonnegative multiplier on that
same correction the corresponding upper bounds, rounded up, are
0, 0, 0.186 and 0.171 ms. No claim here covers missing or wrongly
assigned returns.

## Grant the missing outcomes every advantage

Now compare P + td with **L**. Weight each decision by
1/(number of days with decisions × decisions on its day). Include
all on-time, full-issue opportunities. Keep missing, uncorroborated,
disputed and truncated follow-up. An arbitrary hypothetical value of Y
on any such row can save at most |L−P−td| by the triangle inequality.
This does not assert that a return occurred. The generous upper bound is

    U(t) = Σ scored w (|Y−L| − |Y−P−td|) + Σ unresolved w |L−P−td|.

Negating the second sum gives the lower bound at a fixed t. To find
the maximum upper bound, each summand has the form
w (c + s |x−td|), s = ±1. Start at zero. Cross every positive
knot t = x/d in order, adding 2ws|d| to the slope there. Combine
coincident knots, treat d = 0 as constant and check the final slope.
The entire calculation uses integers and rational weights up to
printing. It gives the exact supremum for unrestricted replacements.
The physical horizon, joint feasibility of the replacements and a
requirement to predict before each arrival can only tighten the upper
bound. No coefficient is selected for reuse.

| Set | Scored / issued | Range at t = 1, ms | Supremum t ≥ 0 | Supremum t ≤ 0 |
| --- | ---: | ---: | ---: | ---: |
| H | 17/41 | [−13.391, +2.107] | unbounded | unbounded |
| B | 424/523 | [−9.527, −1.259] | −0.087891 | +0.328124 |
| C | 563/687 | [−18.595, −6.707] | −6.216583 | −7.186990 |
| X | 445/552 | [−12.989, −3.934] | −3.757398 | −4.144846 |

Rounded to nearest for display. Hawaii's unbounded result requires
both arbitrary missing values and unlimited scale. Even t = 1 has a
positive upper endpoint. Reversing the shift on B is a real limit
of the argument. At t = −1 alone the upper endpoint is +0.048596 ms.

## How the conclusion can break

The next table shows the **largest possible gain over L**. Each
stress is separate. Leave-one-day-out takes the least favorable
omission for L. Late includes every case already returned during
processing as unresolved. Equal decisions gives dense days more weight.

| Set | Drop a day, fixed | Drop a day, t ≥ 0 | Late included, fixed | Late included, t ≥ 0 | Equal decisions, fixed |
| --- | ---: | ---: | ---: | ---: | ---: |
| B | −0.141 | +1.358 | −0.964 | +0.230 | −6.459 |
| C | −4.271 | −4.252 | −6.539 | −6.042 | −5.995 |
| X | −2.153 | −1.954 | −3.417 | −3.219 | −4.573 |

At t = 1 the worst one-day omission on X leaves −2.153 ms. The
across-size column includes t = 0. A positive upper limit permits an
exception under these assumptions. It does not establish a gain.

Finally allow wrong **scored targets** while keeping all eligibility,
priors and weights fixed. On a scored row subtract its actual gain
over L from |L−P−d|. Sort these weighted increases largest first.
The minimum number needed to bring the favorable t = 1 upper bound
to zero or higher is **1, 2, 2** on B, C, X. With equal weight per
decision it is **22, 29, 16**. This is a breakdown calculation,
not an estimate of how often the detector is wrong.

An independent calculation using the original case files agreed on
the extrema. The offline artificial checks compare the sweep and
target count with enumeration on 125 small examples including ties,
missing outcomes, unequal days and slopes of both signs.

## What if a recorded return time is off by 3 ms?

In the [path checks](prior.md) we allowed 3 ms of pick error.
The small apparent gain on C is only 0.37 ms. A comparison of
these two numbers misses an important cancellation. Moving the
target can change both forecasts' errors by **exactly the same
amount**. The paired gain then stays fixed.

We [asked after scoring](../sonar-midpoint-plan.md#could-imprecise-target-times-change-the-interpretation)
how far each assigned **target** could move, with the forecasts
as issued, their inputs, membership and weights fixed. Each
scored Y can independently take any real value within r of its
assigned time. We need no assumption that errors are statistically
independent. This is a worst case, with no probability attached.
It says nothing about changing earlier picks, rerunning the
detector or mistaking one pulse for another.

Run `python3 -I -S experiments/midpoint/bounds.py --timing`.
For two fixed predictions C and F orient the time axis from C
toward F. Let u be the oriented distance of Y from C and w the
distance between the forecasts. The saving |Y−C| − |Y−F| equals
2 × min(w, max(0,u)) − w. For example, given predictions at
500 and 510 ms, the second saves exactly 10 ms for any return
after 510 ms. A return at 505 ms would give a tie. To find the largest
or smallest saving, move u by +r or −r. The slope is zero except
between the two endpoints, where it is +2 or −2. Sweep the
radii at which each endpoint is crossed and interpolate the
weighted sum on each straight segment. The script checks the
3 ms extrema again by direct endpoint comparison.

**Ranges of gains on scored returns**, in ms for r = 3 ms,
rounded to nearest. A positive number favors the first forecast.

| Set | P+d over P | P+d over L | L+d over L |
| --- | ---: | ---: | ---: |
| H | [−1.746, −1.472] | [−13.641, −12.103] | [−5.592, −2.995] |
| B | [−2.735, −2.199] | [−8.227, −6.121] | [−3.178, −2.545] |
| C | [−0.076, +0.548] | [−19.547, −17.472] | [−0.966, −0.190] |
| X | [−0.633, +0.061] | [−11.703, −10.609] | [−0.800, −0.082] |

On C the contrast with P can reach +0.5 at a radius of 2.04515 ms
or fall to zero at 2.52443 ms. X can reach zero at 2.46375 ms.
An alternative calculation with the original forecast columns,
integer bisection and interpolation reproduced all 16 comparisons
including the next paragraph. As a check after seeing the extrema,
restricting scored Y to sample ticks after issue through 1.5P and
within the file gave **the same endpoints at 3 ms**. The crossing
radii are for continuous displacements only. There is no evidence
that the assignments actually had such coordinated errors.

**The last gap still wins** on all four scored sets throughout
this target-only stress. With issued but unresolved targets also
granted their most favorable outcomes, the largest possible gain
of P+d over L at r = 3 ms becomes +2.731 ms on H and −0.487,
−6.012 and −3.532 ms on B, C and X. Even this expanded uncertainty
cannot reverse the Norwegian ranking at the original size. This
last calculation keeps the size fixed. The earlier all-size result
used the original measured targets.

## What if the same peak also supplies a previous gap?

A future return in one row can be a predictor in the next. We
[extended the check after seeing the scores](../sonar-midpoint-plan.md#do-the-earlier-timestamps-matter-for-the-last-gap-comparison)
to all the times in a scored row. Move each timestamp by at most
3 ms, then recompute **both** forecasts and the target. Keep peak
identities and all scored rows. This tests P+d against L at the
original multiplier. Use the four pressure case tables from the
[replay](README.md#reproduce). The second command also re-extracts
29 [S09](../../SOURCES.md#s09-whalesonic) windows to check the
constructed change against the full list of competing marks.

```sh
python3 -I -S experiments/midpoint/picktime.py "$D/out"
"$PYTHON" -Es experiments/midpoint/picktime.py "$D/out" --s09 "$D/S09"
```

**Gain over the last gap in ms**. First calculate the best
possible gain for each row separately, even if another row would
need the same peak at a different time. Ignore timing gates in
this calculation. The maximum on this enlarged set puts a ceiling
on any pattern of shared changes preserving the rows. The first
two columns weight day groups equally, the last gives each scored
return equal weight. Round to nearest for display.

| Set | Measured | Ceiling at 3 ms | Ceiling at 3 ms, pooled |
| --- | ---: | ---: | ---: |
| H | −13.606918 | −0.373882 | −0.373882 |
| B | −7.162856 | +4.461344 | −1.652152 |
| C | −18.400628 | −6.657569 | −0.964302 |
| X | −11.149304 | −0.619432 | −0.916910 |

**Only B with equal day weights permits a reversal.** Even relaxing
the sharing constraint cannot give a tie there until the radius
exceeds 1.946196 ms. Bisection with rational comparisons places
the first relaxed tie at or below 1.946197 ms. A shared solution
may require more. These limits exclude changing which peaks and
cases enter the score. They do not cover a different detector.

### A reversal using one change per peak

The B example in the last column below keeps a single timestamp
for every use of every mark, including when two trains exchange
roles. It deliberately uses the outcomes to give the correction
an advantage. It cannot be used as a forecast.

| B day group | Scored | Original gain | Separate ceilings averaged | Shared changes |
| --- | ---: | ---: | ---: | ---: |
| Nov 30 | 1 | +2.364 | +14.664 | +14.664 |
| Dec 1 | 1 | −8.385 | +5.177 | −7.485 |
| Dec 15 | 36 | −12.990 | −2.970 | −4.925 |
| Dec 18–19 | 2 | +4.276 | +15.199 | +13.774 |
| Jan 1 | 57 | −15.107 | −4.036 | −6.148 |
| Jan 11 | 327 | −13.135 | −1.265 | −5.585 |
| **Mean over groups** | **424** | **−7.163** | **+4.461** | **+0.716** |

Each group with at least ten returns still favors L **even at its
separate ceiling**. Together those three groups contain 420/424
returns. The shared example loses 5.470 ms when pooled. At equal
day weights it loses 2.074 ms without November 30 and 1.896 ms
without December 18–19. It fails the stability requirement too.

[Construction](picktime.py). Start with the 1,765 distinct marks
in the 424 scored pairs of histories and their returns. Visit
each once in time order per file. Try −3, +3, −2, +2, −1 and
+1 ms on the sample grid. Keep the first best strict improvement
over staying put on all rows using that mark together. Preserve
order, the time limits of the two stable histories, the lag-range
and phase filters, and a return after issue through the horizon.
The first attempt moved 1,150 marks for +1.16346 ms. Two and
five passes gave +1.53693 and +1.55002 ms before checking rivals.

The first attempt **failed** a full check. Holding each mark's
acoustic features fixed, we ran [selection](predict.py) again on
all 29,489 extracted marks. Eight windows lost three entries and
gained 16 in total, counting a change of assignment or status as
a removal and addition. Restore the times of changed marks
participating in any difference, then check again. This undid
102 changes. The remaining 1,048 preserve the two histories,
target identity where available, status and coverage at issue
of **all 544 original opportunities**, with no additions.
The construction changes the times supplied after feature
extraction. No claim is made that the sound pressure could be
changed to realize these errors or that such errors occurred.

### How to check the ceiling

Use absolute times b₁,…,b₄, A and Y for the four B marks,
A's cue and B's return. Write P for the median of the three
successive B gaps. Forecast times are G = 2b₄ − b₃ for the
last gap and F = 0.90b₄ + 0.95P + 0.10A for the correction.
The gain equals the larger of

    s(Y − G) − |Y − F|     for s = −1, +1.

At fixed s it never hurts to move Y and b₃ by sr and b₄ by
−sr, where r is the radius. A change of t to Y adds |t| to the
linear term in that direction and costs at most |t| in the
absolute error. A change of t to b₃ or b₄ moves the median
by at most |t| because each gap changes by at most that much.
The linear term gains |t| or 2|t| respectively while F can move
by at most 0.95|t| or 1.85|t|. The argument holds across changes
of the median and ties.

Now minimize the distance of Y to the attainable interval of F.
P is nonincreasing in b₁. For either endpoint of b₁ the first
two gaps move in opposite directions as b₂ varies. Their median
with the fixed third gap is that third gap clipped between them.
Its extrema occur at the two endpoints of b₂ or where the first
two gaps coincide. The admissible box is connected and F is
continuous, so every intermediate value is reached. Include
both endpoints of A, project Y onto this interval, then take the
better sign. [The calculation](picktime.py) keeps half-sample
periods and uses fortieths of a sample before averaging.

A separate implementation used six possible gap orders and two
signs, with a linear program for each feasible branch. An exact
separating inequality ruled out 5,589 of 8,694 orders. The
6,210 remaining programs each had matching rational upper and
lower certificates. Their maxima agreed exactly with all 1,449
individual ceilings. This checks arithmetic on the same data.

### Can the correction beat both clocks at once?

The first shared construction made P+d slightly **worse** in
absolute terms, from 34.175 to 34.399 ms. L worsened more, from
27.012 to 35.115 ms. Repeating P still beat P+d by 1.685 ms.
We then checked P directly. The separate 3 ms ceilings for gains
over P are +1.196729, +2.853592, +2.041121 and +1.970059 ms
for H, B, C and X. These are **separate maxima**. The negative
limits against L already exclude simultaneous wins on H, C and X.

The B case from December 1 contributes a whole sixth of the
score. [Using the known times](../sonar-midpoint-plan.md#do-the-earlier-timestamps-matter-for-the-last-gap-comparison)
we specified one alternative to the first construction. Change
only that row's displacements to (0, +3, +1, −3) ms on B₁…B₄,
(0, 0, 0, −3) on A₁…A₄ and +3 on the return. The last two B
gaps then become 673.86 and 673.82 ms, and the return is at
680.67 ms. The correction changes the P prediction to 682.443 ms
if the relative cue offset is 422.76 ms. All 544 assignments and
statuses survive, now with 1,050 moved marks. The program checks
both versions against all competing marks in the same invocation.

| B, equal day weights | P | P+d | L | Gain over P | Gain over L |
| --- | ---: | ---: | ---: | ---: | ---: |
| Measured | 31.711 | 34.175 | 27.012 | −2.465 | −7.163 |
| First shared example | 32.714 | 34.399 | 35.115 | −1.685 | +0.716 |
| Change December 1 only in that example | 31.824 | 31.422 | 34.231 | +0.402 | +2.809 |

Thus a joint reversal on B **is possible**. The constructed
0.402 ms gain still misses 0.5 ms and becomes a 0.525 ms loss
without December 1. Pool the 424 returns and the same construction
loses 0.431 ms to P and 5.441 ms to L. This is one example, with
no claim of optimality. It gives no evidence of a biological effect.

To check the ceiling against P, orient all absolute times by the
residual sign s as above. Maximize the oriented return and minimize
the oriented b₄. Decreasing b₄ reduces the median or leaves it fixed.
The uncorrected forecast changes by at least as much as F in that
direction. At fixed b₄ choose the smallest possible oriented median.
Each unit of decrease helps the signed term by one and can cost
at most 0.95 in the absolute error. The median is the minimum of
three pairwise maxima. For disjoint gaps the individual minima
can coincide. For adjacent gaps minimize their maximum by making
the span as short as possible, then taking their shared mark as
close as allowed to the midpoint. This gives the largest of the
two individual minimum gaps and half the minimum span. Project
the return onto the remaining interval of F over A. Another 6,210
linear programs checked these 1,449 maxima exactly.
