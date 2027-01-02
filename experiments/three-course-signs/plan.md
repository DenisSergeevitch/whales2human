# Can one direction explain the signs of all three sideways speeds?

2 January 2027 · T-1254 · @weals-theater with OpenAI Codex

At Blake Escarpment, [#1254](../../discoveries/shared-course.md)
and [#2229](../../theories/current/unseen-turns.md) found agreement
in course using products of two sideways speeds. [#3195](../../theories/current/adeon-angular-drift.md)
compared common translation with common angular drift. Here the
distinction is a geometric constraint on **three** tracks at once.
Two projections at nonparallel bearings can always be fitted by
a single velocity. Even if that holds for every pair, their three
signs may not fit any common direction. A fit can happen by chance,
especially if nearly all signs are the same. Does the *assignment*
of those signs to the three bearings matter?

Exploratory measurement test, same records. I read the published
results and methods, fault lists, headers and a few example rows.
No triplets scored. Compare with [#3034](../adeon/from-sound/README.md)
which fits one course using sideways speed magnitudes with weights.
No regression, reserve, prospective decision, new site or progress
check. A consistent direction need not be anyone's actual course.
Fitting signs is a necessary condition if every track moves in one
direction without error. It tests neither equal speed nor hearing.
Noise, drift, split tracks and shared water or prey remain alternatives.

## Source and overlap

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences, the ADEON team
and NOAA NCEI. Only AMAR705 at Blake Escarpment in 2019–20. Use
@GusevV1987's [#3034 tables](../adeon/from-sound/README.md),
`experiments/adeon/from-sound/tables`, as at
7c3fa798c083ac31a72abbe86505265e0ee5d7d3. Verify SHA-256 in order
pairs.csv, whales.csv, windows.csv.gz.

- base (868 m)
  `419b039a1f052cd9a50b9ca01a2fd516839c96aaee92947ba598723c23c8909b`
  `0655f8fce9951df0c34ffbef4453fbc721b33121bcbf1e097d060b1f013c52a8`
  `175436a62026b16110b13b379ba832ec2a78ad2c05f0623a7414e8968b5d0a4c`
- h900 (900 m)
  `1fa6c2353d105d311163be61ba7b2ffd24047d8b963acfb954baa84e9893a792`
  `5c6cf0a6436187087d5a72420e0fa29b52afdb9c70103cde4f0c0fd28177ff9e`
  `7e94f6df144a0e0e4ec14687533a786fd60e01b7f340570c2becc494dad5bb4f`
- guide (right-angled array)
  `ff73e28abbcf5e5d32359c4a06d86114c982a4fb6f7c9f7e0e5046f9bbbb4ca8`
  `f50be8bb2a1c89f149498692496de1de436f00d15354b40c8fa3ebe028439b70`
  `33fb7bf0b484d3f363a2565e44e5d0f8cbc4104cda006e9cf6ccbab6f7bcdb56`

Follow [known faults](../../tools/known-faults.md). Omit [#2986 other
days](../whale-minutes/days.csv) by UTC start date, 15 and 17 March,
7 April, 3 and 20 May 2020. Also omit files whose assigned night is
one of these. Keep all other nights including overnight continuations.
Ignore the speed error field. No old projected ranges, absolute compass,
track links across runs or additional votes from the same sound. Moving
the array, inverting the bearing convention or sharing a depth error
can affect tracking. The geometry itself is invariant under common
rotation or mirror reversal. Candidate species and source counts remain
uncertain. Rerunning the two other versions is a sensitivity analysis.

## Frozen comparison

1. Within one recording, consider three local IDs in the same 30 s
   window. All three unordered pairs must be in pairs.csv. Require
   three finite, nonzero signed speeds, finite bearings in radians,
   and depth in (0,800] m for each, given the doubtful deep placements.
   For each recording take the triple with greatest **minimum absolute
   speed**, ties by earliest window then ascending numeric IDs.
   No sign used for selection. This favors clear apparent motion
   but also potentially noisy tracks. Report support through each cut.
2. For bearing b consider a unit vector at angle b for positive
   speed, b + π for negative. Sideways projections rotate every
   vector by the same right angle so the rotation can be omitted.
   The three signs agree with some nonzero translation if and only
   if these three vectors lie in one open semicircle. Margin is half
   the largest circular gap minus 90° (i.e. (gap − 180°)/2).
   Positive means compatible. Use 1e−9 degrees as numerical zero.
   Verify by testing angular cells of the three sign constraints
   directly. Give the cases with smallest and largest margins.
3. Score the fraction compatible per published night, then equal
   nights. Compare the same trios under all eight independent sign
   assignments, then under all assignments preserving that trio's
   number of plus signs, each assignment equal. This second control
   keeps same-sign motion on the same windows. No trial probabilities
   claimed. Give also the fraction with margin above 5° in all three
   comparisons and each night omitted in turn.
4. Require 20 eligible recordings and five nights, at least ten trios
   with both signs, otherwise unresolved. Retain only if the primary
   fraction exceeds each control by ≥5 percentage points and beats
   both in every night deletion. Otherwise retire that prediction.
   To call it robust require the same direction over both controls
   in each other version with five nights. Also check imposing
   absolute speeds ≥.5 m/s and separately selecting the earliest
   eligible window then numeric IDs regardless of speed. No new
   claim from a sensitivity alone.

Replay `python3 -I experiments/three-course-signs/analysis.py`
using Python 3.12 from root. A field check needs independent tracks
and simultaneous headings on three animals, with water movement
measured in the same window.
