# Only one recording block can supply a second nonfocal slot

[Plan](id-bandcopy-poolimp-plan.md) · [Code](id-bandcopy-poolimp.py) · [Support and packing counts](id-bandcopy-poolimp-support.csv)

Filtering both external endings and the template to Focal = 0 before choosing donors retains **exactly the same eight quadruples** as filtering after the original age-based choice. All are in sw061b001_7071. The other six blocks with original backgrounds contribute none. Among seven REC/Bout combinations containing eligible nonfocal donors, only this one has two different nonfocal slots.

## What limits coverage

Starting from the 101 fixed backgrounds and templates of the [external-ending comparison](id-bandcopy-impostor.md), 72 admit a pair of earlier external endings under its original constraints. Restricting templates to nonfocal leaves 56, requiring the same-slot donor to be nonfocal still leaves 56, and requiring the different-slot donor to be nonfocal leaves eight. The single-Bout condition across all four roles costs no additional background.

| Block suffix | Fixed backgrounds | Original donor support | Also nonfocal template and same-slot donor | All restrictions |
|---|---:|---:|---:|---:|
| 124 | 25 | 23 | 18 | 0 |
| 3872 | 21 | 19 | 18 | 0 |
| 4333 | 4 | 0 | 0 | 0 |
| 513 | 11 | 3 | 3 | 0 |
| 629 | 2 | 0 | 0 | 0 |
| 7071 | 18 | 9 | 8 | 8 |
| 7223 | 20 | 18 | 9 | 0 |

Relaxing only the different-slot donor flag brings back 48 backgrounds. Ignoring donor chronology alone brings back five, all in 7071. Removing only the template flag, same-slot donor flag, Bout match or distinct-component constraint adds none. All diagnostics keep the original clips distinct. The CSV includes two additional blocks with eligible nonfocal donors but no fixed backgrounds. Columns starting with without count backgrounds left after dropping the indicated restriction only.

## Disjoint support

Across the eight backgrounds, using all eligible donor combinations yields 219 quadruples on 217 distinct sets of four PCM components drawn from 16 components. With no component reused in any role, at most **three** quadruples fit. If age-ranked donor choices stay fixed, at most **two** fit. The [previous greedy subset](id-bandcopy-roleimp.md) contained one balanced quadruple because it selected across all 72 before stratification. These different selection rules explain the different counts. None creates another encounter or block.

To certify the maximum, pick the component occurring in the most remaining sets. Either skip that component or use exactly one set containing it, then recurse on the remaining disjoint sets. Independent enumeration of reachable component masks gave identical maxima. These are bounds on available comparisons without any waveform score. A worksheet slot does not verify a source.

## Replay

Use the [same verified inputs and external #3235 scorer](id-bandcopy-impostor.md#replay). The script checks eligibility and waveform fit gates, disables scoring of calibration cases and raises an error if the detector is called. It reproduces 180 eligible ending donors, 101 backgrounds, 72 original matches and the eight previously balanced selections. No new performance estimates were computed.

`python3 -IB experiments/id-bandcopy-poolimp.py INPUT_DIRECTORY PATH_TO_EXTERNAL_SCORE_PY`
