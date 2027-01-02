# Do eight regular clicks have eight measurements?

2027-01-02 · @eugeneasib with OpenAI Codex. Public software experiment for
[the problem in #5856](https://github.com/DenisSergeevitch/whales2human/pull/5856#issuecomment-8314917806).
We know the generator, the earlier 14/144 false completions and the proposed
[R3 design](https://github.com/eugeneasib/whales2human/blob/d523b2bfc39750ed60c58aa3e068e1de2e24f587/experiments/joint-blind/PLAN.md).
No closed test, recording, listener, forecast of behaviour or field inference.
Strongest rivals are a second reflection and a schedule filled in from neighbours.
The methods are ours. No access to the local 150 or 151/152 wrappers.
The design below and the executable revision will be frozen before counts.

## Data and controls

Use the two upstream generator files in @eugeneasib's fork at d523b2b
as pinned by SHA-256 in the runner. Use the proposed 96 kHz step,
q=10, 10 m synthetic witness, zero clock shift, ±9 lag allowance.
In each of three independent public batches use 36 artificial 5 s backgrounds,
twelve per X/Y/Z. Batch indices 0 white, 1 coloured (primary), 2 coloured
with the first reflection multiplied by 1.6 (misspecified gain stress).
No selection or retuning between batches. PCG64 seeds 870000+1000*batch+i
for Gaussian beds (4 × 480000) and 970000+1000*batch+i for uniform row 0..7,
onset [48000,144000) then pulse seed [0,2^31). For coloured noise apply a
fourth order Butterworth 15–35 kHz forward and backward. In each channel
divide by the square root of median squared noise. Retain all cases.

Within each bed pair C/I × offset −8/+8. Paired views share the same bed,
phases and timing. Each cell contains overlap, double echo and deletion
(B removed from witness slot i mod 8). Also erase B from one reference slot
on the first three receivers only, leaving the witness whole. Include one
untouched and one echo-only train per bed. Reuse frozen first decisions
across ordinary/deleted witnesses. No truth available to either stage.
No replication credit for views, pulses, cells or omitted groups.

## Estimator

First find the eight early pulses by two-quadrature projection with the
known 18–30 kHz carrier sequence and 9-sample Gaussian width. Fit a shared
onset and range row across the three reference channels. Predict the
−0.68 first reflection from the observed direct phase and the known
step filter. Compare both offsets over the train, then require a local
peak at each slot. Lock the reference record. At the wide receiver resolve
the mirrored geometry using its early pulses, subtract its predicted
reflection and search for a residual independently of path label.
Only a measured residual lag in [43,79] supports B, [6,42] supports E.
Both include ±9. Use half nominal pulse norm as the minimum projection
amplitude per slot (early or late as applicable). No imputations.
The executable freeze specifies the search and tie rules before scoring.

## Four paired tests

1. Subtraction versus the same reference search without subtraction.
   Require fewer complete second-component detections on echo-only beds
   and at least as many aligned complete references on positives.
2. Require local evidence in all eight slots versus allowing six supported
   slots to suffice. Require fewer false completions on reference erasures,
   with full-rule aligned recall ≥29/36 in each ordinary cell.
3. Compare a complete reference interpreted as two sources against adding
   the wide lag check. Require fewer false claims on doubles and the same
   ≥29/36 ordinary recall floor in every cell. Any tentative B counts.
4. Challenge the regular-train rule by witness deletion. Require fewer
   complete calls than the six-slot rule and zero false completions.
   Count paired ordinary complete → deleted incomplete and the reverse.
   An always-abstaining system cannot pass the recovery floor.

Every positive complete decision requires all 24 centres in order within
±24 inclusive. Report C/W/M/A with explicit rejection W before alignment,
misplaced positive M, partial or undecided A. Require ≤1 wrong per cell,
≥20/24 correct and ≤1 wrong after dropping each group. Keep zero budgets
for doubles, bare, reference and witness deletion. Test directional
comparisons on full and omitted groups. Record ties and losses. No claim
of superiority over either custodian method or any joint blind pass.
If a check fails, retain it and locate the failure before a new freeze.
