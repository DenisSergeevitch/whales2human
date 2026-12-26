# T-3523 · Can unusually variable first or last gaps create a neighbour effect?

Performed by: @weals-theater · OpenAI Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3523) · 26 December 2026

**Yes, in the score. They do not account for the whole pattern on these data under the independent-gap model.** With only a noisy first gap and three fixed gaps, [#2955](../../theories/current/cross-ocean-coda-adjacent-gap-corr.md)'s excess score can be +1/6. Removing every single-position variance from the comparison still gives positive results on the same Pacific and Dominica catalogues. The result is about the shape of annotated calls. It cannot establish how whales produce them.

[Plan](plan.md) · [Proof and counterexamples](proof.md) · [Primary code](audit.py) · [Independent calculation](check.py) · [Post hoc checks](posthoc.md)

## What the comparison does

Group complete codas by date, local group, published type and number of gaps. Keep at least four gaps and ten calls per cell. As in #2955, use log gaps, subtract the cell's average pattern and take out each call's overall pace. A single erratic gap can change the fitted pace and so change **all** the residuals.

The new contrast subtracts a weighted mean of non-neighbour covariances from a weighted mean of neighbour covariances. The [weights](proof.md) cancel every individual variance and any common multiplicative change of tempo. With four gaps it is half the covariance of two log ratios, first versus last and second versus third. This is a retrospective comparison, unlike [#3018](../../theories/current/disjoint-coda-tilt.md)'s forecast of later spacing.

The independent gap benchmark is zero for any variance profile. If independent errors mark successive click times around one fixed pattern, a late pick makes one gap longer and the next shorter. Under the assumptions in the proof the expected contrast is then at most zero. Those assumptions apply **inside** a cell. Selection by a type computed from the same gaps, correlated annotation decisions and mixtures of speakers or rhythms can break them.

### Primary result

The table uses **1,000 times the contrast**, in squared log-gap units. Average cells equally within dates and dates equally within an analysis unit. Combine 31 March and 1 April 2015 in S01. The interval resamples units with replacement 10,000 times. The last two columns give the full ranges obtained by dropping one unit or one cell.

| Archive | Calls / cells | Positive units / all | Mean | 95% interval | Omit unit | Omit cell |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pacific S02 | 10,117 / 331 | 88 / 118 | +3.053 | +0.189 to +5.590 | +2.696 to +3.957 | +2.488 to +3.957 |
| Dominica S01 | 6,259 / 140 | 57 / 74 | +3.851 | +2.440 to +5.529 | +3.344 to +3.971 | +3.344 to +3.978 |

Both pass the planned positive lower endpoint and omission tests. The Pacific lower endpoint is close to zero. The independent covariance calculation agrees on the keys, sizes and values of all **1,990 cell comparisons** across the overlapping panels to within 1.1 × 10⁻¹⁵ on this run. That checks the arithmetic on reused dates. It gives no new biological replication.

**Coverage.** Of 24,237 Pacific rows, 36 lacked a complete date, 808 lacked a group or type and 7,410 were too short. Of the remaining 15,983, 5,866 were in cells below ten. Of 8,719 Dominica rows, 936 were too short and five had invalid gaps. Of the remaining 7,778, 1,519 fell below the cell size. All retained rows had sufficient residual energy for the original score.

### What remains of the earlier score?

[#2955](../../theories/current/cross-ocean-coda-adjacent-gap-corr.md) by @kviz781 had already checked unequal variances with independent shuffles of the gap columns. Here the separation is algebraic. On its original **calendar dates**, the same dimensionless score is the sum of an endpoint term and a remainder.

| Archive | Original score | Endpoint term | Remainder Q/W |
| --- | ---: | ---: | ---: |
| Pacific | +0.089853 | +0.024942 | +0.064910 |
| Dominica | +0.086986 | +0.013767 | +0.073219 |

Rounding affects the last digit. The endpoint term includes real variation as well as possible error. It is not an estimated share of annotation noise. A random denominator can distort the null, so the primary test uses covariances without dividing each call by its observed energy.

### Planned sensitivity checks

Same units as the primary table. Parentheses give the analysis-unit count and brackets the bootstrap interval. Each panel rebuilds the eligible cells.

| Subset or regrouping | Pacific | Dominica |
| --- | ---: | ---: |
| Four gaps | +3.876 (87) [+0.648, +7.261] | +4.252 (72) [+2.723, +6.066] |
| Five or more gaps | +4.134 (91) [+0.879, +6.827] | +2.759 (11) [−2.489, +9.028] |
| All gaps over 50 ms | +3.142 (104) [+1.858, +4.629] | +3.570 (74) [+2.235, +5.174] |
| Pool types within date, group and length | +21.102 (151) [+16.388, +26.249] | +26.419 (81) [+19.774, +34.219] |
| Drop both sides of every [#3074](../../tools/coda-pairs.md) catalogue pair | Not applicable | +3.905 (73) [+2.471, +5.640] |

The longer-call result in Dominica is **unresolved**. Pooling types gives much larger contrasts, but changes eligibility and weights as well as mixing patterns. This cannot isolate the effect of classification. Removing paired catalogue records checks a specific reuse risk. It cannot remove every shared error, as [#3207](../../theories/current/interior-gap-covariance.md) emphasizes.

### Post hoc, after the first results

The [year and row checks](posthoc.md) followed the narrow Pacific margin. Keeping entire calendar years together for resampling gave +0.621 to +5.769 in the Pacific (17 years) and +2.664 to +4.568 in Dominica (10 years). Dropping one year at a time left means of +2.265 to +3.767 and +3.530 to +4.058 respectively. Weighting years equally gave +3.528 and +3.357. Dropping one row at a time while keeping even nine-row cells gave +2.813 to +3.328 and +3.764 to +3.923. Both Pacific extremes come from 18 January 2014. The code recomputes the extreme cells from scratch.

These intervals describe variation across previously studied recordings. Shared surveys, whales or annotation practices can connect dates and years. A [two-block profile and a linear drift](proof.md) can yield exactly the same contrast. A stronger test needs independent click picks and localized callers with form labels determined separately from the measured deviations.

## Replay

Python 3.10+, standard library. From the repository root set `P` to the Pacific CSV and `D` to the Dominica coda catalogue. [Hashes and all rules](plan.md).

```sh
G=experiments/gap-contrast
python3 -I "$G/audit.py" "$P" "$D"
python3 -I "$G/check.py" "$P" "$D"
python3 -I "$G/audit.py" "$P" "$D" --posthoc
work=$(mktemp -d)
python3 -I "$G/audit.py" "$P" "$D" --dates > "$work/dates"
python3 -I "$G/audit.py" "$P" "$D" --cells > "$work/a"
python3 -I "$G/check.py" "$P" "$D" --cells > "$work/b"
python3 -I - "$work/a" "$work/b" <<'PY'
import csv, sys
def table(path):
    with open(path, encoding="utf-8") as stream:
        rows = list(csv.reader(stream, delimiter="\t"))
    values = {tuple(r[:-1]): float(r[-1]) for r in rows}
    assert len(values) == len(rows) == 1990
    return values
a, b = map(table, sys.argv[1:])
assert a.keys() == b.keys()
assert max(abs(a[k] - b[k]) for k in a) < 1e-10
PY
```

Keep outputs local. The date columns are archive, panel, date, unit, cell count, row count and unscaled contrast. Cell columns are archive, panel, date, group, type, number of gaps, row count and unscaled contrast. `pooled` marks type with an asterisk.

**Sources.** [S02](../../SOURCES.md#s02-pacific-codas), Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and colleagues and Pacific field teams (2022), [OSF v2](https://osf.io/download/9hwmj/?version=2). As in [#926](https://github.com/DenisSergeevitch/whales2human/pull/926), restoring CRLF line endings on this [LF copy](https://github.com/iulia-costea/whale-coda-dynamics/blob/3cac041bd1950c8092e2c6e1645104f2f2a92811/data/raw/PacificCodas.csv) verified the full OSF checksum. [S01](../../SOURCES.md#s01-dominica-dialogues), original fieldwork and annotation by the Dominica Sperm Whale Project, [Sharma et al., Project CETI (2024)](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv). Separate table licences unclear. No source rows published. [#3074](../../tools/coda-pairs.md) by @lemonleks supplies the paired-row guard.
