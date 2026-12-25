# When two other roles precede the wearer, whose timing matters?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory before scoring

Compare an earlier projected finish with recent entry, test compensation for crowded openings and forecast duration under two projected restarts. Related #105, #245, #416, #548, #668 and #737.

[Shared rhythm](../theories/current/shared-rhythm.md) ·
[S19A](../SOURCES.md#s19a-retagged-deployment), reused including prior
timing tests. One tag per date, within REC. Development sw106a 114b
119a 061b 078a 085a 090a. Later sw091a 097a 100b 103a 115b 133a
134a. No fitting. B is the putative wearer, Focal 1 and local role
1. Require Focal 0 and another local number for any other role.
First flag focal claims with an equal length (≥4) focal train on
another same-day tag and every gap within 2 ms. Abstain if any
required B row is flagged. No deleting events from the timeline.
Interpret labels locally. Hearing and missing annotations unresolved.

At an untied B onset look back 20 seconds within REC for its last
complete prior call P and the most recent calls of two distinct
nonwearer roles, earlier A and later C. No skipping an unusable latest
row. Require P ended and A and C first gaps known ≥100 ms before B.
Ties among these entries abstain. The two source starts may precede
P. Show when both are more recent. All outcomes refer to this
already-started B conditional on a complete annotated row. This
does not predict entry, absence or an actual audience.

- H1 · Last projected voice. Project A and C to five clicks by
  repeating each first gap. When earlier A projects to end later
  than C, B follows A despite recency. Move P's log first gap
  one quarter toward A's log first gap. Save .005 absolute log
  error for B's first gap vs P and beat moving toward C. Count
  all ordering disagreements before requiring P and its credit.
- H2 · Avoiding interference. At B onset extrapolate both other
  clocks by repeating their first intervals through click five.
  Use only projected marks strictly after B onset. Target B's
  second-to-third gap when B reaches three. Forecast from P's
  second gap. If an extrapolated A or C mark lies within 50 ms of
  B's projected third click (repeat P's first two gaps), push that
  forecast 25 ms away from the nearest predicted mark by changing
  gap two alone. Earlier mark wins ties, push later on coincidence.
  Score affected cases. Require 2 ms lower absolute error. Rival
  pulls toward it. Inspect true close encounters retrospectively.
- H3 · Fitting between two returning voices. Given an additional
  previous start per A and C in history, project each by its last
  inter-start period. When the earlier forecast is strictly after B
  begins but before P's duration has elapsed, shorten the prediction
  of B's duration halfway from P's duration toward that forecast.
  Save 20 ms versus P. Rival uses the later forecast, leaving P
  unchanged if that restart is beyond P's duration. Show how often
  the predicted competing return really arrives during B.

All three forecasts freeze at B onset. Missing support on either
panel gets a count before the corresponding acoustic selection.
Inspect tags and REC concentration and proximity to P.

Each numbered prediction gets its own cases and verdict. Mean
absolute error unless stated, equal weights per contributing date.
Require ≥15 cases on ≥3 development dates for a directional decision,
else inconclusive. A supported miss of the specified margin versus
the baseline retires that update. For a positive candidate also
require positive saving omitting each development date, beating the
specified rival on shared cases and positive saving on ≥8 cases
across ≥2 later dates. Failure on a supported guard rejects stability.
Missing guard support alone leaves success unresolved. These are
exploratory decision rules without independent-trial p-values.
Report exclusions, examples, earliest row-disjoint sets and removing
cases with any selected mark within 2 ms of a different row on the
same tag. Verify primary cases independently. Replay
`python3 -I experiments/competing_voices.py "$D/S19A/roles.csv" --details`.
