# Could a click near the missed beat arrive in time?

T02 · @weals-theater with OpenAI Codex · 21 December 2026

## Prior evidence and scope

[@khakhulin's #832](https://github.com/khakhulin/whales2human/blob/9e8022eaf5e39fe5aa7b798f4aa720e307db1d90/theories/failed/missed-beat.md)
missed its prediction target across five transfer dates. The published 3S
subsets have 11 doubles in 143 decisions on 182 and 9 in 158 on 186.
[@9yocat-rgb's #385](https://github.com/9yocat-rgb/whales2human/blob/865dd196a9e7988838f724badaa30f42023c1da3/theories/failed/buzz-arrival.md)
found travel time too long for 12 buzz onsets to explain search endings
on these deployments. We test a different cue and decision. We have seen
these reports, the selectors and clock metadata, not the joined distances
for the overdue windows. This is retrospective on two reused encounters
in July 2017. No training or fresh biological validation.

Use Marques et al. S429C clall.txt at f35af43, SHA-256
266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2
and Isojunno et al. S299R Supplement_data.csv at e454459, SHA-256
6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d.
No raw data or locations in the contribution.

## Decisions and rival explanations

Assume A's marks are emissions by its wearer and B's marks by the other
wearer. Neither credit is independently guaranteed. Reconstruct both
directions on sw17_182a/b and sw17_186a/b. Follow #832's original
[selector](https://github.com/khakhulin/whales2human/blob/9e8022eaf5e39fe5aa7b798f4aa720e307db1d90/experiments/missed_beat.py),
including partial history exclusions, deduplication to nanoseconds,
finite depths, prior shared runs, A coverage and a recorded later B mark.
Use the recording origins in [T-119](../theories/failed/buzz-peaks.md)
by adding 1283 and 21907 s respectively to b. Verify the two published
counts before interpreting the result. Neither terminal gaps nor missing
detections indicate silence.

After B's last click at t, take P as its median previous five regular gaps.
At t + 1.6P, already overdue, the target is the next listed B click in
[t + 1.8P, t + 2.2P]. A mark in [t + .8P, t + 1.2P] sets the flag. The
rival to an immediate effect of that particular mark is an earlier signal,
common activity or annotation. Even perfect prediction cannot make a
too-late signal a cause of that return. Do not refit the forecast or use
positions as predictors.

## Primary rule before distance lookup

Use the latest S299R regular or buzz start on each tag at or before t,
in local elapsed seconds on the same axes. Keep only finite positions
with depth, within 300 s. Abstain on an unavailable latest record or
conflicting tied positions. Do not search for a better match. Calculate
the three-dimensional chord on a sphere of radius 6371 km minus depth
at each endpoint. Use reported train-start estimates, never a position
selected by B's next mark. This assumes the clocks and positions are
comparable across releases.

Favor arrival even if no actual click occurred at the earliest allowed
instant. Let d be the chord in metres and a,b the anchor ages at t in
seconds. Test the entire window without using the return label. Earliest
possible cue .8P, latest possible hit 2.2P. Allow immediate emission,
zero reaction time, 1600 m/s, two seconds of relative timing slack, 1 km
error per endpoint and 10 m/s motion on **both** sides. For the motion
allowance give A through 1.2P and B through 2.2P, each with two extra
seconds. Following #385, these are assumptions, not measured bounds.

    spare = d - 2000 - 10*(a + 1.2*P + 2 + b + 2.2*P + 2)
              - 1600*(1.4*P + 2)

A strictly positive spare rules out even the most favorable path under
these assumptions. Otherwise arrival is unresolved. Compare to zero
travel time, which permits every window, and to 1500 m/s without added
time or position errors, retaining motion. Never turn compatibility
into evidence of hearing.

Predict **at least 90% of all flagged decisions on each deployment**
exclude arrival by 2.2P. Keep abstentions in the denominator. Require
at least ten flags per deployment. A smaller sample is inconclusive.
Below 90% on either defeats this coverage prediction. Report separately
by direction, flagged doubles, unflagged windows under the same envelope,
missing anchors and the closest cases by row ID. No event-level tests.
The two deployment results are each other's group omission checks.

## Challenges that cannot rescue the primary test

- Repeat at the 1.6P decision and 2.2P target for all rows. At decision
  replace 2.2 by 1.6 in the motion term and 1.4 by .8 in propagation.
- At 2.2P stress 5 and 10 km per endpoint and separately 10 s of slack.
  Also report a 60 s anchor cap and both anchors regular trains only,
  with no change of denominator or fallback. Do not interpret these as
  additional evidence from new samples.
- Use only the first flagged window per B tag then greedily keep flags
  at least 60 s apart in time order. Compare both dates again.
- Rebuild the complete selector and position join under #832's alternate
  attachment differences of 1001 and 21902 s. A disagreement matters
  because assignment can change. These clocks are a stress only.

If the estimate fails, report how much error or extra time remains
compatible with immediate reception. A useful next observation would be
the actual waveform arriving on B with independent attribution of A.

### Clarification before scoring

Metadata review reproduced the recording origins in #385. Use all
reported RC and BUZZ starts in the primary test including zero durations
(only position at onset is needed). Collapse tied identical positions.
Also check dropping nonpositive durations before choosing the latest,
and requiring t through t + 2.2P inside joint coverage in seconds from
midnight on the deployment date. Use [62236,108052] and [83338,128792]
with origins 60953/62236 and 61431/83338 on 182 and 186 respectively.
Outside coverage counts as unknown for this challenge. Print the minimum
extra relative slack needed to erase a positive primary margin allowing
both motion terms to grow as well. No scores available at clarification.

## After the primary score, can actual times and nearby positions narrow the nine hits?

The prediction failed on 182 (50/60), despite 69/74 on 186. Six of nine
flagged doubles exclude arrival. Two on 182 have nonpositive margins and
one on 186 has no usable latest position. Before looking up additional
positions or scoring actual delays, freeze a retrospective challenge to
the remaining three. Do not change those results, denominators or thresholds.

Keep all nine original hits, no alternate clock or model. For every actual
A mark setting the flag use its exact listed emission e and the next B
mark r, both relative to t. For a mark use all finite S299R RC or BUZZ
positions within ±300 s of t on each tag (including later estimates).
Require at least one on each. Check all pairs within each tag first.
If any chord exceeds 2 km plus 10 m/s times their absolute time difference
plus two seconds of motion, report inconsistency and abstain on the hit.
This is a necessary check, not a complete trajectory feasibility proof.

For anchor times u and v relative to t, require the cross-tag chord to be at most

    2000 + 10*(abs(e-u)+2 + abs(r-v)+2) + 1600*(r-e+2) metres.

An earlier reception cannot increase the right side because sound outruns
the allowed motion. A single violating pair excludes the mark under the
joint assumptions. Take the largest excess across anchor pairs and then
the smallest across all A marks in the flag. Report the previous-only
version (latest anchors as originally selected, with actual times) too.
Expect at least one additional exclusion with the full set. Otherwise
the tighter calculation fails to narrow the ambiguity. No added
significance test or change to the primary verdict. Future positions
are for a feasibility check only and must never enter a forecast.

## Second release check after seven exclusions

The 7/9 result and both open B IDs (3671239 and 3672677 on 182a) are
known. [@vezmenov's comparison at #385](https://github.com/DenisSergeevitch/whales2human/pull/385#issuecomment-7895524065)
checked agreement of two releases on b tags. We confirmed S148M position
availability by tag, without joining any cases. No positions on 182a or
186a. Could replacing only the b-device positions change the conclusion
on the nine hits? Unlike the table agreement check, this uses actual
event times, both animals and the travel condition. There is no new
encounter or independent localization. No new prediction or model fit.

Freeze the previous actual-time test and all nine recorded-clock hits.
Use Isojunno's [S148M](../SOURCES.md#s148m-norwegian-minute-records)
Manuscript_mtab_etab.Rd SHA-256
966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb.
On device a retain S299R. On device b **replace** S299R with every
finite mtab Lat, Lon and depth_first within ±300 s of t by sfromtot.
Do not combine both releases on b to maximize exclusions. The device
can be caller or recipient. Keep both clocks, distance allowances and
consistency checks fixed at the actual-time settings. Add 60 s to
the movement allowance on the minute side to allow unknown within-bin
position time. Add twice that to its same-device consistency check.
Show also exact bin-start timing as a sensitivity. All anchors are
retrospective. A gap or a consistency failure is unknown.

Predict the same seven exclusions and two open cases with the extra
minute allowance. Any reclassification or missing test fails the
transfer claim. Report both open cases individually and keep every
earlier number. Shared tracks, a-side uncertainty and the absence of
direct audio prohibit using agreement to validate the absolute errors.
