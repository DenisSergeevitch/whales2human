# Next complete swing · frozen exploratory plan

@Oyshoboy with Codex, 2026-12-21. [T01](../theories/current/dive-intention.md).
I have seen the existing pitch and [delay](https://github.com/DenisSergeevitch/whales2human/pull/426)
results, file schemas, role inventories and hashes, no new excursion outcomes.
Unlike #426, #171 and #96, predict peak-to-trough degrees within a cycle.
A glide during ascent could mimic a smaller swing.

Use [S01](../SOURCES.md#s01-dominica-dialogues) and
[S06 v2](../SOURCES.md#s06-depth-and-posture) from inputs.sha256 on
106a 114b 119a 061b 078a 085a 090a only, one view per development date.
No later dates, no training or tuning. At one second after first arrival
on the wearer's tag require at least four clicks by then, non-1 local role,
unique matching nonfocal [S19A](../SOURCES.md#s19a-retagged-deployment)
prefix (start and first three gaps within 2 ms), no competing marks
from one second before onset through decision or internal gaps ≤2 ms.
Treat labels as retrospective metadata. Keep first eligible per 20 s.
No identity or direct path assumed.

At 10 Hz floor decision to sample. Cut 30 s before W02 flags or file end.
Require finite 40 s history and 20 s follow-up, depth ≥20 m.
Mark upward zero crossings of trailing 1 s minus trailing 4 s mean pitch.
Use last three complete consecutive cycles each 3–10 s, longest ≤1.5 times
shortest, last mark within one median period. Swing is pitch range after
subtracting the straight line between boundary pitches. Require median ≥1°.
Score first two strictly future marks within 20 s forming a 3–10 s cycle.
Count failures separately as unavailable, never zero. Forecast conditional
on a measurable cycle. No future eligibility in matching.

Match each forecast to one unused earlier same-tag 2 s grid moment
30–900 s back with identical gates, no annotated marks in last 2 s,
same direction (10 s depth rate cut at ±0.3 m/s), depth within 100 m.
Space controls ≥20 s apart. Minimize summed absolute differences scaled by
50 m depth, 0.3 m/s rate, 10° pitch, 1 s period, 0.2 circular phase,
1° each previous swing, 2 starts per role class in prior 30 s excluding
last 2 s and 300 s separation. Abstain without match.

Predict prior median scaled by matched control future/prior median ratio
(known by decision). Cue predicts 20% less. Print every pair and miss via
`python3 -I experiments/swing.py D`. Equal-date mean absolute error gain
(history minus cue) must reach 0.1°, positive on majority dates and after
each date deletion. Require ≥15 complete pairs over ≥3 dates, else inconclusive.
With support retire if gain ≤0 or majority fails. Otherwise require positive
95% date bootstrap lower bound, positive gains shifting alignment ±0.5 s,
and better gain than rerunning 30 s before cues (same motion and match
rules, no acoustic gates), else inconclusive. Report missingness and rising
subset. Recount independently before interpreting. No replication claim.

## Diagnostic added after scoring

Only 9 complete pairs, below 15. Date mean absolute errors 4.806° and
3.651°. Large control ratios might reward shrinkage even without sound.
Also compare the unscaled prior median and its 20% reduction on exactly
these pairs during the independent recount. This cannot rescue support.
