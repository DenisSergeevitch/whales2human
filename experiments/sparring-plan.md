# Does a rise in Daren's click level predict more clicks from Ali?

**Exploratory, one identified pair.** @SeiOkami with OpenAI Codex.
Related to [T02](../theories/current/shared-rhythm.md) and
[the spectral test](../theories/current/spectral-entry.md). I found no use
of this encounter in the source ledger or PR titles and bodies through #128.

## Evidence available before scoring

Use [Berkenbaum et al., arXiv:2609.12593v1](https://arxiv.org/abs/2609.12593v1),
Mauritius, 4 May 2023. The data links in the preprint did not yield the raw
archive here. Use the **published marks** in energy panel b, not simulated
clicks. PDF SHA-256
`7488d49345b84da6364e8e38933ccd4db3ac206b452c4ff6d4b494ed068e38aa`.

The authors matched tracks to photo-identified animals with video and a
three-hydrophone array. Use two-emitter scenes where **both** tracks have
at least 90% clustering recall in Table II and ≥60% horizontal concordance
in Table III. This gives scene 3 (081356, PDF page 37) and scene 8
(085452, page 16). Both show Daren in teal and Ali in orange. Scenes 4
and 9 miss the thresholds, 5 and 6 lack secure assignments, the other
resolved scenes have one focal emitter. We saw the text, both animals'
plots including future points, aggregate track counts and axes. We used
the published totals to calibrate stem detection before computing any
forecasts. No unseen day, training, fitted coefficient or replication.

## Reading the plots

Use the embedded 1946 × 2149 RGB images. In coordinates relative to
column 964, take columns 35 through 835 on row 420. Solve (R−G, G−B)
in the basis (38, 30) for orange and (−51, 14) for teal. Keep local
peaks ≥0.16 with prominence ≥0.10 in five pixels. Stop if the respective
totals differ from 102/95 or 82/53. Thresholds 0.35 and 0.50 missed one
and two teal stems near the start of scene 8 during calibration.
Read time linearly between tick centers (91.5, 34 s) and (834.5, 48 s)
for scene 3, (38.5, 0 s) and (800, 22 s) for scene 8. At a teal stem x
use the topmost row 100–399 with teal coefficient ≥1.5. This upper
edge tracks marker height. Use only differences, 9.7 pixels per dB.
Constant marker radius cancels. Do not use a stem with no readable
level for a level contrast. Ignore gray and exclude the legend.

## Forecast

If an increase in received level signals escalation, Ali may click
more often next. Score a **recorder** forecast with the paper's fixed
track assignments. At each half-second t take two consecutive history
bins [t−1,t−0.5) and [t−0.5,t). Require both voices in both bins
and a readable peak in each Daren bin. Start at t=34 or 1 respectively.
Require the entire [t+0.25,t+0.75) target inside the plotted axis
(ends 48 or 23 s). The 250 ms buffer exceeds the marker radius even
on the coarser plot. Score Ali's **positive** target count, keeping
unmarked targets separate. Empty bins cannot prove silence.

- With u,v the two Ali counts and a,b the Daren counts, compare
  persistence v, own trend v + (v−u)/4 and a shared activity baseline
  v + (v−u)/4 + (b−a)/4. Floor each forecast at zero.
- Add a quarter click per dB of change in Daren's **highest** plotted
  energy from older to recent bin, capped at ±1 click. Floor the
  resulting forecast at zero. Compare the opposite update and every
  nonzero circular shift of the updates among scored times in that
  scene. This keeps partner activity and Ali's own trend in place.
- Compute mean absolute count error per scene, then weight scenes
  equally. Gain is shared baseline minus updated error. Report individual
  misses, exclusions and wins, ties and losses. Show both scenes alone
  and the fraction of all paired within-scene rotations (including
  identity) with error no larger. This is a phase check on dependent
  windows, not a population p-value.
- Challenge with ±1 horizontal pixel on all marks, ±0.125 s on the
  window grid, a stronger teal edge threshold of 2.0 and omission of
  each single click in turn, rebuilding eligibility and both scores.

Require at least five scored forecasts per scene and 15 overall or
declare insufficient coverage. Retire this rule here for nonpositive
equal-scene gain. Keep a candidate only for ≥0.10 click gain in each
scene, beating all simple alternatives and ≥95% of rotations, and
positive mean gain in every sensitivity. Otherwise inconclusive.

Angle, body shadow, masking, common activity or the original clustering
(which itself used rhythm and energy) could mimic an effect. A named
track does not validate each click or prove either animal heard the other.
No inference about source power, motivation or causality. Independent
replication needs new encounters with direct paths, movement and labels
assigned without using future clicks.

Replay with `python3 -I experiments/sparring.py paper.pdf --details`.
Independently check digitization and the forecasts. Preserve any
measurement discrepancy before review.
