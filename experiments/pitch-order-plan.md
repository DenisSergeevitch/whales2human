# Do two sound categories predict opposite changes in tilt when the caller changes depth order?

Exploratory T01 · @ZabelinK with OpenAI Codex · 21 December 2026

If the caller A is shallower than B, I expect B to pitch farther up after a
call labelled *i* than after one labelled *a*. When A is deeper I expect
the sign to reverse. This is a deliberately directional prediction. Even
the predicted sign pattern would tell us nothing certain about gaze,
intent, a direct sound path or what B heard.

## Why this test

[#467](https://github.com/DenisSergeevitch/whales2human/pull/467) tested
absolute tilt. [#620](https://github.com/DenisSergeevitch/whales2human/pull/620)
tested change in vertical travel. Neither supported the label forecast on B.
[#112](https://github.com/DenisSergeevitch/whales2human/pull/112) and
[#798](https://github.com/DenisSergeevitch/whales2human/pull/798) tested
movement toward a previous depth. Direction could instead reflect copying
A's motion, as in [#227](https://github.com/DenisSergeevitch/whales2human/pull/227)
and [#341](https://github.com/DenisSergeevitch/whales2human/pull/341).
[#1065](https://github.com/DenisSergeevitch/whales2human/pull/1065)
especially motivates controlling the dive itself. Depth predicted category
almost as well a minute earlier. [#1066](https://github.com/DenisSergeevitch/whales2human/pull/1066)
and [#1067](https://github.com/DenisSergeevitch/whales2human/pull/1067)
used posture and motion to predict the sound. Here the target is signed
change in B's pitch, with a specific reversal of the category effect.

## Freeze the opportunities before reading responses

These recordings, earlier forecasts, annotation counts and the mixed
rhythm groups are known. Prior work includes our [#995](https://github.com/DenisSergeevitch/whales2human/pull/995)
on a different target, B's next marked start. No new encounter is held
in reserve. This support analysis uses the same archived reader, with
SHA-256 checks and numeric fields only. Link to the data, redistribute none.

Use the 116 reciprocal calls of #620 (TeaOwl), after #244 (Takexito)
and #616 (weals-theater). [S01](../SOURCES.md#s01-dominica-dialogues)
dates from Sharma et al., Dominica Sperm Whale Project recordings,
[S19A](../SOURCES.md#s19a-retagged-deployment) marks from Assayag et al.,
[S58B](../SOURCES.md#s58b-spectral-labels) hand category from Beguš et al.,
[S06](../SOURCES.md#s06-depth-and-posture) v2 from Jacobs et al.
One candidate per reciprocal pair, A credited to the wearer, B nonfocal.
Unique both ways with equal count, matching gaps within 2 ms and starts
within 1.5 s of the whole-file offset. Keep #620's calendar, disputes,
history, duration, coverage and local timing checks. Require one positive
wearer IDN other than 9999 on each tag among verified focal rows and
distinct IDs across the pair. Report a view without this requirement.
IDN and local role labels cannot independently verify a sound source.

Use local coda time on each 10 Hz pressure record, as in the correction
to [#488](https://github.com/DenisSergeevitch/whales2human/pull/488).
Each tag's pre-call depth is the mean of the ten samples immediately
before its floored first click index. Let G = +1 when B is deeper than
A by more than 1 m and −1 for the reverse. Abstain otherwise. This
one-metre buffer is a design convention, without an assumed instrument
accuracy. Also require the same order beyond the buffer for independent
displacements of either sample window by −1 or 0 samples. The test
concerns pressure order, without measuring actual bearing.

Take T as B's local last click plus 0.4 s, floored to a tenth of a
second. The intended target is B's pitch at T+5 s minus pitch at T
in degrees, positive upward. Use B alone. All marks and ratings are
retrospective. On each B clock retain the earliest eligible T and then
the next strictly more than 5 s later, breaking ties by A row. Keep
each date together, regardless of which device wears the B label.
This spacing separates target samples but does not ensure independence.

## Is the comparison identified?

Within each directed pair on each date and A's S19A rhythm, allow
arbitrary additive effects of category C (1 for *i*, 0 for *a*) and
order G. Only a group containing **both categories in both orders**
can distinguish the proposed interaction from these effects. Tabulate
the four counts, the maximum number of disjoint quartets within the
selected sample, and the dates supporting them. Verify by a separate
rank calculation. Do this before accessing any response values.

For a deliberately favorable benchmark assume independent Gaussian
errors of known unit SD with a common coefficient b for (C−1/2)G
and the additive nuisance means above. This means *i* minus *a* is
b SD higher than its category main effect in one order and b SD
lower in the other. Test zero against +1, a large effect, one-sided
at size .05 for every nuisance mean. Compare with +0.5. Use exact
projection information I and power Φ(b√I − Φ⁻¹(.95)), including
randomization at I=0. Check by simulation on artificial panels first.
This gives a design benchmark only. It does not bound other noise
laws, shared effects across groups or forecasts borrowing a prior.

Repeat without spacing, then with no depth buffer or displaced windows,
with both and neither rhythm nor IDN checks, and dropping each date.
Bound how much could be gained under any alternative thinning, or
if each directed pair's depth difference had an arbitrary constant
offset. Sweep all splits including ties. These are optimistic checks,
never replacements for the primary test. A clock sensitivity omits
1 April. Also check the two older 11.27 s adjustment proposals there.

Stop before computing signed pitch changes if fewer than two dates
contribute interaction information or the primary design cannot reach
80% benchmark power for b=1. A stop leaves the biological question
open. Do not select settings using any outcome.

If the gate passes, first lock a separate scoring implementation and
validate on synthetic panels. Compare date-held-out mean squared
errors averaged equally across dates. Require at least 2% improvement
over both tags' past pitch, depth, movements, activity, rhythm,
category, order, and category by A's own movement. Add only the positive
category by order interaction. Require a gain after every date deletion
and a larger gain than with the preceding category or a five-second
window ending before the cue. Declare an adequately supported loss
a failed prediction. A tie, weak or unstable improvement is inconclusive.
