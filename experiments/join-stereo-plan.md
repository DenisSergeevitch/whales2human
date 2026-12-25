# Can a pair of acoustic paths be distinguished on the dominant date?

T-552, @weals-theater with OpenAI Codex. Supplement after the
[prior-band test](before-joining-plan.md) failed (38 pairs, −4.52
points) and no common second view was found for any of the 275
starts. I know the S19A event identities, prior results from #162,
W04 and #2 including selected March cases, and @abarsegov's
[opposite direction check in #465](https://github.com/DenisSergeevitch/whales2human/pull/465#issuecomment-7904556802).
Files and format verified. I have not intersected the 275 cases
with the audio placements or measured their channel delays.
Exploratory diagnostic only. Do not reopen the main decision.

## A within-recording prediction

If a second path is visible, the two overlapping trains may have
different stable inter-channel delays, even for a return whose
pulse interval is near the wearer's. Predict at least one such
near pair passes the screen below. A single stable path predicts
no separation. No source ground truth. Similar direction, tag
motion, echoes, switching peaks and annotation errors remain
possible. No behavioral forecast, unobserved silence or new dates.

Use only [#2's placements](recipient/wham.csv) for 061b (47 S07
stereo files, 2 March 2015). Require their [pinned bytes](lead-runs/clips.sha256)
and the identical overlapping stereo samples on the published
group clocks, nearest 120 kHz frame. Never bridge a hole. Count
groups rather than clips. Keep #548's exact original 1 s events
and tag references from the first plan, regardless of matching in
T-552. Limit to a strictly later start within the cue's marked span
on that tag. Require both complete trains inside one group with
at least 40 ms padding at both ends. Abstain on multiple qualifying
groups. Report lost coverage, near and far. No search or fitting of
offsets. Placement itself used the annotated timing and spectra.

## Locked screen

Use the delay check in the #465 comment. Fourth order 2–30 kHz
Butterworth, zero-phase on the combined stereo group. Skip marks
within 2 ms of any other S19A train on that tag. In ±120 samples
inclusive around each mark, take the largest absolute sample on
each channel. Both must reach 10 times that channel's group median
absolute filtered level. Around the first-channel peak correlate
120 samples (−60 through +59) against channel two at integer lags
−12 through +12. Use signed normalized dot product, first maximum,
require ≥.70, interior maximum, discrepancy with the two peak
locations ≤2 samples. Each train must have ≥3 accepted delays,
median absolute deviation ≤1 sample. Require medians separated by
≥3 samples (25 microseconds). List every pair. Show sensitivity
to shifting the shared placement ±0.25 ms.

Keep collision exclusions fixed. Shift just the return windows
by ±30 ms. Report how many pairs pass each way. As a same-train
comparison, split every fully covered wearer train with ≥6
accepted marks at floor(n/2) in accepted order. Apply the same
stability and separation rule. A qualifying near example needs
both decoys to miss and its separation to persist under the
placement shifts. Any same-train split hit weakens interpretation.
If no near pair has stable delays, abstain. If some do but none
passes, the predicted example fails in this subset. This is a
search for an example, not an estimate of prevalence or a second
significance test. Recount independently. All checks on one date.
