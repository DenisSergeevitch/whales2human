# NEW · Will the submerged wearer return to the top 10 m?

@weals-theater with OpenAI Codex · 20 December 2026 · exploratory.
[W02](../discoveries/dive.md) timed the **caller**. Here a slower opening
assigned to another voice should increase the wearer's chance of a sustained
shallow visit in the next **three minutes**. A common dive phase and a rise
already in progress are strong rivals. This endpoint concerns the return
leg. [T01](../theories/current/dive-intention.md) and
[#1](https://github.com/DenisSergeevitch/whales2human/pull/1),
[#2](https://github.com/DenisSergeevitch/whales2human/pull/2),
[#14](https://github.com/DenisSergeevitch/whales2human/pull/14) and
[#30](https://github.com/DenisSergeevitch/whales2human/pull/30) address
departures or posture. I've seen those results, W02 including return times,
[F02](../theories/failed/descent-command.md), [F04](../theories/failed/dive-state.md),
[#21](https://github.com/DenisSergeevitch/whales2human/pull/21), schemas and
tempo counts. These dates were used before, including by our pitch study.
No scores yet for these return forecasts.

## Who is at risk?

- Use [S01](../SOURCES.md#s01-dominica-dialogues) and
  [S06 v2](../SOURCES.md#s06-depth-and-posture), [manifest](inputs.sha256),
  seven [development dates](README.md#which-recordings-count) only. Use
  #1's single view per day (106a, 114b, 119b, 061b, 078a, 085a, 090b).
  Repeat separately with the other most represented view by incoming
  five-click count where available. Keep whole dates together.
- Require local role >1 and first four positive intervals. Predict at
  click five on the wearer tag, using only the prefix, slow if its span
  is ≥500 ms. Reject another same-tag click within 2 ms of any of the five,
  a competing start within 100 ms of onset, or a same-tag prefix matching
  all gaps within 2 ms and starting within 1 s. Check only marks available
  by decision. Require unique nonfocal credit by tag, start and first four
  intervals (within 1 ms each) in [Assayag et al.](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  as retrospective quality control. Treat role 1 as presumed wearer.
  No independent identity, emission time, direct path or hearing assumed.
- W02 trailing pressure median, 10 Hz, floor clock, release cutoffs.
  Require depth >10 m from 5 s before first arrival through decision,
  complete 60 s of history before onset and 185 s pressure follow-up.
  A visit starts strictly after decision and by +180 s, requiring 50
  consecutive samples ≤10 m. This can miss brief visits. Keep the first
  eligible decision, then wait 185 s. Report all exclusions and misses.
- Flag a rise if 5 s upward speed reaches 0.2 m/s or trailing 1 s mean
  pitch reaches +5° at any sample from 5 s before onset to decision.
  Show how often this already holds by click one. Score all and challenge
  by removing flagged cases before spacing. No inference of initiation.

## Beat movement and local decoys

Baseline estimates return probability from histories on **other dates**
at 10 s grid points with depth >10 m for 5 s and full history/follow-up.
Use nearest 30 by Euclidean distance, one vote each with one added success
and failure. Fix units of distance in advance. At decision use log depth
(natural log, unit 1), trailing 5 and 30 s vertical speeds (0.5 m/s),
1 s mean pitch and its change over 5 s (15°), time continuously below
the 10 m boundary capped at 60 s (30 s) and log(1 + count) of wearer and
other annotated starts separately in 60 s before onset (unit 1). At grid
use grid time for both anchors. Annotation gaps cannot establish silence.
This grid avoids estimating rare outcomes from just a few annotated dives.

Double baseline odds after slow, halve after fast. Compare mean squared
probability error (Brier) averaged within date, then equally over scored
dates. Show forecasts, errors at 0.5, whole-date sign flips and each date
deleted with refitting. Rotate tempo among eligible pre-spacing openings
inside each tag's fixed 600 s bins, keeping selected times, 999 draws
including possible zero shifts (NumPy default_rng seed 20261220). Give
the plus-one tail and number of movable predictions. Repeat without any
other marks interleaving the first five clicks and with sensor times one
sample earlier. Report broad raw rates before spacing too.

Require ≥3 scored dates, ≥5 decisions per speed and returns on ≥2 dates.
Below this, inconclusive. Otherwise retire this fixed bet here for gain
(history Brier minus updated) <0.005. For a candidate also require positive
gain after each date deletion and in every challenge, ≥5 movable decisions
and rotation tail ≤0.05. Fragile gains stay open. No cutoff search.
Independently reconstruct primary locators and scores. Next seek new
paired recordings with clocks, unambiguous sources and both trajectories
before either whale turns.

```sh
python3 -I experiments/resurfacing.py "$D" --details
```

D holds the launch files under S01 and S06 and the extra CSV under
Assayag/roles.csv. Use NumPy and SciPy.
