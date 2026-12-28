# Opener label crosswalk and documented audio placement audit

Follow-up III to [T-2937](../../theories/current/dialogue-seven-forecast.md), 25 December 2026. [Protocol frozen before scoring](https://github.com/hey-dmitri/whales2human/blob/191778197d7419446a1a4b9f6f55e41faa020601/experiments/dialogue-seven-forecast/opener-crosswalk-plan.md). See [prior label tipping](opener-bounds.md). The falsifiable question is whether an alternate export of the same encounters supplies a contrary marked rapid focal reply, especially where two hypothetical H0→H1 evaluation-label changes could erase the apparent gain. A match is neither an independent observation nor confirmation of acoustic coverage.

## Inputs and protocol

Same pinned [S19A](../../SOURCES.md#s19a-retagged-deployment) table and 45 frozen case predictions in [opener-bounds.json](opener-bounds.json); no new model fitting. [S01 dialogue table](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) from Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas; S19A from Assayag, Gero, Paradise and Diamant; original Dominica Sperm Whale Project fieldwork. S01 SHA-256 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2 (blob dd200dc254984eeb26ae9e6bdd5d8674822fc458); [Zenodo release](https://doi.org/10.5281/zenodo.10817697) CC BY 4.0, same checksum; GitHub repository has no explicit license. S19A separate dataset terms unclear. Link only. [S07](../../SOURCES.md#s07-wham-clips) placement metadata from T-748, not waveforms.

Match same unambiguous deployment tag, equal click count, start and every positive interclick interval within 1 ms, unique both directions. Retain prior-only role calibration; S01 role 1 is provisional wearer. Inspect the immediate same-REC next source row, not the next matched row, and abstain on unresolved order, invalid timing, role inconsistency or gap outside (0,60] s. H1 = marked next focal onset within 5 s of anchor end; H0 = other scoreable event. No row is never H0. Repeat at 0.5 and 2 ms without selecting tolerance.

## Results

| Item | Count |
| --- | ---: |
| S19A / S01 source rows | 3,933 / 3,840 |
| Mutually unique full-shape links (all three tolerances) | 3,521 |
| Prefix-defined opening opportunities | 45 |
| Scoreable alternate labels | 34 |
| Both exports label outcome; agree | 33 / 33 |
| Retained labels with alternate score | 28 / 32 (24 H0, 4 H1) |
| Excluded recorded labels with alternate score | 5 / 8 (3 H0, 2 H1) |
| Previously unscored, now alternate H0 | 1 / 5 |
| Scoreable with stricter prior same-REC role calibration | 30 / 34 |
| Unresolved | 11 (8 no anchor link; 1 prior role credit failed; 1 no next row; 1 next late) |

Same classification at all three tolerances. Of 34 scoreable alternate labels, 32 next targets directly crosswalk to the same S19A target. One H0 (1203) has an unmatched next S01 row; one formerly unscored (1211) has a next S01 mark crosswalking to S19A 1212 in a different source group, after about 23 s. Neither means verified silence; group boundaries differ.

The two strongest hypothetical retained corrections in the previous tipping diagnostic did not occur:

| S19A anchor | S01 anchor / target | S01 next gap after end, s | S19A → S01 H | Prior same-REC calibration |
| --- | --- | ---: | --- | --- |
| 2734 (sw091b) | 2770 / 2771 | 3.9141 | 0 → 0 | Fails (only prior focal credit) |
| 3557 (sw119a) | 3463 / 3464 | 3.5115 | 0 → 0 | Passes |

Both next rows match original targets. Prior tag-level role-credit pairs (nonfocal, focal, discrepant) were (15,21,0) and (34,30,0); stricter REC pairs (0,1,0) and (18,5,0). Of the other influential locators, 3556 remains H0; 1870 remains H1 but fails stricter prior REC calibration; 3460 has no unique anchor link. This does not rule out shared annotation errors, unmarked overlap or the previously hypothesized corrections.

## Conditional gain bounds

Date-equal Brier reduction for the same frozen probabilities on 45 opportunities; no retraining on revised labels. A: replace retained labels with alternate score where available, otherwise keep original retained labels; all excluded labels free. B: fix all scoreable alternate labels, including the newly scoreable case; all unresolved labels free, including retained. Exact bounds over binary completions, not confidence intervals.

| Scenario | Fixed / flexible | Absolute gain interval | Relative reduction |
| --- | ---: | ---: | ---: |
| A | 32 / 13 | +.061681 to +.264150 | +11.63% to +50.89% |
| A, omit largest date | 22 / 9 | +.070504 to +.273828 | +12.91% to +51.75% |
| B | 34 / 11 | +.016481 to +.205788 | +3.43% to +33.76% |
| B, omit largest date | 21 / 10 | +.012453 to +.216500 | +2.49% to +34.14% |

No observed alternate contradiction can erase the gain under A; B remains positive conditional on fixed alternate labels. Neither bound resolves uncertainty common to both exports or label errors in the training folds. The original opening forecast still misses the preregistered coverage/interval gates and is low power.

## Audio placement is not acoustic validation

Known linked S07 placements cover only S19A rows 0–217 on sw061b. Using the stated half-second margins, their interval union overlaps 2/45 response windows partially (210: .5 s; 211: 3.211 s); 0/45 fully; neither high-leverage anchor has a known linked placement. Other clips are not confirmed links. No waveform acquired or listened to; absence of a confirmed placement does not mean no audio exists. This is a negative result on the feasibility of this validation route, not a negative acoustic result.

## Reproduce

Run from repository root; obtain the separately pinned S01 and S19A CSVs outside the repository as s01.csv and s19a.csv in INPUT_DIR, respectively.

```sh
E=experiments/dialogue-seven-forecast
python3 -I "$E/opener_crosswalk.py" "$INPUT_DIR/s19a.csv" "$INPUT_DIR/s01.csv" "$E/opener-bounds.json" > /tmp/crosswalk.json
python3 -I "$E/opener_crosswalk_check.py" "$INPUT_DIR/s19a.csv" "$INPUT_DIR/s01.csv" "$E/opener-bounds.json" /tmp/crosswalk.json > /tmp/crosswalk-check.json
sha256sum /tmp/crosswalk.json /tmp/crosswalk-check.json
```

[Primary output](opener-crosswalk.json) SHA-256 1c60efa4597d2e386c91bfef8e28c0425d4c227face612e39de200c4e150db8c; [independent checker](opener-crosswalk-check.json) 09e9fa439dbc22e42f8de3885851a11a231bdab7b605c720dd9e19cb4e036721. Primary repeat byte-identical. SQL/scalar crosswalk and independent role/next-row classifier (shared parsed input) agree for all 45 cases at each tolerance and all mutual links. Independent algebraic absolute extrema match; maximum absolute fractional extremum residual <5e-17. No raw table rows or audio redistributed. No discovery changed.

Next: prioritize independently dated paired tags with continuous verified waveform coverage and wearer/recipient attribution, especially opening intervals with overlaps. Do not retune the model using these spent encounters. Independent annotation and detection validation are necessary before biological claims.
