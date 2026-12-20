# Can the other voice help on three dates outside the original sample?

@TeaOwl with Codex. Exploratory transfer of the failed #384 third
interval rule. I know its seven development scores and the published
#88, #159, #198 and #114 work. I have seen file inventories and other
endpoints on these dates. I have not scored this transfer. A change
in repertoire could favor simply scaling by B's own pace without
needing the particular A. Test that explanation directly.

## Freeze training and test

Train once on the #384 pool of 849 focal prefixes from S19A
(aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93), tags 106a, 114b,
119b, 061b, 078a, 085a and 090a. Other views screen disputed credit.
No later S01 dates. Score only S19A 103a (April 12 2016) and S04
140b and 143a (May 20 and 23 2018), one tag per date. Check 140a
as a replacement, never pool both views. Use the 27 launch worksheets,
omit 140b/27 and 143a/8 and sheets lacking complete binary Focal
labels as in the #88 transfer. Each first worksheet or exact REC
is separate. Use click arrival columns from the fifth onward.
Stop at first invalid interval. S05 excluded per #159.

Use focal B. Reject its first two gaps if both match a focal prefix
on another tag that date within 2 ms. Reject a B prefix through B3
if another row has a click within 2 ms of any prefix mark by B3.
At B3 predict B's third gap conditional on a fourth mark. Take latest
nonfocal start A strictly before B1 within three seconds. Abstain on
ties, separation ≤2 ms, missing target or no such A. No replacement.
A can pool callers. Use no direct-path, hearing or identity assumption.

Base is the median B third gap among 25 nearest training rows by
summed absolute differences of the opening two gaps, CSV row ties.
If A4 arrived ≥20 ms before B3 and no A prefix mark through A4
has a competing click within 2 ms by B3, use the ratio A third gap
over its first-two mean, clipped to [0.25,2]. Move one quarter
toward that ratio times B's opening mean. Otherwise keep base.
Cap forecasts and target at 500 ms. Compare against a quarter step
using instead the median clipped ratio of those same 25 training
neighbors in precisely the same slots. Also rotate usable A ratios
through every nonzero offset within recording, singleton unchanged.

## Decision

Mean absolute error in ms within each date, then equal dates. Need
30 updates total and at least five on each date. Retire transfer
if adequate and saving over base below 1 ms or either ratio control
ties or beats the update. A lead requires gains over base on each
date, after excluding target collisions and after replacing 140b,
and positive savings over both controls after dropping any date.
Otherwise unresolved. Show counterexamples and reuse. Check 0, 50,
100 and 200 ms guards. Independently rebuild windows and errors.

Can one common setting help on every date? As a diagnostic, bound
the largest minimum per-date saving over base across all nonnegative
common guards and weights in [0,1]. Enumerate distinct lead sets.
Within each piece of linear loss check endpoints and intersections
of the date gains. Compare to separately optimized date ceilings and
the equal-date ceiling. This is a hindsight bound. Keep #384 and the
frozen transfer verdict regardless of the answer.

## After recording the original transfer

April has only four updates. They all improved despite an almost
equal gain under local rotations. May 23 has zero individual ceiling.
The test is underpowered under the frozen decision. Diagnose whether
the actual A helped relative to other cues. Keep update slots fixed
and compare each ratio with every other available update ratio on
the same date, weighting source slots equally. For April enumerate
all 24 assignments and count those matching or beating the actual
error and those improving all four cases. Also give every date the
same quarter step toward B's own opening mean (ratio one) as a check
on pace alone. These are descriptive controls. Keep training, baseline,
timing and primary decision unchanged.
