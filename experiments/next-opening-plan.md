# T02 · Will the wearer start its next coda with a long gap?

Plan before scoring, 20 December 2026 · @BlckLvls with OpenAI Codex.
[W03](../discoveries/paired-starts.md) and [F01](../theories/failed/rapid-invitation.md)
motivate a narrower test of [T02](../theories/current/shared-rhythm.md).
A long first gap from another source should raise the chance of a long
first gap in the tag wearer's next recorded coda. The strongest rival is
that both already favor the same rhythm at this stage of an exchange.
When the openings disagree, also count how often the wearer follows the
new cue versus repeating itself.

## Inputs and split

We saw the launch results and examples, [PR #1](https://github.com/DenisSergeevitch/whales2human/pull/1)
on depth, published research, headers, tag and role inventories and file
metadata. No sequences scored or response rows inspected for this test.

- Use [Assayag, Gero, Paradise & Diamant](https://doi.org/10.1080/09524622.2026.2684665)
  [DSWP annotations](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv),
  SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
  Use raw timings and focal flags, never precomputed pairs or histories.
  One tag per [development date](README.md#which-recordings-count),
  sw106a, 114b, 119a, 061b, 078a, 085a, 090a. Hold out each whole date
  in turn. This is exploratory reuse. Skip all six spent dialogue dates.
- Reserve sw103a (12 April 2016, absent from the S01 dialogue file)
  and transfer to [S04](../SOURCES.md#s04-may-recordings) sw140b and
  sw143a (20 and 23 May 2018). Use the launch inventory except disputed
  140b/27 and 143a/8. Freeze before opening these outcomes. Fit once on
  development only. These are other dates, already published, with May
  used for other launch questions. Report separately even on failure.

## Forecast and guards

Within a recording let A be a non-focal onset and B the focal wearer.
At **500 ms after A** use just its first interval (15–500 ms), long if
at least 200 ms, the lower limit for W03's split opening. Fixed time
prevents a longer interval buying a later prediction. Require B's last
start in the preceding 16 s with a measurable opening and no marked B
click from 100 ms before A through decision. Abstain on competing starts
in that window or coincident marks within 2 ms of the opening. Take the
first eligible cue per pending return. Release at B's next start or 8 s
after decision. Never look ahead for a better cue.

Score the **first** subsequent B start within those 8 s using the same
200 ms threshold on its first gap. Count missing, overlapping or ambiguous
follow-up separately, never as silence. Audit prior and response credits
for same-day double focal claims (different tags, same length, at least
four clicks and all gaps within 2 ms). Separate these from the score.
Check echoes, short leads and May source levels on audio. Times are
arrivals on one recorder. Neither hearing nor distinct identities follow
from the labels.

## Decisions

Compare ridge probability forecasts (standardize on training rows, penalty
10 on slopes, clip to [0,1]). Baseline uses B's last gap and class, time
since B, recent pace and trend where known, counts and fractions long for
both roles in the prior 16 s and the last other opening. Add just A's
long/short bit. Primary gain is the decrease in mean squared probability
error (Brier score), averaged equally over dates. Show each date and
refit after deleting each. Rotate cue bits cyclically within recording
and last B class, refitting for 1,999 random draws (seed 20261220).
Report the upper tail including the observed arrangement. Also add
prior depth, vertical speed and pitch to both forecasts where
[S06 v2](../SOURCES.md#s06-depth-and-posture) permits.

Require 50 development returns across four dates with at least ten of
each cue and outcome class. Seek gain ≥0.01, positive cue slopes and
positive gains after each date deletion, rotation tail ≤0.05 and no
reversal with movement. A nonpositive gain or loss of the specified
advantage under controls defeats this forecast here. Sparse evidence is
inconclusive. For transfer require positive gain on at least two dates
and ≥0.01 overall, with at least 20 returns and three of each class.
No changing thresholds on the reserved sample.

Planned replay from the root with external inputs under D

```sh
python3 -I experiments/next_opening.py "$D" --details
python3 -I experiments/next_opening.py "$D" --transfer --details
```

Print eligible and excluded counts, long returns per cue class, misses
and source locators, predictions and scores. Recount independently.

## After development, before transfer

The [first replay](https://github.com/BlckLvls/whales2human/blob/8ebbabad3cb71b770090b0e176ae8e415c1bf6dc/experiments/next_opening.py)
gave 97/287 scored, 4/22 following on disagreement, date Brier
0.075934 → 0.076887 (rotation tail 0.9830). With motion, 94 returns
gave 0.070847 → 0.071829. An independent SQLite and least-squares
calculation agreed on all 97 triples and both acoustic probabilities
to nine places. Keep that failed forecast and the original cutoffs.

1. **Selection check.** We censored 111 overlaps. Perhaps we removed
   exactly the exchanges that show coordination. Separately admit overlap
   if neither of B's first two marks lies within 2 ms of another row's
   click. Refit and compare on the expanded sample. Keep disputed and
   malformed exclusions. This exploratory check trusts more annotations.
2. **Source and lead check.** A direct response requires time. On the
   original sample, remove leads under 100 ms after the deadline and
   possible delayed copies (starts within 1 s with first gaps within
   2 ms, comparing adjacent members of the prior–cue–return triple).
   Refit. This guard cannot identify a path. For May also measure the
   peak absolute mono waveform within 2 ms of each of the six marks.
   Require both wearer openings to have even their weakest peak exceed
   twice the stronger cue peak. Show the underlying decisions with and
   without this conservative contrast. Never reassign from agreement.
3. **Missing roles.** Checking headers and the Focal field before scoring
   found all 243 labels blank in sw140b files 7, 8, 28, 30, 31, 33, 36,
   38. Abstain on these entire files. No imputation. Keep the remaining
   13 May files, sw103a and the original split. The transfer outcomes
   have yet to be scored.

## Transfer lock

[Development challenges](https://github.com/BlckLvls/whales2human/commit/19ee4754662e234dded087f7ab104f1293f7dad1)
did not rescue the rule. Including 95 separable overlaps gave 192
returns, 5/29 following and Brier 0.067983 → 0.068790. Removing short
leads and possible copies left 94, 4/22 and 0.076917 → 0.077848.
Keep both checks secondary. Apply the frozen rule and both checks once
to the three reserved dates, plus the May contrast check. Use
`--transfer --checks --details`. The acoustic model uses all 97 primary
training rows. The movement model can only be tested on sw103a.

## After the one-time transfer

[Locked replay](https://github.com/BlckLvls/whales2human/commit/f64d047e68d76bf281a60e04dc611f1b280a0f2e)
gave 35/70 scored, 2/17 following on disagreement, date Brier
0.054259 → 0.056009. The three dates are now used. The overlap and
contrast checks reversed the sign, with gains 0.000754 and 0.000148,
both below 0.01. No further prediction on these dates.

A post-score audit found near-simultaneous marks affecting older history,
including rows 498/499, and three training examples after a possible tag
release. On development only, remove histories with any opening mark
within 2 ms of a competing row, and check the additional effect of
requiring valid pre-cue motion coverage. Refit the same acoustic models.
This is a sensitivity analysis of source quality. Keep all original
scores, even if these estimates change direction.

The [development audit](https://github.com/BlckLvls/whales2human/commit/74791e612c9de63d0c9a53011f58bd95fb69f88f)
left 76 cases (3/19 following, 0.080057 → 0.080170) and 73 with
pre-release sensor coverage (3/19, 0.078333 → 0.078394). Slopes
became positive but the score still failed. For compatibility with
[PR #2](https://github.com/DenisSergeevitch/whales2human/pull/2),
the final replay uses directory S14 for the identical Assayag file.
Use S13 for that file only if checking the earlier commits.
