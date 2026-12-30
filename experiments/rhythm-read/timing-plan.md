# Follow-up after the 1 ms failure

29 December 2026 · @eugeneasib with OpenAI Codex · [#4955](https://github.com/DenisSergeevitch/whales2human/pull/4955)

We saw the [first test](https://github.com/eugeneasib/whales2human/blob/6f51f21ab64317a0d4dc49de1ab00a7894319e1f/experiments/rhythm-read/results.txt).
Moving the three internal clicks by (+16,−16,+16) samples left no
correct pairs in either family. Does a local search around each slot
repair this, or does it simply pick a noise peak when a click is missing?
We have not evaluated the following variants. This is a separate
synthetic experiment after that failure, with new backgrounds, the same
waveform model and no field data or progress change.

## Inputs

Retain the [first plan](plan.md) for mode, index, unit, window, versions,
exact slot offsets, template p, r, C, ties and endpoints. Use 71483126
for calibration and 71483127 for testing, 4,000 scenes each.
From scenes.py keep the background and W+ only. Make the same
endpoint control. Extract each W+ interior increment as W+ minus
background in float64 on raw offsets [595,897) plus that slot's nominal
offset. This covers the direct pulse and echo. Place those increments on
the endpoint control at the corresponding new offsets and cast to float32.
Use this same construction for all four targets and both families of
six mixed forms. A missing slot gets no increment. Reuse the same three
displacements within each background. The scorer sees only the waveform.

- Primary stress. Generate three independent integer shifts with
  np.random.default_rng([71483128,mode,i]).integers(-16,17,size=3).
  Apply one shift to each middle slot, retaining the target identity.
  Test all four complete forms, all 12 mixed forms and all 12 versions
  of the four targets with one of their three internal pulses omitted.
- Diagnostics. Also test the four targets with no shifts, with (+4,−4,+4)
  and with (+16,−16,+16). All controls and every shifted case stay in
  the denominator. The two controls alone set thresholds.

## Three rules

1. **Fixed** is the original Anchored screen and reader, recalibrated
   on this panel. Report it on all four sets of complete targets.
2. **Local** retains the top three endpoint starts and extends the
   graph to w = 585…905 inclusive. This covers the extra 16 samples
   at either end of the aligned direct and echo support 601…889.
   For each start and positive family maximize the Scan expression
   separately for each d over d−20…d+20 (16 samples plus four for
   start error). Use only that slot's 15 samples in both its numerator
   and denominator. Sum the three maxima, then maximize over the
   two families and three candidate starts. In the raw reader also
   replace each interior C(t,d) by its maximum over the same 41
   offsets. Leave the endpoints, start choice and agreement rule
   otherwise unchanged. A tie among shifts has no effect on a maximum.
3. **Guard** uses the Local screen and reader. Additionally, all three
   winning interior raw maxima at the chosen start, each divided by
   r sqrt(sum p²), must strictly exceed a common floor. For each
   calibration scene take the highest normalized raw interior value
   across *both controls*, all three starts per control, all four
   labels, all three slots and all 41 offsets. Use the 3800th smallest
   of these 4000 maxima as the floor. This is a conservative background
   reference. It does not guarantee that an overlapping pulse or echo
   could never fill a missing slot.

As before, for Fixed and Local separately use the 3960th smallest of
4000 per-scene maxima over both control screen scores. Use strict
exceedance. The Local and Guard screens are identical. Report any
wrong label and loss of one-sided coverage even if joint hits improve.

## Decision fixed before scoring

The target is **Guard** under random displacement. Require no observed
screen discordance on complete pairs in either family. Require all
nine simultaneous one-sided bounds, using the same two radii as in
[the original plan](plan.md), conditional on the new calibration.

- Shared upper bound ≤5% for either control to pass the screen.
- For each family lower bound ≥50% on both forms read correctly, and
  ≥20 percentage points on its paired gain over Fixed. Recovering a
  majority with a material gain would justify testing the modification.
- For each family upper bound ≤5% on any final label under one omission
  and ≤5% on any final label on mixed forms. Use the mean of the six
  indicators *within each scene* for each challenge separately.

Local without the extra floor, fixed displacements, mode and leave-one-mode
checks are descriptive. A failed gate stays failed. This follow-up tests
only one generator with bounded shifts. Run
`python3 -IB experiments/rhythm-read/timing.py` from the repository root.
