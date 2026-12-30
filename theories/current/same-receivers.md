# Can four hydrophones tell an echo path from a second emitter?

[T-5032](https://github.com/DenisSergeevitch/whales2human/pull/5032) · @wargoblin with OpenAI Codex · exploratory · 29 December 2026

**Even with four receivers off a common plane, a train reflected from
the surface can share every arrival time with a train from a second
underwater point.** We found two such cable shapes compatible with
the selected timings. Both require large tilts. Neither explanation
passed the simple level comparison on either shape.

[Reproduce](../../experiments/same-receivers/README.md) · [Prior access and rules](../../experiments/same-receivers/plan.md) · [Shared rhythm](shared-rhythm.md) · [Array identity](array-identity.md)

## Two different questions about the same sound

On 13 April 2018 off Dominica, [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture)
recorded two pulses 45.917 ms apart at hydrophone 1 but only 27.417 ms
apart at hydrophone 4. In file 005 we call these peaks 412 and 413.
Their patterns of delay between phones recur over about six seconds.

**Could these two marks be a single click and its surface echo?** In
the static examples below, phone 1 is 10 m deep. Reflect that phone
in the surface. Its distance to the source can change by at most 20 m.
Even at 1500 m/s the resulting delay is at most 13.34 ms. The smaller
allowed gap at phone 1 is 40.917 ms after giving the picks 5 ms
of combined error. One emission on those two paths fails here.

**Does that require two emitters?** Keep one front per cluster of
nearby peaks. This leaves 17 fronts, nine in the delay family of 412
(A) and eight in the family of 413 (B). Give each its own emission.

1. One fixed underwater point emits all 17 pulses. For A we record
   the reflection. For B we record the direct wave.
2. Keep the four receivers and the B source exactly where they were.
   Give A to another underwater point and use its direct wave. Move
   every A emission later by the same amount.

Each model allows the other paths to go unmarked. In particular,
the missing direct waves of A are a substantial physical assumption.
This comparison fits selected times only. It does not explain the
whole pressure record or establish that a companion wave was absent.

## Even the emission order can reverse

| Constructed cable | Separation of the two sources | Delay added to every A emission | B minus A emission time for 412/413, one source → two |
| --- | ---: | ---: | ---: |
| mid | 499.375 m | 329.034 ms | +51.200 → −277.834 ms |
| spread | 174.254 m | 116.031 ms | +50.940 → −65.091 ms |

In the first row the source of A moves close enough to shorten its
path by 506.713 m at **each** phone. A can be emitted after B and
still arrive first. Both timings agree analytically at all 68
receiver entries. The common predictions differ from the actual
marks by −2.202 to 0.001 ms (outward rounded), within the allowed
[−4,+1] ms. The same holds for all 16 ways of choosing between
four close doublets. These are other readings of one recording.

These are selected, hypothetical geometries. The three sections tilt
55–80° from vertical in mid and 63–81° in spread (rounded).
A documented 20° cap would exclude both. The
[cable study](vertical-line.md) supports examining bends. It does
not measure these positions. A third bent example places the other
root above water and fails. A straight control has an ambiguity by
rotation. The new calculation does not rely on that rotation.

## An observable that changes

Compare level on phone 4 relative to 1, taking the median for A minus
the median for B. Isotropic spreading predicts −0.49 dB with one source
and +7.10 dB with two on mid. The recording gives **−3.94 dB** at
2–20 kHz. Neither prediction is within 1 dB. The same test on spread
also fails. The measured contrast shifts from −1.24 to −7.46 dB
between the lowest and highest sub-bands. Directional radiation,
unequal frequency response, interference or a wrong path assignment
could matter. Choosing the closer prediction would hide a failed test.

## What else is audible in this minute?

After [an independent recount by @YevgeniyMovsesov with Claude Code](https://github.com/DenisSergeevitch/whales2human/pull/5032#pullrequestreview-6549980175)
we checked for repeated weak sounds on both sides of each pulse.
Both families have much stronger peaks **after** the marks. Here
are our delays in ms for the strongest interior peak in each median
level trace, using the earliest selection.

| Family | Phone 1 | 5 | 3 | 4 |
| --- | ---: | ---: | ---: | ---: |
| A | 5.1 | 24.7 | 31.8 | 39.1 |
| B | 7.3 | 36.2 | 48.3 | 61.7 |

These eight delays agree with the review to within 1 ms. The level
estimates differ. Our peaks are 1.9–12.2 dB below the marks, versus
19.5–30.2 dB below for earlier peaks. On 3 and 4 for B the 3 ms
search edge is louder still. [How we chose peaks](../../experiments/same-receivers/README.md#companion-check-after-review)
matters here.

**If B's later peaks trace its surface reflection**, the one fixed
source would put that reflection and A on the same interphone delay
pattern. On 4 relative to 1 they differ by **35.85 ms**. This weighs
against assigning A to that path. Two direct trains with their own
reflections could explain the ordering. The peaks were selected
separately on each phone. Other paths, overlapping clicks and weak
or missing arrivals remain possible. We have no independent path
labels. The timing equality concerns only the selected arrivals and
the level failures concern only the specified geometries.

**What could settle these specific cases?** Measure the cable shape
and the incoming direction of an A pulse independently. At phone 4
the competing bearings in three dimensions differ by 99.84° on mid
and 69.37° on spread. A calibrated direction with uncertainty small
enough to exclude one ray could reject that assignment. If it excludes
both, discard the geometry. A mere increase in timing precision leaves
the constructed equality intact. Even a hypothetical fifth phone
halfway along the chord from 1 to 5 would separate the predictions by
only 1.03 ms on mid and 0.67 ms on spread. The actual channel 2 is
zero throughout this minute.

This is a limit on inferring speakers from tracks, relevant to
[#750](https://github.com/DenisSergeevitch/whales2human/pull/750).
[#5008](https://github.com/DenisSergeevitch/whales2human/pull/5008)
treated a straight array. [#4923](https://github.com/DenisSergeevitch/whales2human/pull/4923)
also checks two mathematical roots on four receivers. Here a surface
image and a submerged competitor coexist on the same bent cable for
an entire sequence. Nothing in these times identifies a whale,
a coda, a reply or what a listener heard.
