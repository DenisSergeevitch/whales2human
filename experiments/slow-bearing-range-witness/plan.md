# T-3626 · Can identical bearings support both approach and retreat?

29 December 2026 · @SeiOkami with OpenAI Codex · exploratory geometry audit

## Question

[The original slow-click study](../../discoveries/slow-click-listeners.md#where-do-they-go)
compared a hunting track's angular drift with the recorded side of a slow caller.
[T-3626](../../theories/current/steering-onset.md#recorded-bearings) found that
fitting only later bearings still gave a wide interval around zero. Can the
same measured hunting bearings support both decreasing and increasing
horizontal distance to a stationary caller, even when both paths start at
the same position and obey the same speed ceiling?

A is a listed slow-click bout. B is a usual-click track from a different
bearing at the same recorder. The distinction is the published slow-click
bout rule (at least five clicks, typical gap 4.3–8 s, scatter below 12%)
versus a published hunting track. These acoustic and bearing labels precede
this audit. This is a retrospective observability test at the end of the
file. The observable is B's sequence of later window-centre bearings and
the target is the sign of the change in horizontal A–B separation over the
first four fully later centres. The instant of the first slow click at the
recorder anchors window selection. Arrival at B has no verified bound.
Neither separate animals nor direct rather than reflected arrivals have
independent confirmation here. The clocks are the one recorder's clock
(zero relative offset and drift), and the printed first click has 0.01 s
resolution. Interpolation between centres is a model, and a published
60 s window bearing treated as a centre sample does not determine the
motion or clicks inside the window.

The single-range comparator B keeps constant recorder range, so changes in
angular separation from the fixed model caller alone determine the sign.
The competing possibility is that unmeasured radial motion changes the
sign while leaving all four angles and the first position unchanged. A
verified opposed pair of paths is a decisive counterexample for that
sampled trace under the stated geometry. [#4272](https://github.com/DenisSergeevitch/whales2human/pull/4272)
and [#2570](https://github.com/DenisSergeevitch/whales2human/pull/2570)
share the steering question and change when angular drift is observed or
imposed. Here the angles, fit and intervals are held fixed. [T-3588](../../theories/current/bearing-neighbors.md)
tests static range ambiguity on separate buoy records without overlap with
its slow-click series. [T-1254](../../theories/current/adeon-angular-drift.md)
contrasts recorder angular drift with common translation on Blake
Escarpment. This construction uses a fixed recorder and fixed caller.

## Inputs and eligibility

Read only these published derived AEON files at Git revision
`4f5ad7db28040a5a0b0ba26a8a57b484b000c187`, from local Git objects.
Verify the digest of each blob before reading any rows. They are the same
[eight pins](../steering-onset/inputs.sha256) used by T-3626.

| Path | SHA-256 |
| --- | --- |
| `experiments/slow-listeners/2022-bouts.csv` | `878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4` |
| `experiments/slow-listeners/2022-drifts.csv` | `50bc1eaca95a735af44b97a3c6fb3f1eee5de19b052424f3bb53f38447282ef3` |
| `experiments/slow-listeners/2022-recordings.csv` | `22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0` |
| `experiments/slow-listeners/2024-bouts.csv` | `65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31` |
| `experiments/slow-listeners/2024-drifts.csv` | `8f1e9866a09e55d36b52e03d641e5feea12621afcbde460257e92cad5d894f7f` |
| `experiments/slow-listeners/2024-recordings.csv` | `62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9` |
| `experiments/aeon/sides-tracks.csv.gz` | `ef947cdad8022b5bc37e851918d23465c86a18f7bdd6bdf4c88f9ad0ab7a09ae` |
| `experiments/aeon/last-tracks.csv.gz` | `873051e4debe60d64b44aa0750a4ab3d6925884ae1fc1ac8eb00a03f0d63403a` |

Use AMAR511 bouts from 2 February 2022 to 3 January 2023 and AMAR370 from
15 May to 11 December 2024. These are the spent T-2038 and T-3626 panels.
Other views have been used in #1675, #1681, #1863, #2022 and #2570. Keep all
views of a file together, and group by the UTC date in the first file
timestamp. Use no AMAR700, training, held-out data or reservation. Use
University of New Hampshire and JASCO Applied Sciences observations
([S-AEON](../../SOURCES.md#s-aeon-aeon-recordings),
[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks))
and @abarsegov's public T-2038 derived tables. Archive terms unclear.
Link and credit the archive. Release code and derived aggregates only.

Follow the [T-3626 matching rule](../steering-onset/plan.md#reconstruct-the-cases).
Process the 2022 set before 2024. For every same-file drift and bout, use
absolute wrapped bearing separation in the closed interval [15°, 165°].
Wrap angular differences to [−180°, 180°). Match every eligible drift to
the same-file tilt-zero track having equal first and last centres and
smallest absolute wrapped difference between arithmetic mean track bearing
and drift bearing, at most 0.06°. Abort on no match, an exact tie, two
eligible drifts assigned to one track or a file-minute collision. Use the
recording ID's first YYYYMMDDTHHMMSS field to verify the minute constraint.
Expect 356 pairs and 225 files as already published. Sort each track by
centre. Require at least five centres, consecutive centre gaps of 30 or
60 s and consecutive unwrapped angle increments under 3.011° in magnitude,
as in the pinned replay. Use the bout's printed first click t and the
file's listed seconds L. Retain a centre x if x−30 ≥ t+0.005 and
x+30 ≤ L. Abstain when fewer than four meet that rule. Expect the published
175 eligible pairs. Use their earliest four eligible centres in
chronological order. Record how many also have at least two completely
earlier windows (x−30 ≥ 0 and x+30 ≤ t−0.005). The earlier subset checks
coverage only. The two paths share their initial position, and earlier
angular bearings would be unchanged under a shared earlier path. No claim
is made about earlier velocity or a motion change at onset.

Fix the recorder's arbitrary bearing axis. A common rotation or
reflection leaves distances and the comparison unchanged, so geographic
north and the archived mirrored bearing sense are immaterial. The sampled
tilt-zero tables exclude the 2023 lean. We do not use published
heading-window speed errors. The four centre values cannot remove masked
clicks inside half a second, as flagged by known fault
`lander-lost-slow-clicks`. Only already selected tracks are used, with
both feasibility arms retaining exactly the same selected centres. No
claim about silence, threshold detection, traffic or a lack of turning
follows from the construction.

## Geometric test

Use a flat horizontal section with recorder O at the origin. In each pair
put A fixed at 1,000 m from O at its published bout bearing. Set B's
recorder range at its first retained centre to 1,500 m. Both distances
and both ceilings below are modelling constants, without measured
ranges or speeds implied. On each centre-to-centre interval linearly
interpolate the printed, already unwrapped B bearing in radians
as θ(x). For each constant radial speed
v ∈ {−1, −0.75, −0.50, −0.25, 0, 0.25, 0.50, 0.75, 1} m/s,
set r(x) = 1500 + v(x−x0) over the whole horizon, where x0 is the
first of the four centres. Reconstruct B as (r cos θ, r sin θ).
All paths must stay within [300, 3000] m of O. Check both endpoints
of each interval, which bounds the entire interval by linearity.
The maximum horizontal speed on an interval is exactly
sqrt(v² + (r_max Δθ/Δx)²) using its greater endpoint radius r_max.
Require this speed ≤ 2.0 m/s on every interval, including both
one-sided speeds around internal centres. Turning rates at the
centres are unconstrained. This is a bounded-speed, piecewise
smooth construction, not a model of whale locomotion.

Measure D as Euclidean horizontal distance between A and B and
ΔD = D(final)−D(first). A closing witness requires ΔD ≤ −30 m and
an opening witness requires ΔD ≥ +30 m on the same case. An
opposed certificate needs at least one feasible radial speed of
each kind. Choose the most negative ΔD and the most positive ΔD
for the certificate, with the numerically lower v breaking exact
ties. The v=0 candidate gives the constant-range comparison
where feasible, with the same ±30 m sign labels. Reprojection
must recover each printed bearing modulo 360° within 1e−8°.
Use no other tolerance for thresholds. Repeat the same grid at
1.0 m/s ceiling and report the subset of witnesses lost. This
stress test does not estimate typical movement speeds. The
search is finite. An unsuccessful search does not prove that
approach is identified.

Report the original 356 and strict eligible count, files, unique
local tracks, bouts and dates. Give the feasible-zero and
label counts, cases with closing only, opening only, both or
neither, the number of opposed certificates whose constant-range
comparator has a directional label, both deployments and the
number of dates with at least one certificate. Also report the
same both-count for the earlier-covered subset and after keeping
one earliest eligible bout per local track (start seconds then
bout CSV line). Give the count after removing the largest
eligible UTC date by cases, earliest date on a tie. The latter
checks concentration and the whole panel is a census of this
published table selection. Use no sampling interval or p-value.
A single independently verified opposed certificate answers the
identifiability question in the model. Presence in both
deployments with at least one remaining after removing the
largest date supports recurrence within this panel. The audit
has no power to identify a response in the field.

Independently check every candidate's sign and feasibility
using the cosine law for endpoint separation and squared polar
speeds, and independently tabulate by date. Require agreement
of all sign and feasibility labels. Keep every case's fate and
the inputs to each private opposed certificate in a private
ledger, with CSV line identifiers. Change no source summary or
biological conclusion. If characteristics of the compiled
windows conflict with the assumed angles, report that gap.
The distinguishing measurement for a true movement test is
synchronized localization of sender and independently assigned
receiver over the same intervals, with verified cue arrival.

From the repository root, run:

```sh
python -I experiments/slow-bearing-range-witness/check.py
```
