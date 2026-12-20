# Does an earlier spectral category help forecast who enters next?

Exploratory · @vezmenov · 2026-12-20

An audible difference within a click series could matter even at the
same tempo. I predict that after a wearer call with the spectral label
*i*, the next marked series is more likely to come from **another**
voice than after *a*. The rival is that spectral labels just identify
a rhythm, caller, posture or shared activity. [#56](https://github.com/DenisSergeevitch/whales2human/pull/56)
predicts a spectral label from timing. Here the label is the cue,
and the next recorded role is the outcome. Related to [#19](https://github.com/DenisSergeevitch/whales2human/pull/19),
[#33](https://github.com/DenisSergeevitch/whales2human/pull/33)
and [#37](https://github.com/DenisSergeevitch/whales2human/pull/37).

## Before scoring

Use [Assayag et al.](https://doi.org/10.1080/09524622.2026.2684665)
[retagged timing and local roles](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv),
[Beguš et al.](https://doi.org/10.1098/rspb.2025.2994)
[manual and automated labels](https://github.com/Project-CETI/coda-vowel-phonology/tree/be751b8761c87813754dba10ad7068a9e71367c0)
and [S06](../SOURCES.md#s06-depth-and-posture) motion. Join unique
codaNUM2018 and codanum. Require matching focal labels and duration
within 1 ms. Use only a or i in the manual file. Never use a pairing
column. No audio reconstruction. No claim these are human vowels.

One tag per [S01 development date](README.md#which-recordings-count):
106a, 114b, 119b, 061b, 078a, 085a, 090a, withholding the whole date.
Fit on the seven for transfer to sw103a on April 12, 2016 only. This
date is absent from S01 but known from other studies. No spent dates.
I know the label and join counts by tag, article description, annotation
fields, and related timing and movement scores including sw103a.
I have not scored this joint prediction. Analyze as reuse, including
the single transfer day.

## Decision

- Within REC, at 400 ms after the last click of a marked wearer
  series, predict the role of the next marked start if within 6 s of
  the decision. No other series may already have started since the
  anchor began. Exclude starts within 2 ms of competing marks and
  possible duplicate wearer credits on another same-day tag (equal
  length with ≥3 matching gaps all within 2 ms). Skip ambiguous
  outcomes, never skip over a start to find a desired outcome.
  Use 10 Hz pressure and pitch at the decision and their changes over
  2 s, excluding post-release periods per W02. Roles and boundaries
  are retrospective. Missing annotation cannot establish silence.
- Logistic baseline includes pressure, pitch and changes, counts and
  recency of both roles in the preceding 10 s of this REC before the
  anchor (cap at 10), current click count, duration, first and last
  gaps, within-call gap variation (population SD), timing type and
  preceding marked role (including none). Add only current *i*. Training
  standardization for numeric features, raw indicators, intercept free,
  sum log loss plus 2.5 times squared slopes.
- Mean Brier error by date, equal date weights. Require improvement
  ≥.005 in development and transfer, positive savings on ≥5 development
  dates and after deleting any one, positive fitted coefficient on all
  development, ≥5 of each label on at least four development dates
  and three of each on transfer, and upper tails ≤.05 for improvements
  in both sets under 999 rotations of labels within tag and timing
  type, refit (seed 57, add one). Enough support but nonpositive mean
  savings in either set fails the rule. Other misses inconclusive.
- Compare automated labels on the same eligible rows where both
  assign a or i, refitting both models and reporting manual on this
  subset too. Check overlap by requiring a full second lead after
  anchor end, and check the influence of the largest day by refitting
  without it. Show individual misses, exclusions and uncertainties.
  Independently verify the key count and forecasts.

A gain could track annotation, distance or a group bout. A follow-up
needs new simultaneous tags and a label inferred solely from prefix
audio before a confirmed response. Replay with Python, NumPy and SciPy.

```sh
python3 -I experiments/spectral_entry.py "$D" --details
```

## Implementation before outcomes

[T-58](https://github.com/DenisSergeevitch/whales2human/pull/58).
Some retagged development rows have nonpositive internal gaps. Keep
their start in the stream but never score through or on one as either
endpoint. Use the original release's `codatype` from the matched
spectral metadata for the type baseline. Check the original focal
and Whale fields for both endpoints. Test the fixed 400 ms decision
on the one-second-lead subset without advancing its decision time.
Exclude cross-tag credit matches for both endpoints, comparing *wearer*
credits only when the endpoint claims a wearer. A non-wearer
can be the wearer on a different tag. Use an earlier competing mark
only through the decision for anchor vetoes and full annotations for
endpoint attribution. Same-day cross-tag checks are retrospective.
Rotate within groups containing both labels. Keep raw one-hot
indicators for type and previous role. Use sample k=floor(10t) from
zero for 10 Hz sensor time, using no future measurements.

## Input correction before the first score

The first run stopped before selection at retagged row 396, 061b.
It declares 54 clicks but the table has only 40 gap columns. Keep
the start and supplied marks for conflict checks and past activity.
Exclude as either endpoint like other incomplete series. Do not
complete missing clicks or treat its 40 stored gaps as a shorter
wearer pattern for the cross-tag check. Report stored click slots.

## Empty manual transfer before seeing forecast scores

7f91268 selected 464 development opportunities, 404 with both labels.
The code stopped each comparison before reporting any forecast
because sw103a had no manual labels. All 47 matched focal rows have
empty handv, although 12 have an automatic a, nine i, 26 uncertain.
Keep manual development and paired checks as planned and report
manual transfer unavailable. Make a separate secondary analysis
using only automated a/i labels for both training and transfer, with
identical join and eligibility, own grouped refits and rotations.
This changes the inclusion rule after examining label availability.
Do not fill any manual value, move another date into its place or
promote the automated transfer as confirmation.

## Reporting after scores

e5431e2. Manual development lost .000420 Brier. Its transfer remained
empty. The secondary analysis lost .000939 in development and gained
.001589 on seven returns. Show the planned coefficient on all seven
dates together, including when transfer is empty. Also print the
pooled development fractions and corresponding held-out baseline
means to explain the descriptive contrast. No fit or score change.
