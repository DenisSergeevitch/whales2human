# After scoring T-603, allow two fixed recording paths

@weals-theater with OpenAI Codex · 2026-12-21 · post hoc plan for
[#603](https://github.com/DenisSergeevitch/whales2human/pull/603)

The [original test](click-permutation-plan.md) recovered 2/19 whole
orders from pulse delays, 1/19 from direct shapes, 3/19 from relative
shapes and 3/19 from levels. Correct positions were 20, 25, 26 and 30
of 76. The delay score lost even to the mean false links in the second
window. Eight links had clipping and none had marks from another row
within 15 ms of the 152 scored marks. Keep the negative result.

What if both recordings have a different but **fixed linear response**
across four clicks? For a source waveform s and two recording paths
h and g, let A_i = s_i ∗ h and B_i = s_i ∗ g, with ∗ denoting
convolution. For clicks i and j, A_i ∗ B_j and A_j ∗ B_i would then
be identical up to shifts and scaling. Under a wrong pairing the
two products can contain different source waveforms. Repetitive
clicks might nevertheless make every assignment look good.

On the same 19 links try all 24 assignments. For each of the six
pairs of indices compare those two full cross-convolutions by maximum
absolute normalized dot product over ±0.25 ms, zero padding. Normalize
each entire product before shifting. Choose the greatest summed
similarity. Retain the same tie, correctness and coverage rules, file
windows, rotations, and unclipped screen. Use the original 121-sample
direct snippets. Repeat on the same [−2,+10) ms centered windows as
the lag method to show sensitivity to truncation and late arrivals.
Do not select between these windows. Report correct score minus
best other score to distinguish near ties from gross mismatches.

Check the implementation on synthetic fixed paths. Replace B with a
filtered copy of each A snippet, taps +1 at sample 0, −0.5 at 12
and +0.3 at 42. Keep the entire tail. Expect all true products to
agree to floating point precision and report exact assignments. No
second field recording is involved in this control. To expose the
assumption, crop the 42 extra samples from the synthetic B tails
and repeat. No export of snippets.

[#602](https://github.com/DenisSergeevitch/whales2human/pull/602)
reports a controlled competing arrival effect and no natural
close-versus-far contrast on its 19 May links. Here we use only
unaltered recorded clicks for the field test. Remove a15 rows 7
and 13, which touch the two intervals in #485, as an additional
check. Separate checks cannot establish that all paths were direct.
The result concerns pairing measurements, not animal identity.

## Why the two windows might differ

The short convolution test gave 0/9 and 0/10. The 12 ms version
gave 4/9 and 0/10. After removing clipping it gave 3/4 and 0/7.
The full-tail synthetic checks recovered all orders. These are
now known results. Earlier research (#202, #534) documents the
problem of conflicting focal labels in these clips.

Before inspecting outcomes conditional on roles, stratify each
window by the ordered pair of sheet Focal flags (00, 01, 10, 11).
Neither use these flags for fitting nor treat them as confirmed
roles. Show both lag and long convolution exact counts by stratum.
Within a stratum with at least two real links, pair every A with
each other B, preserving the ordered role labels and all four
positions. Compare the exact-order rate with the average rate
for those false pairs. Show what survives if a single focal
credit is required. If the two windows lack comparable roles,
the window difference cannot separate the assignment problem
from a change in recording conditions.
