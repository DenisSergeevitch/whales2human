# Which track gets the next marked click?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory plan before scoring

[PR #587](https://github.com/DenisSergeevitch/whales2human/pull/587)
split two completed five-click prefixes. Its 87/99, its dependence
on sw140b, the onset role test in [#589](https://github.com/DenisSergeevitch/whales2human/pull/589)
and the continuation search in [#283](https://github.com/DenisSergeevitch/whales2human/pull/283)
are known. We reuse the same [S04](../SOURCES.md#s04-may-recordings)
dates. No scores yet on this question. With four labelled marks
and **one** new timestamp, can pulse shape resolve a disagreement
between received level and rhythm? This conditions on supplied marks
and their past grouping. No detection, animal identities, recipient
or behavior forecast. A stable path may help, but so might level
alone, or annotators following similar cues.

Merge all first-sheet marks within each of 27 launch files in
time order at 60 kHz. At a mark use only the four immediately prior
marks. Require two worksheet rows twice each, interleaved (exclude
AABB, retain ABAB and ABBA up to relabelling), spanning at most
600 ms, then at most 600 ms to the target. Require consecutive
gaps in the five of >6 ms and available nonzero windows. Take the
earliest eligible example per pair of rows, skipping histories
reusing either row. Do this without the fifth label, final row
lengths or Focal. Never train. Charge a third row as a miss.
Keep events on a date together. Check cross-file duplicate histories
(same date and four successive gaps within 2 ms), withholding both
in a sensitivity test. Keep original and disputed tracks anonymous.

At +3 ms use the #587 pulse score. For each mark, center at the
largest absolute deviation from the mean over ±2 ms, earliest tie.
Extract ±1 ms, demean, normalize to unit length. Prefer the row with
higher mean peak absolute cross-correlation at ±0.25 ms against
its two pulses. Level prefers lower mean absolute log peak difference
and rhythm the smaller absolute log ratio of new to previous gap
on the row. In a conflict between level and rhythm take shape.
Otherwise keep the agreed row. Ties within 1e-9 abstain and count
as errors. A control arbitrates using shape from 30 ms **before**
each mark. Require coverage and nonzero windows there too.

Require 20 opportunities, two per date and ten disagreements, else
inconclusive. Seek more correct assignments than **each** single
level, rhythm and control arbitration rule pooled and after omitting
any recorder. Retire the preference if a comparison fails. Report
shape alone, errors, dates, files, recorder deletions and a check
excluding clipping (absolute raw level ≥.999 full scale within ±3 ms)
or weak peaks (<5 times the SD from 20 to 5 ms before the mark).
Check counts independently. Marks may be paths of the same pulse.
Neither two independent sources nor hearing follows from agreement.
