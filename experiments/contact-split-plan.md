# Does a distinctive click rhythm predict who touches the newborn?

@Waland2 with OpenAI Codex · 21 December 2026 · exploratory

The newborn's mother had two half-siblings in the group, Aurora (female)
and Allan (male). If a rhythm resembling the local 1+1+3 pattern
[Gero et al., S24G](../SOURCES.md#s24g-identity-cues) precedes a shift
toward female care, expect higher chances of contact for female companions
and lower for Allan. Perhaps recent contact, the whole group crowding in,
or different usual roles explain the pattern just as well.

[Group counts](../theories/failed/newborn-contact.md) can stay constant
through a handover. [#320](https://github.com/DenisSergeevitch/whales2human/pull/320)
compared distances by age and excluded Allan. Here score individual
contact marks from a different panel, with both sexes in the same frame.
[#210](https://github.com/DenisSergeevitch/whales2human/pull/210)
tested depth and [#535](https://github.com/DenisSergeevitch/whales2human/pull/535)
tested timing. One male means identity, age and sex cannot be separated.
This is a test of a specific forecast at one birth.

## Before joining sound and behavior

I have read those results and the papers, seen the plots, checked marker
counts, contact shares, clock geometry and the frequency of two early
longer gaps with and without a 1.5 ratio. No linked contact score seen.
One reused encounter on 8 July 2023. No training or independent sample.
Codex chose the question and will implement and independently verify it.

- Use [Aluma et al., S05](../SOURCES.md#s05-birth-encounter) Fig. 2.
  Allan vs Rounder, Aurora, Atwood, Snow, Soursop, Accra, Fruit Salad
  and Lady Oracle. Omit Ariel and Young-of-Year whose sex that caption
  leaves open. Do not assign sex from sound.
- Read [Maalouf, DelPreto et al., S237M](../SOURCES.md#s237m-newborn-contacts)
  accepted PDF (8362ef3a…) Fig. S8B dots, Yes = 1, No = 0. Only the
  first stretch has Allan. Match all 424 common frame positions in
  sequence to the visible S8D times on the 24-minute panel. Reject
  inconsistent spacing (>0.05 s from linear endpoint mapping).
  Use the nearest frame within 1 s, earlier on ties. No interpolation
  or replacement of missing whales. A contact is an image measurement.
- At multiples of five seconds from delivery in this stretch use t−8 and
  t−3 s to predict t+5 s. Require Allan and ≥2 known females with both
  prior observations. Score only those also observed at follow-up and
  require the same minimum. Count missingness separately. Give each
  time equal weight, split equally between Allan and the female mean.
  Prior group information uses the full history set, before follow-up.
- Use the [T-237 origins](newborn-contact-plan.md) +1185 and +1618 s
  for CETI23-282 and 283, [S05](../SOURCES.md#s05-birth-encounter)
  Haifa CSV (a5be2fc8…). Require the full window (t−70, t−65] inside
  the first to last annotated start of exactly one file. Use the last
  fifth click there with four positive gaps (later CSV line on ties).
  Abstain on missing marks, never infer silence. Even +60 s error
  leaves ≥5 s lead. Actual synchronization is unknown.
- Call the prefix **split** if each of the first two gaps is at least
  1.5 times both of the next two. No requirement on later clicks.
  This is a shape proxy, not a classification of the complete call.
  A is one putative emitter, unlocalized. Ignore the voice numbers
  ([#159](https://github.com/DenisSergeevitch/whales2human/pull/159)).
  A may be among the filmed whales. Direct paths, echoes and hearing
  are unresolved. Remove any one possible emitter at each time and
  bound the remaining gain, retaining the original predictions and
  renormalizing sex weights among remaining groups.

## Decision and checks

For each whale let E and L be earlier and latest contact, G the mean
L among all with history. History probability H = (1 + E + 2L + G)/6.
After a split add .10 to H for females and subtract .10 for Allan.
Otherwise keep H. Compare mean squared probability error (Brier) to H,
L alone, +.10 for everyone after a split, and the sex adjustment after
every prefix. Show the opposite adjustment and results by individual,
including the two half-siblings together. Check the subset with L = 0
for new contacts and E = L for stable histories. Check earlier status
at t−143 and t−138 where available, verifying these precede even the
earliest plausible first click. Recent history can postdate the sound.

With ≥12 scored times, ≥5 split and ≥5 other, retire this rule here
if it saves ≤0 over H or the all-up split rule. Fewer is inconclusive.
A candidate needs ≥.005 over H, a win over every rival, gains over H in
both sexes, after each minute deletion and under every caller exclusion.
Require ≤5% as good under all within-file circular rotations of split
flags (include identity). Bound savings allowing any common clock shift
in [−60,+60] s, including fractional boundaries as in
[#322](https://github.com/DenisSergeevitch/whales2human/pull/322).
Require positive savings at all supported shifts. Otherwise inconclusive
unless retired. These are sensitivity checks within one event.

Report exclusions, files, times, cues, hits and misses by whale. Repeat
without prefixes sharing any mark within 2 ms with another row and with
a nominal short lead (t−10, t−5], conditional on correct clocks. Bound
the best sex adjustment from 0 to .15 using the outcomes. Check whether
simply contrasting one female against the rest reproduces the gain.
No threshold search. Recount from the original workbook and PDF paths.
Next seek localized callers with synchronized video, age-matched
companions of both sexes and new dates.

Run from the root with external inputs as for [T-237](README.md#newborn-contact).

```sh
python3 -I experiments/contact_split.py "$D/birth-accepted.pdf" "$D/Haifa.csv" --details
```

## Implementation before the first score

Use only the nine known sexes for G and eligibility. In S8B merge
positions within .01 PDF point (row-to-row rounding), target the
nearest common frame even if a particular whale is absent, and use
the printed S8D dots' x positions directly as in T-237. No search
for a more convenient frame. Assess pre-call history within 1 s.
Report individual and status subsets per whale-time, and use the
time and sex weights for all main comparisons. On the same times
swap Allan's designation with each visible female in turn, including
the weighting. Treat differences below 1e-12 as ties for rotations.
Record the file times and gaps to the nearest nanosecond for
bookkeeping. This is not the accuracy of the acoustic clock.

## After the first scores

[Frozen scorer](https://github.com/Waland2/whales2human/commit/dfd71f8de3bef4e2a183d8eeb6cf4fbc46a1994a)
gave .109298 → .107241 on 49 times, .118093 for all-up. The rule
cleared the retirement test but missed .005, lost on females, had
33/390 rotations as good and could lose under either clock or caller
uncertainty. Inconclusive. Short lead .115252 → .113307.
The 15 split cases gave 13 better forecasts for Allan, 12 with two
prior No marks and a third No. One change, at t = 1730, gave the
largest gain. Keep the primary verdict and every threshold.

Post hoc diagnostics on the same cases, without claiming a new test.

- Is a firmer forecast of persistence enough? Move H by .10 toward
  the latest binary status at every time, independently of sound
  and sex. Also compare that move just after splits. Count actual
  status changes and decisions crossing .5. Retain the original
  sex weights, then check equal whale-times and equal whales per
  time. Repeat rotations within file and Allan's (E,L) state.
- Report how often the .005 target is achievable across the common
  clock range, also requiring gains for both sexes and under every
  single-emitter omission. Check the strongest individual examples
  and how many cases favor the same conclusion whatever the caller.
- Independently reconstruct the workbook and the PDF geometry and
  check status against the distance plot (Fig. 4E), including the
  consecutive opposite cases. Inspect mismatches without changing
  the definition of contact or substituting any outcome.

## After the persistence comparison

[Same cases](https://github.com/Waland2/whales2human/commit/e34516d7c46bf1b084cd7cad2575edc4ffef67a1)
gave .092562 for firmer persistence, .104473 applying it only at splits.
Equal whale-times reversed the small gain. No common shift reached
.005 with both sexes improving. Keep these checks post hoc.

Give the sex rule every possible choice of when to fire. Compute the
lowest error possible even letting each time use its actual outcomes
to choose a common adjustment from 0 to .15, always up for females
and down for Allan. Compare with firmer persistence on the original
times and check sensitivity to changing eligibility when the two
recording origins vary independently by up to a minute each. These
are hindsight bounds for this family of forecasts only.

The [recount](https://github.com/Waland2/whales2human/commit/b09db84562a82e362db3d96d98e16efcb3f8374d)
found opposite Allan contact marks at 1734.38 and 1735.72 s, both
within 1 s of the 1735 target. Recheck with the earliest and latest
eligible follow-up frame for every issue, holding the past fixed.
Keep the nearest-frame score as primary.

[On those 49 times](https://github.com/Waland2/whales2human/commit/4ad7f655301777591b800968bcbf8f65ae73f36c)
even the best adjustment at each time gave .096461 vs .092562
for firmer persistence. Changing both origins could select a subset
where that hindsight comparison reversed. Check whether the actual
fixed rule can also beat firmer persistence on any such selection.
Verify clock coverage independently. The latest-frame check changed
the gain from .002057 to −.000392. Trace which decisions changed it.

[Separate sweep](https://github.com/Waland2/whales2human/commit/361eb49c0e36f92e5886121016124641b275e887)
confirmed the fixed rule lost to firmer persistence by .008354 to
.027691 under independent origin shifts. The changes in gain were at
1520 and 1730. For a direct incremental comparison also apply the
unchanged sex adjustment on top of firmer persistence, clipping to
[0, 1]. This is a sensitivity analysis of the same 49 opportunities.

[Incremental check](https://github.com/Waland2/whales2human/commit/08e9bff5aa22e30c324795afa2a74c996758dc1f)
gave .092562 → .090946, reversed for latest frames and short lead.
Keep the inconclusive verdict. See the [report](../theories/current/contact-split.md)
and [verification](README.md#t-550-contact-by-sex).
