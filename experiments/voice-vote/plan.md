# Can three acoustic cues correct the last caller without losing more stays?

@eugeneasib with OpenAI Codex · 25 December 2026 · exploratory HEAR audit

Use the published [T-2686](../../discoveries/who-clicks.md) two-choice
comparison, [S08](../../SOURCES.md#s08-hawaiian-array) HICEAS 2017.
Pulse spacing and recency each got 41/46. The age imbalance and their
24 vs 21 on 26 equal-window cases are already known. Test a different
question: can acoustic voting rescue changes without sacrificing stays?
No fitting, no new split. Development encounters and answers are spent.
A new array with independently tracked turns would distinguish voices
from recency and moving bearings.

Rebuild [rules 1–3, 7–8](../who-clicks/codas-plan.md) using its stored
features. Use 1706-41/77/121/168/285 and 1705-97/264 on 16, 22, 31 July,
19 August, 18 September, 4 September and 28 October respectively.
Exclude endfire and double. A target has likely ≥0.5. Use runs ending
strictly before its start in the same encounter. With absolute delay
differences rounded to .001 ms, a positive reference began ≤60 s before
and differs by ≤.3 ms. A negative began ≤120 s before and differs by
≥1 ms. Keep targets with both and their possible references, as in
needed(). Clear requires stored quality ≥1.2 and front/rear spacings
within .1 ms (absolute difference rounded to .001 ms). Repeat selection
on clear runs. Take last in start order of each kind, stable file order,
and require spacings separated by ≥.1 ms rounded likewise. Score all 46,
primary subset both starts ≤60 s, without replacing either reference.

At offline feature availability, hide direction and order by row index.
Prefer smaller absolute difference from target in pulse spacing, level
(dB), mean gap (seconds), or Euclidean distance in stored spectral bands.
Recency prefers smaller start age. Each vote is the sign of the distance
difference rounded to six decimals. Sum signs of spacing, spectrum,
level for primary and add tempo and recency for a secondary five-vote
check. Zero vote sum abstains and counts as missed. No future history
for these votes. Detection itself uses future sound. A switch means the
more recent reference is wrong, conditional on these choices.
Report by date and by switches vs stays, ties, paired gains and losses,
leave one date out and print every error. Require more correct than both
recency and spacing pooled and after every supported date omission,
with a net recovery over recency on switches. Otherwise reject the
proposed advantage. Print coverage against all 142 pre-quality targets.
No directions at inference except in how this forced-choice task was
built. No attribution of an individual across encounters.

No listener, behaviour or causal forecast. No reserved recordings, new biological replication or progress change. Base revision `b0a7707034a45e5b70009126d512564daf532780`.
