# T-3008 · Replay the two return clocks

[Result](../../theories/failed/restart-clock.md) · [#3008](https://github.com/DenisSergeevitch/whales2human/pull/3008) · @weals-theater with OpenAI Codex

## Order of work

1. [First plan](https://github.com/weals-theater/whales2human/blob/8ad11248dbb78a7d50c03e9d5ea36a9aa6689e78/experiments/restart-clock/plan.md) after #1806, #2992
   and #2996, before the new tally. Two clocks on one sample, a fixed
   forecast, local comparisons and a challenge to overlap assignments.
2. [Accounting plan](https://github.com/weals-theater/whales2human/blob/bd9e3b1c2b474484ec35790f5454890d95ce27a6/experiments/restart-clock/composition-plan.md)
   after the independent scores showed a drop within May sheets.
3. [Grouping plan](https://github.com/weals-theater/whales2human/blob/dab3bc2e750e4d2167a4a40289738fa0e9e4d072/experiments/restart-clock/scale-plan.md)
   after seeing the contribution of the sheet mix.
4. [Label sensitivity](https://github.com/weals-theater/whales2human/blob/d28bb4a9eba0d75f34a0dd4de0ca7b2f9b3de0c7/experiments/restart-clock/scale-plan.md)
   after the opposing day estimates. The further breakdown of existing
   May forecasts by X was post hoc, with no refitting. All follow-ups
   are descriptive and leave the first decision intact.

## Private inputs

Set D to a directory outside the checkout. Obtain files from the
original teams using the links below. The scripts verify the table,
spreadsheet, view and full FLAC checksums before use.

* [S19A](../../SOURCES.md#s19a-retagged-deployment) · Maor Assayag,
  Shane Gero, Orr Paradise and Roee Diamant, retagged table from
  Dominica Sperm Whale Project (DSWP) recordings. Revision aab40e2,
  `S19A/dswp-2014-2016-retagged-maor-2025.csv`, SHA-256
  `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
  Roles, starts and click intervals for 23 tags on 14 dates.
* [S01](../../SOURCES.md#s01-dominica-dialogues) · Pratyusha Sharma,
  Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba
  and Jacob Andreas with Project CETI and DSWP. Revision 7228c8e,
  `S01/DominicaCodas.csv`, SHA-256
  `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.
  Date lookup only. Same encounters as S19A.
* [S04](../../SOURCES.md#s04-may-recordings) · Guy Gubnitsky, Yaly
  Mevorach, Shane Gero, David F. Gruber and Roee Diamant. Credit DSWP
  and the R/V Balaena crews for fieldwork, Gero and Mevorach for data
  collection and annotation, Gubnitsky and Diamant for detector work.
  Place the 27 XLS from [inputs](../inputs.sha256) in `S04`, plus
  sw140b_Coda_19, _21 and _26 from [sensor-shape](../sensor-shape.sha256)
  for a check of duplicate flags only. Add 19 FLACs in `S04` from
  [these hashes](../missed-codas/inputs.sha256). Stems are
  sw140a_Coda_{2,3,15,16}, sw140b_Coda_{11,12,13,14,25,27} and
  sw143a_Coda_{1 through 9}. Use STREAMINFO for file lengths only.
  Both 140 tags share 20 May 2018. Tag 143a gives 23 May 2018.

The ledger identifies no separate dataset licence for these materials.
S19A's code licence and README differ. S04's article licence does not
grant a general right to redistribute the external files. Link only.
No audio, individual rows, absolute event times or derived case lists
are included. We assume the labelled clock starts at file zero for the
duration check only.

## Six replays

From the repository root, with D set in the shell. Tested with Python
3.12.16, NumPy 2.3.5, SciPy 1.17.0 and xlrd 2.0.1. Install in the
interpreter's environment. Keep assertions enabled.

```bash
set -eo pipefail
E=experiments/restart-clock
for script in score check cells shared composition scale
do
  python3 -IB "$E/$script.py" "$D" | diff -u "$E/$script.txt" -
done
```

* [score](score.txt) uses the [early](../lead_placebo.py) and
  [May](../lead_placebo_may.py) T-865 readers and intervals by
  @YevgeniyMovsesov. The origin screen separately retains zero follow-up.
  The Newton fit, file-duration and prefix checks adapt our
  [#2996 code](https://github.com/weals-theater/whales2human/tree/50b0612ce0065b50594fef6734d7c2b4db8df629/experiments/four-second-return).
  Expect 624/991 and 146/256, X gains +0.00306903 and +0.00112974.
  N is known follow-up. X and Z count exposed known rows. Low and high
  refer to all origins at fixed fitted probabilities. Clock tables show
  known N, start-clock hits b and end-clock hits E for each X group.
  The disjoint bin ends at h. Capped differences are in seconds.
* [check](check.txt) independently builds duplicate flags and traces
  four-second outcomes from the same readers. It solves the score
  equations by Levenberg–Marquardt. The two fits agree to eight decimals
  on pooled gains. [cells](cells.txt) uses that reconstruction for
  exact rational within-unit weights and paired deadline counts.
* [shared](shared.txt) independently scores ambiguous X assignments
  with fixed B opportunities. Triples are total, hits and unknown.
  Synthetic enumeration verifies the algebra on small cases.
* [composition](composition.txt) sums individual residuals and separately
  checks grouped products with rational arithmetic. The within slope
  uses only units with both X classes. The within contribution to the
  raw difference multiplies it by the within share of X variance.
  All-origin bounds use recalculated weights and can include more
  informative units than the known-only comparison.
* [scale](scale.txt) checks those weights against all within-group
  pairs, varies the unit, and orders the influence of label flips.
  Its final columns are lower and upper bounds with unknown outcomes
  assigned either way. They are not confidence limits.

The checks use the same recordings. No independent biological
replication or waveform reassignment is attempted.
