# Can motion history absorb the turn gain?

T-429 · [#453](https://github.com/DenisSergeevitch/whales2human/pull/453)
· @weals-theater with OpenAI Codex · 21 December 2026 UTC · exploratory

At 06e076d we know the losses on 769 calls, the pulse screen, earlier
controls and the dependence of the 511-case gain on the April clock.
Repeating recent motion beat matched history overall. A 10% cut could
compensate for ordinary slowing after a turn. No calibration or paired
control results for this test seen. No fresh encounters. Unlike #429
we predict the path inside the window, as in the original #453.
Unlike #454 we keep the unpaired cases.

## One comparison

Predict that the original 10% cut still helps after calibrating motion
on **earlier dates** and helps more at calls than at locally matched
times or six seconds early. Freeze the [corrected export](turn-path-plan.md)
and [pulse exclusion](turn-credit-plan.md), S19A and S06 v2 pins and
release trims as before. Omit 091 entirely given [#488](https://github.com/DenisSergeevitch/whales2human/pull/488).
Evaluate only 097a, 100a, 103a and 115b. Treat the tag as potential
recipient, an annotated Focal 0 start as cue, and use the corrected
ZYX path rate L over seconds 2–4 relative to its 10 Hz floor tick u.
One date per wearer tag, one unidentified. No identity, propagation,
coverage of unmarked sounds or independent caller movement is assumed.
Duplicate and pulse screens use later information. This retrospective
check cannot demonstrate a response.

Fit ordinary least squares for log(1+L), with intercept, on the seven
earlier tags 106a 114a 119a 061b 078a 085a 090a. Use all multiples of
10 s from 10 s with equal total weight per tag. As for every origin,
require finite depth and posture on [−4,+4] s. For training and matched
controls only, require no **marked** Focal 0 start from −4 s inclusive
to +0.1 s exclusive. This screens the origin bin without selecting on
later activity. Use these columns also for matching by summed absolute
difference, with the first two scaled as in the original forecast.

- Depth at origin / 10 m and its change over 4 s / 2 m.
- Log(1+L) and log(1+D) in each of [−4,−2] and [−2,0] s with D
  endpoint rate. Plus an indicator of a Focal 1 onset in [−4,0) s.
- For each local role 1 and 0, seconds since the latest strictly
  earlier onset, capped at 60 s (60 if absent) and divided by 60.

Clip predicted log rate below at zero, invert with expm1, compare with
90% of that rate. No tuning. For each test call choose the closest
eligible control from lags 12,18,…,120 s, rounding distance to eight
decimals and breaking ties by shorter lag. Separately repeat the
forecast at u−6 s, even if another onset occurred there. Use only
complete triples. Report counts, reused controls, training sizes,
individual misses and the original matched, uncut recent L and cut
recent L losses at the same calls. Repeat with all pulse groups, then
on filtered triples with no overlapping windows (process by onset,
skip if any of the three [−4,+4] spans touches one in a previously
retained triple on the same date). No retuning or extra tests.

G is squared log1p loss before minus after the cut, averaged within
date then across dates. Report the three G values and their joint
margin G(call) minus max(0, G(control), G(early)). Require a positive
margin overall and after deleting each date, and lower call loss after
the cut than uncut recent L. Any miss defeats the prediction. Abstain
if any test date has no filtered triple or fewer than 20 remain in
total, or the fit lacks full rank. Show the deletion range and all
date results. No population significance claim with four reused dates.
Run python3 -IB experiments/turn_history.py D corrected.tsv and check
independently before drawing conclusions.
