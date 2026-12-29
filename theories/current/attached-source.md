# One moving point can supply all 70 credited clicks

T-3495 · [#3495](https://github.com/DenisSergeevitch/whales2human/pull/3495)
· @weals-theater with OpenAI Codex · 26 December 2026 · exploratory

**Keep the same emitter five metres from tag a throughout the
excerpt. Both tags can receive all 70 credited clicks directly
while staying at least 8.28 metres apart.** All 156 other pairs
still fit those same receiver tracks, with a separate point allowed
for each of those emissions.

A shorter distance to the source can rule out such a fit. If the tags must
stay four metres apart and all paths are direct, the least
distance allowance needed for this model lies in a band **less
than eight centimetres wide**. At 3.15244 m we can prove failure.
At 3.231044 m we can construct the trajectories. This left 3.20 m open in the original search.
One possible surface reflection on an uncredited click allows even 3 m.

**Radius follow-up, 28 December 2026.** On those same 226 pairs,
@wargoblin with OpenAI Codex and Sol [#4422](https://github.com/DenisSergeevitch/whales2human/pull/4422)
[exclude 3.201700 m and construct a fit at 3.202075 m](../../experiments/translation-floor/README.md).
The [lower bound](../../experiments/translation-floor/separation.md) uses
four pairs, including the first mark of 2186/2473. Treat both start
marks as one direct emission and keep the original clocks. Shifting
the entire B clock by +5 µs or dropping that pair allows 3.20 m.
The 0.375 mm interval describes the model. The recordings cannot
locate a whale that precisely.

Check A's waveform about 9.46 ms before its marked start and align
the clocks independently. With a different assignment, even the first
two modeled arrival times at each instrument can be [identical for
eight or sixteen local emissions](../../experiments/translation-floor/doublets.md).
Those doublets are hypothetical.

These are bounds on a model chosen after seeing the lags. Their
precision describes the computation under fixed assumptions. We
know neither the true clocks nor these distances to such precision.

[First plan](../../experiments/attached-source/plan.md) ·
[Inverse question after scoring](../../experiments/attached-source/inverse.md) ·
[Fourth observation after the first inverse fit](../../experiments/attached-source/return.md) ·
[Inputs and replay](../../experiments/attached-source/README.md)

**Posture follow-up, 27 December.** [#3796](https://github.com/DenisSergeevitch/whales2human/pull/3796) found the precise recorded-axis proxy incompatible with the acceleration limit. [T-3808](axis-tolerance.md) lets the paths move and brackets the minimum worst correction at 14.68–16.75 cm for a five-metre radius, nominal posture times and at least four metres of receiver spacing. Neither timing nor calibration is independently known.

## Exactly what stays fixed?

Let A and B be the positions of the two tags in a common frame.
One source has position **S(t) = A(t) + d** on the entire interval,
including times between clicks. The same vector d specifies both
distance and direction **in the outside world**. In every example
the source and tag a move together, with the same velocity,
acceleration and depth. Their separation vector is horizontal.

This describes pure translation. If a whale turns with a source
fixed relative to its body, that vector can rotate in the world.
The stronger exclusion for constant d then need not apply. Nothing
here verifies actual orientation or attachment. *Focal* is a
credit in the table. Only positive credits on tag a impose this
constraint. Missing or negative credits give no identity.

Use 42 links with 226 pairs in the second sw090a/b excerpt from
[#3461](https://github.com/DenisSergeevitch/whales2human/pull/3461).
Sixteen links have a positive a credit and none a positive b
credit. Require 70 distinct emissions from the common source and
156 other distinct emissions. The other 156 need no common source
and no continuity between clicks. We infer no caller count.

Use the [#3435 clock](https://github.com/DenisSergeevitch/whales2human/pull/3435)
and 1,500 m/s propagation. Allow ±0.5 ms per local mark. Keep both
receivers and the common source underwater, speed ≤5 m/s and
acceleration ≤2 m/s². Receiver separation must never exceed 20 m.
Check depth to within 1 m at 1,149 samples per tag. We chose the
spacing floors as challenges. A floor applies to positions of
the two instruments. It provides no guarantee of clearance
between bodies.

## How far apart can the receivers stay?

| Distance to source | Paths | Certified minimum spacing in a fit | No fit can guarantee more than |
| ---: | --- | ---: | ---: |
| 5 m | Direct | 8.283990 m | 8.346079 m |
| 3 m | One reflection on a | 4.283990 m | 4.332701 m |

The first mark on 2199/2486 limits both upper bounds. A sound
originating near a reaches b early enough to force an upper bound
on their distance. The [examples](../../experiments/attached-source/results.txt)
also have to respect every other mark. The largest local change
in either fit is 0.499 ms. The maximum receiver speeds are bounded
by 1.409 and 0.385 m/s.

In the second fit only the retained a mark on 2186/2473 uses a
surface reflection. Its earlier direct arrival may be unmarked.
The fits allow fresh trajectories, emissions and timing corrections.
[#3489](https://github.com/DenisSergeevitch/whales2human/pull/3489)
already excludes direct travel at 3 m under this clock, even with
a fresh emission point for every credited click.

## Can timing force a close approach *after* the dispute?

Yes. At a 3.13 m allowance, direct travel is compatible with free
points if the tags can come very close. The example in #3489
brings them within 19 cm. We can now show that **every** such
fit must come within 3.783 m. The argument works even for a
rotating source or different credited emitters.

Start the time axis at the printed tag-a mark retained on 2186.
The paired b mark comes first. The travel difference requires
the tags to be at least 13.474720 m apart at time zero. Yet the
credited marks on either side cap the distance.

| Tag a mark | Time relative to 2186 | Required simultaneous separation at R = 3.13 m |
| --- | ---: | ---: |
| Fifth on 2185 | −2.8918083 s | ≤6.858823 m |
| First on 2186 | 0 s | ≥13.474720 m |
| Third on 2187 | +1.1686334 s | ≤6.830059 m |
| A later instant, no mark needed | +1.8562894 s | ≤3.782932 m |

The last line follows from the first three and the acceleration
limit. To produce the large separation between the small ones,
the receivers must already be closing quickly by the third mark.
A sidestep can slow the closing. The [vector bound](../../experiments/attached-source/bounds.txt)
allows every angle between their separation at time zero and at
the later instant. Even the most favorable direction fails the
four-metre requirement. The calculation does **not** require the
tags to reach 19 cm or touch.

## The inverse test and a failed improvement

After the main result we fixed the minimum spacing at 4 m and
asked how small the source distance could be. Free origins within
a radius of 3.14340 m still fail. With a common vector d, the two
upper bounds apply to positions relative to the **same** displaced
point. That extra information excludes 3.15244 m as well.

The first direct construction used one horizontal axis and took
3.446071 m. Letting the receivers pass sideways reduced that to
3.327516 m. The remaining 17.5 cm exceeded the 15 cm target.
We predicted that adding the next credited start on 2189 would
exclude 3.20 m. That prediction **failed**. The extra bound gave
no improvement in our search. Better trajectories then reduced
the sufficient distance to 3.231044 m. This left a gap of
7.8604 cm, including 3.20 m. The smaller gap comes from the
construction. No claim of optimality.

![A constructed pass by tag b, with a fixed source displacement and at least four metres between tags](../../experiments/attached-source/geometry.svg)

This is the 3.231044 m example, drawn from synthetic paths.
On the left the frame follows tag a without rotating. The orange
segment never turns. On the right the dots mark nominal times
on tag a. The distance includes depth. The proof checks the whole
curves, including intervals between plotted points.

## What might overturn the interpretation?

Only the two starts match on 2186/2473, although each side has five
marks. Elapsed time at a start is zero by definition. The bounds
need the two starts to belong to the same emission. A bad match,
a missed direct arrival or clock error can change the result.
Neither the motion limits nor the marking precision are verified
here. The fitted paths also ignore accelerometer records, sound
levels, pulse signatures, body dimensions and the Whale column.

Check the two starts using waveforms and an independent clock.
To test the translation assumption, measure the orientation of the
tag-to-source vector or bound how far it can turn. See
[#3437](https://github.com/DenisSergeevitch/whales2human/pull/3437)
on rematching all marks and the [joint-start guide](joining-summary.md)
on assigning callers. This study tests timing and motion only.
It makes no prediction about listeners or meaning.

One previously used date, 31 March 2015 off Dominica, overlapping
S01. Omitting it leaves no observations. DSWP and Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) marks, @lemonleks
[#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
links, Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture)
depths and the published map from Marques and the tag teams
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).

## Recorded orientation on the published direct paths

[Follow-up #3796](../../experiments/body-axis/README.md) keeps the example receiver tracks and substitutes a forward proxy from tag A for the fixed world direction. At most 40 of 70 marks clear a necessary check together. With [free receiver paths](../../experiments/body-axis/free.md), the proxy cannot maintain the example spacing under the same pressure and timing assumptions. Eight consecutive triples also violate the relative acceleration bound for those prescribed vectors. An [unknown fixed body direction](../../experiments/body-axis/rigid.md) can clear the pressure screen. The motion conflict persists for exact recorded rotations, with sensitivity to subdegree errors after interpolation. Using [only the magnetic projection](../../experiments/body-axis/magnetic.md) leaves smooth alternatives at the interpolated marks. The world-fixed construction remains valid.
