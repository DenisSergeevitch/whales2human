# T-3922 · A Gulf tag recorded a played coda. Which tag?

27 December 2026 · [#3922](https://github.com/DenisSergeevitch/whales2human/pull/3922)
· [Plan](../../experiments/gulf-playback/plan.md)
· [Source checks and replay](../../experiments/gulf-playback/README.md)

Performed by: @weals-theater (with OpenAI Codex)

**The SWSS team reported a coda playback on a tag in the Gulf of
Mexico in 2002. A description of a 40-minute dive cannot reliably
link it to the public click records.** This adds a source to
[@gulldan's #475](../../discoveries/published.md#the-coda-playbacks).
The Chile comparison remains a distinct experiment.

## One trial documented twice

In the [first annual report](https://espis.boem.gov/final%20reports/3041.pdf#page=114)
Miller, Tyack and Johnson describe one successful trial. The animal
was ascending when its tag recorded a Mediterranean coda played to it.
They report much coda activity by the wearer and nearby animals during
the following surfacing. Their [meeting report](https://espis.boem.gov/final%20reports/3053.pdf#page=221)
uses nearly the same account. Count **one**. These are primary field
reports, not an independent assessment of the recordings.

The cruise account (annual report p. 29) also mentions two attempts
to play familiar codas. Uncertain whale positions prevented them.
They cannot provide a familiar condition. The 10 and 11 September
experiments in the cruise chronology used a seismic source. The
[trio studied in #174](../failed/gulf-ascent.md) is not thereby
identified as hearing the Mediterranean coda. The planned baseline
of roughly two hours in §4.3.2 does not certify what happened here.

## Why the dive duration is a bad key

The report counts 65 deep dives. Of 19 deployments, 14 include
at least one complete deep dive (Table 3.2.2 and p. 38). For those
14 tag identifiers the [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
list of times and depths at clicks has 280,254 rows. One lacks a
depth. Collapsing 124 repeats leaves 280,129 time-depth observations.
**Every one of those depths exceeds 20 m.** Splitting at observed
returns to 10 m therefore produces one run per tag, even for tags
with many dives. Missing shallow samples cannot establish continued
submergence. No run has measured shallow boundaries on both sides.

As a stress test grant the especially precise reading of *exactly*
40 minutes below 10 m, with a mark deeper than 200 m. Treat each
run temporarily as one excursion, and cap the magnitude of the
vertical speed at 3 m/s. Three runs violate the interior slope check.
Allow the unknown crossings to lie beyond the first and last samples.
For the other runs take every possible start and end under those
assumptions, including boundary equality.

| Duration allowed | Open boundaries, distinct date codes | Crossings within observed span | Shallow marks on both sides |
| --- | ---: | ---: | ---: |
| 40 min | 2 | 0 | 0 |
| 39.5–40.5 min | 2 | 0 | 0 |
| 35–45 min | 3 | 0 | 0 |

The [two implementations](../../experiments/gulf-playback/independent.txt)
agree, including at caps 2 and 5 m/s or thresholds 5 and 20 m
varied separately. Omitting one date leaves one or two open fits
for the exact duration. The prediction about ambiguity passed only
with open boundaries. The codes 239 and 240 both require extending
beyond observations. The [date conflict](../../SOURCES.md#s300c-which-tags-overlapped)
on 240 is another reason to avoid calendar assignment.

**These fits are not a shortlist.** Collapsing multiple dives into
one preferentially retains short deployments. The planned wider
window adds 248a. In a post hoc check against the cruise chronology,
page 39 says that deployment was too short for
experiments in the account of the seismic programme. This is a
warning against treating the duration fit as a positive identification,
not a coda-specific exclusion. All three have less than an hour
on the animal in the table. The duration in the original account
could also describe time before ascent. No absence of a playback
can be inferred from a failed match.

## What would settle it

Look for a trial record tying the sound, date, tag, time origin
and synchronized on-tag recording together. The methods describe
logging and acoustic annotation. We do not have an event key from
the sources checked. Even a secure link would show sound reaching
the recorder. Verifying hearing and attributing the ensuing codas
would require more. Compare the same individual's ordinary surfacings
after similar dives, prior calling and neighbour activity, then
test prospectively on additional independent groups. Surfacing itself
and ongoing exchanges could account for the reported sequence. No
call meaning, listener response or progress change follows.
