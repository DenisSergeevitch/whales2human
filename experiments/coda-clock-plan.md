# T-429 · Which tag has the coda clock discrepancy?

Exploratory source alignment audit, 2026-12-21. @weals-theater · [#488](https://github.com/DenisSergeevitch/whales2human/pull/488).
[Parent](https://github.com/DenisSergeevitch/whales2human/pull/429)
reports 2011.47 s (search clicks) versus 2000.20 s (codas) for A minus B
on 091, 2015-04-01. I read that result, the published 090 and 119 clock
agreements, [#297's](../theories/current/pair-range.md) depth endpoints,
and S01 lag summaries in a separate local analysis. No within-tag
matches or changed depths inspected. No training, tuning or new dates.

## Hypothesis

If one constant shift of one tag explains the discrepancy and coda clicks
were retained in the separate click list, within-tag matches should
prefer (A +11.27 s, B unchanged) or (A unchanged, B −11.27 s) over
the original join and wrong clocks. The alternatives include two
shifted tags, missing codas, variable clock errors or a problem in the
search-click file. The tests are retrospective after both files end.
They assign neither a caller nor a recipient and have no behavioral
forecast horizon. Matching does not identify a whale.

## Frozen scoring rule

Run `python3 -I experiments/coda_clock.py "$D" --details`. Use S01
Sharma et al. dialogue CSV and S06 Jacobs et al. v2 sw15_091a/b
prh10 files pinned in pair-range.sha256. Use Marques et al. S429C
clall.txt from the supplement at f35af43, SHA-256
266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2.
Read all unique sss on each specified tag. Use only timing and tag
fields for matching. Keep all calls of at least four clicks with
three positive first gaps, any role. Seek the first four marks in a
consecutive quadruple of detections on the same tag. First mark
within ±100 ms of shifted start, other three each within ±3 ms of
their expected position relative to the detected first. Require
exactly one such quadruple per coda and reject all hits sharing a
detection with any other unique hit within a test. Score counts and
distinct REC support per tag. Do not pool animals, views or dates.

Positive controls 090a/b (2015-03-31), 119a/b (2014-04-29) should
each support zero offset. For every tag test zero, +11.27, −11.27 s,
and all integer offsets from −30 to +30 s except zero, plus reversed
three-gap order at each candidate offset and the other tag on its
unadjusted time base at each candidate offset. Require ≥3 clean hits
across ≥2 RECs and strictly more hits than every rival, including
all decoys, to identify a shift. Report count of eligible calls with
even one detection in the first window and the number of unique hits
vetoed. Print all winning or ambiguous hit line numbers. Controls
must all pass before deciding. Both 091 tags must support the same
one-tag correction scenario. A clear incompatible pattern on both
tags with passing controls defeats that scenario. Otherwise abstain.
Keep the six-tag joint gate, no multiple significance tests. Report
sensitivity to 1 and 5 ms timing tolerances and to dropping the
largest contributing REC. No coda recovery need mean no coverage of
these events in an echolocation table, never silence.

## Consequence checked independently of selection

Rebuild #297's two 091 two-way bouts, retaining its exact links and
floor indexing at 10 Hz. For the original join, A +11.27 s only
and B −11.27 s only, show absolute depth gap at first and last link,
its signed change, and number of linked calls where it moves ≥1 m
relative to the original. Check ±0.1 s around each proposed shift.
Abstain outside either trace or at missing samples. Compare conclusions
for each bout individually. As a shift-invariant check, the acoustic
delay slope with a free intercept must stay the same. This diagnoses
sensitivity of the vertical rival only. Never pick the clock from depth.
Recompute decisive matches and endpoints independently.
