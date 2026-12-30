# Can we do it without the sheet?

29 December 2026 UTC after [the endpoint experiment](plan.md) and its
[measurement audit](audit-plan.md). The five-point comparison failed
against span. Forecasting a later pulse given two hand marks can flatter
even a very simple guess. Here we strip both hand marks and ask whether
**any** of the S01 clocks anticipates pressure, and whether order matters.
Spurious launches count at full cost. Prior studies include
[the online level and pause test](../s04-s62r-causal-first-click/results.md)
and [our check of coincident sounds](../ble-missing-middle/replay-isolated.md).
We do not grade against a human decision to mark a beginning. We will
separately report their overlap. This is exploratory reanalysis in every
panel. No parameter tuning, reserved outcomes or future animal behavior.

## Recordings

* The same 27 May and 33 Remote channel-one files, still all audio from
  each, no exclusions of individual rows, no worksheet access in the
  sound pass. Multiple file views of the same encounter can recur.
* Separate diagnostics on the 219 stereo [WhAM](../../SOURCES.md#s07-wham-clips)
  clips 1204–1422 pinned [here](../stereo-caller-label.sha256), channel 1.
  Clips centered on annotations, one known day 061 in 2015, possibly
  repeated views. The 061 tags are excluded from training. No score
  uses the filename, recording duration or its position within the clip
  as a feature. Boundary effects remain, so account for all truncated
  issues. Test channel 2 from the **same** issues.
* A deliberately different situation. All three raw 256 kHz
  [Mauritius sparring files](../../SOURCES.md#s130-mauritius-sparring)
  [pinned here](../optical-times/inputs.sha256), one encounter.
  Use first channel, check second and fifth channels on the same issues.
  No optical or acoustic labels. No claim these are codas.
* Use the original manifests and `inventory.py` checks on the audio and
  S01. Other voices, noise, echoes and clicks far into a bout all count.

## Issuing without endpoints

1. Make consecutive one-ms frames aligned at recording start. Frame q
   has the energy at its centre q+.5 ms, defined as in the original plan,
   requiring the preceding sample. Drop frame zero and the fractional
   tail. Inspect the centre q when frame q+4 ends. All quantities are
   available by then. Require a maximum against four frames each side,
   resolving ties in favor of the earliest. Its energy must be at least
   16 times the median on frames q−120 to q−21 inclusive (floor median
   at one). Suppress candidates fewer than 25 ms after the last **kept**
   peak, regardless of amplitude. No rescan or resetting using clip end.
2. On each kept peak, consider it and the preceding two **consecutive**
   kept peaks. Require both gaps ≤500 ms and weakest energy ≥4 times
   the noise estimate at their first peak. Keep every such triple,
   including overlaps. Issue all six frozen S01 forecasts 4.5 ms after
   peak three using only the two frame gaps. No timing supplied by
   annotations. No choice from multiple predictions on one trigger.
3. Score each issued triple with at least 510 ms after peak three.
   Separately tally those lacking that much future. Primary scoring on
   May and Remote additionally requires 510 ms before peak one for
   the backward control. Include **all** with future coverage as a
   sensitivity and on WhAM and Mauritius. Use the same native-sample
   energy scan and same contrast, 12 ms tolerance and 30 ms flanks as
   before. For a witness channel, use exactly the same windows and times,
   including the first peak's noise grid but set N and L on the witness
   channel itself, L at the three frame centres. Keep even weak witnesses.
   Reversal, shifted controls and low thresholds can score on unrelated
   trains. Count central hits separately.

## Comparisons

Keep equal May dates and pooled Remote. Use the same .05 gain, each
day positive, Remote key omission positive and positive gain after
backward subtraction as in the first test for O over each of U, M, C, L
and R. For **absolute** forecasting replace the rival by the constant
zero score, same four requirements, and apply to each clock separately.
Show central hit rates and disjoint O vs M wins as diagnostics. A rival
can beat another one simply by being less bad. Interpret a positive
absolute claim only if the flank and backward controls both allow it.
Known activity patterns and detector effects can still explain it.

After writing the issue log, near a previously admitted triple if all
three times are within 3 ms of its selected peaks in the same file.
Count matching issues and matched original rows separately. Repeat
with **only** the two endpoints. Show off-triple gains. These
strata are retrospective and cannot change the verdict. Check
arbitrary prefix truncations exactly and check selected events with
a separate, sample-by-sample calculation. Include raw summaries and
every miss or truncation in the respective denominators.
