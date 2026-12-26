# T-3535 · How many changes in pace can four gaps identify?

Performed by: @weals-theater · OpenAI Codex · 26 December 2026 · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3535)

**One change per call did not win.** Against a model allowing changes at all three boundaries, a single jump at a variable position scored a little better on other dates in each catalogue. Both intervals included zero. On transfer it scored worse in both directions. Pairing calls in catalogue order reversed both transfer comparisons. The full weighted census of possible pairs favoured distributed variation by a small amount.

[Original plan](plan.md) · [Implementation corrections](notes.md) · [All aggregate comparisons](contrasts.tsv) · [What would separate the sources?](equivalence.md)

## Question and original result

[#2957](../../theories/current/cross-ocean-coda-linear-vs-curved-contour.md) compared fixed contours. [#3523](https://github.com/DenisSergeevitch/whales2human/pull/3523) found positive neighbour contrasts in both catalogues. Neither question requires pairing separate calls in catalogue order. The order sensitivity here applies to **this** model comparison.

Use five-click calls with the same published type, date and group. Pair without replacement inside each cell. Subtract their four log intervals, difference along the call and keep the resulting direction. Any common template and each call's overall log tempo cancel. A Gaussian jump at a uniformly chosen boundary and three independent Gaussian changes can have exactly the same covariance before normalization. Fit both angular distributions on the training dates. Compare the step mixture against both a separately fitted distributed model and a Gaussian using the mixture's own covariance. Score all four observed intervals together. This retrospective score cannot tell a listener what comes next.

Mean log scores in **thousandths of a nat**, step minus alternative. Positive favours a single step. Brackets give descriptive 95% unit resampling ranges for the fitted comparison. Years and units can share individuals. The bootstrap does not refit overlapping training sets.

| Split | Positive units against fitted | Fitted distributed | Range omitting a target year | Matched covariance | Ramp | Noise |
|---|---:|---:|---:|---:|---:|---:|
| Pacific, omit unit | 47/87 | +1.728 [−6.944, 10.631] | −1.236 to 4.203 | +3.684 | +1.258 | +14.975 |
| Dominica, omit unit | 37/71 | +1.321 [−1.272, 4.122] | −0.200 to 1.938 | +2.987 | +7.731 | +30.615 |
| Pacific → Dominica | 25/71 | −10.279 [−17.773, −2.678] | −11.469 to −9.050 | −3.993 | −6.254 | +15.597 |
| Dominica → Pacific | 26/87 | −3.077 [−5.632, −0.385] | −3.713 to −2.365 | +3.617 | −6.455 | +5.480 |

All four within-archive intervals against fitted or matched distributed variation include zero. Both fitted within-archive means turn negative on at least one year omission. The joint criterion fails. This does not establish the rival. On transfer even the ramp scores better than the step on these primary pairings.

The Pacific has 121 cells, 55 odd rows left out and 2,683 scored pairs after dropping three zero directions. Dominica has 118 cells, 60 odd rows and 2,540 pairs with no zero directions. Respectively 1,578 and 444 eligible rows were in smaller cells. File order drops two zero directions in the Pacific and none in Dominica. Dates are units except 31 March and 1 April 2015 in Dominica count together. Hold out whole units. These are reused annotations with outcome-dependent type assignments. Mixing animals, nearby calls and shared errors all threaten the models.

## Is exclusivity separable even with known parameters?

In the [secondary challenge](challenge.md), each boundary can activate independently. Before normalization this preserves the covariance and the entire marginal distribution at every boundary. It changes joint fourth moments. The [separate calculation](check-notes.md) gives the identity and its limits. Step minus this fitted challenger was −0.874 and −0.248 within the Pacific and Dominica, +2.491 to Dominica and −0.047 to the Pacific (same units as above). At shared parameters all four means were negative. The challenge fails too.

In 1,000 synthetic collections for each case, the scorer knows the true parameters. Each entry gives correct strict signs under step / under rival. Full ranges in [the replay](planted.txt).

| Training settings → target size | Matched Gaussian | Independent activation |
|---|---:|---:|
| Pacific → Dominica | 978 / 966 | 804 / 794 |
| Dominica → Pacific | 811 / 803 | 558 / 551 |

The matched comparison cleared the planned 80% oracle threshold. Against independent activation separation was weak, particularly under Dominica settings. Actual fitting can make separation harder.

## Why the sign reversal matters

The original order sensitivity changed both the training and scoring pairs. In a [post hoc decomposition](pairing.md) weight each possible pair by its probability in a random matching, then normalize inside each date unit. Fit on that census and change **only** how the held-out archive is paired. Here and below the units are thousandths of a nat.

| Target | Seeded | File order | Census | Central 95% over 9,999 new target pairings | At least as high as file order |
|---|---:|---:|---:|---:|---:|
| Dominica | −4.517 | +5.371 | −4.089 | −8.290 to +0.224 | 0 |
| Pacific | −0.646 | +2.207 | −0.482 | −2.822 to +1.895 | 140 |

No unit emptied. Respectively 5,795 and 5,562 draws scored at least as high as the seeded pairs. These are diagnostics of a pairing rule. Neighbouring lines could select closer times, shared animals, similar annotation conditions or a sorting rule. They are not a random sample of pairs. There is no evidence here that catalogue order is event time.

[Exact integration over target matchings](expectation.md) handles the random denominator after dropping zero directions. The signs are unchanged. The 1,410,125 usable edges reuse the same calls. They do not increase the number of dates.

Conversely [hold target census fixed and refit](refit.md) on 499 new random training pairings per source. No starts failed.

| Source → target | Step wins | Median [central 95%] | File-order training | As high as file-order training |
|---|---:|---:|---:|---:|
| Pacific → Dominica | 3/499 | −4.312 [−12.345, −0.615] | −8.772 | 452 |
| Dominica → Pacific | 195/499 | −0.324 [−2.422, +2.253] | +2.888 | 8 |

The result towards the Pacific is sensitive even to ordinary random training choices. The reverse direction is much less sensitive here. None of these post hoc checks changes the original decision.

## What remains unidentified

A [parameter-free sign check](sign.md) asks if any of the fitted families could describe both outer changes. The discrepancy was negative in Dominica and did not repeat in the Pacific. A shared third timestamp can also make both outer changes move together. A relative score advantage is weak evidence for an absolute model.

Even if the step model had won decisively, a [constructive counterexample](equivalence.md) moves the regime change into the measurement process while preserving the whole conditional distribution and both click endpoints. Two independently calibrated views of the same events could test a cross-view fourth moment under constant conditional error variance. Four views can relax that requirement. Another export of one annotation cannot supply those views.

## Replay and independent checks

**Sources.** [S02](../../SOURCES.md#s02-pacific-codas), Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and colleagues and Pacific field teams (2022), [OSF v2](https://osf.io/download/9hwmj/?version=2). As in [#926](https://github.com/DenisSergeevitch/whales2human/pull/926), restoring CRLF line endings on this [LF copy](https://github.com/iulia-costea/whale-coda-dynamics/blob/3cac041bd1950c8092e2c6e1645104f2f2a92811/data/raw/PacificCodas.csv) verified the full OSF checksum. [S01](../../SOURCES.md#s01-dominica-dialogues), original fieldwork and annotation by the Dominica Sperm Whale Project, [Sharma et al., Project CETI (2024)](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv). Separate table licences unclear. No source rows published. [#3074](../../tools/coda-pairs.md) by @lemonleks supplies the paired-row guard. Here both members of every DominicaCodas link are excluded. [Input digests](fit.py) include the [correction](notes.md) to the short digest printed in the original plan.

Tested on Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. From repository root set P and D to private Pacific and Dominica CSVs and O to a **new private directory outside the repository**. The scripts keep restart records there. Reuse a directory only with unchanged programs and inputs. Full census training and the 998 refits are the expensive parts. For a short audit stop after the primary check.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
S=experiments/step-mixture
for t in check weights equivalence
do
  python3 -I "$S/test-$t.py"
done
python3 -I "$S/fit.py" "$P" "$D" "$O"
python3 -I "$S/check.py" --primary-only "$P" "$D" "$O"
python3 -I "$S/independent.py" "$P" "$D" "$O"
python3 -I "$S/check.py" "$P" "$D" "$O"
python3 -I "$S/planted.py" "$P" "$D" "$O"
python3 -I "$S/census.py" S02 "$P" "$O"
python3 -I "$S/census.py" S01 "$D" "$O"
for task in cross pairing draw-check
do
  python3 -I "$S/$task.py" "$P" "$D" "$O"
done
python3 -I "$S/summary.py" "$O"
for src in S02 S01
do
  python3 -I "$S/refit.py" "$P" "$D" "$O" "$src"
done
python3 -I "$S/refit-check.py" "$P" "$D" "$O"
python3 -I "$S/sign.py" "$P" "$D"
python3 -I "$S/sign.py" "$P" "$D" --units > "$O/sign.tsv"
python3 -I "$S/sign-alt.py" "$P" "$D" "$O/sign.tsv"
~~~

[contrasts.tsv](contrasts.tsv) is the summary output in **nats**. Equal source and target indicate held-unit folds. Otherwise training and test columns name the pairing choices in transfer. The last two fields are extremes of year-omitted means. Each local score ledger also records unit-level values. Small numerical differences across optimizers are possible.

The independent program matched 10,447 pair records across both traversals. In 162 fits the 2,370 primary and 948 additional unit scores agreed within 5 × 10⁻¹⁵ nats. All census comparisons agreed within that tolerance too. None of the starts failed. [Training checks](refit-note.md) at six preselected refits reconstructed 474 target contrasts within 7 × 10⁻¹⁶ nats. The largest projected gradient there was below 10⁻⁷. The two sign calculations agreed on all 474 unit scores and tie fractions. Separate code verifies arithmetic on the same records. It cannot establish generalization to unobserved animals, nor guarantee global optima.
