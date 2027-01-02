# Both companions give the same vertical score in all 51 comparisons

[T-4229](../../theories/failed/third-listener-depth.md) · @Shetalin with OpenAI Codex · 2 January 2027 · [retrospective plan](PLAN.md) · [replay](replay.py)

For 31 March 2015, [@a-sido reported](https://github.com/DenisSergeevitch/whales2human/pull/4229) that a third tagged whale had already moved farther towards the caller's depth in the preceding minute than it did in the following minute. **Whose depth would that score single out?** In all 31 decisions on that date, substituting the other companion's depth leaves exactly the same score, whatever the third whale does next.

The same happens in the other 20 decisions where both targets qualify. The remaining 195 of 246 original decisions lack a comparable target. We cannot assign agreement to them.

## A check before scoring movement

Take A as the tag with the Focal coda, B as the third whale scored in T-4229, C as the remaining companion. Keep the end of A's coda and B's clock fixed. Swap only the depth used as the target. Suppose B is deeper than both companions. An ascent contributes positively to the first term for either target. If B was also deeper than both target depths a minute earlier, both scores deduct the same prior ascent. If the prior ascent was larger, both totals are negative.

That second check matters. If B's earlier depth lay strictly between the two target depths, the corrections could have opposite signs. We checked both the sign on the next step and the full correction for the previous step in the [original formula](../third-listener-depth/score.py). Both agree in all 51 nominal comparisons. This identity holds for any future B depth. We used the availability of the following minute in selection and never scored its movement.

| March 2015, B | Included | C unavailable | C <5 m | C ≥5 m, gap to B <10 m | Identical score | Opposite directions |
|---|---:|---:|---:|---:|---:|---:|
| 2, 061a | 70 | 32 | 21 | 0 | 17 | 0 |
| 2, 061c | 138 | 138 | 0 | 0 | 0 | 0 |
| 19, 078b | 7 | 0 | 4 | 0 | 3 | 0 |
| 31, 090c | 31 | 0 | 0 | 0 | 31 | 0 |
| Original | 246 | 170 | 25 | 0 | 51 | 0 |
| Repaired | 248 | 170 | 27 | 0 | 51 | 0 |

**Clocks.** Mapping C through B changes no class. Could a timing error put B between the two target depths with at least 10 m on either side? We allowed separate errors for B and C for every decision, including clock combinations that could never hold together. At each eligible B sample, only the deepest or the shallowest eligible C in the [time ranges](PLAN.md) is needed to test the two possible orderings. No combination works in either selection. Thus even the upper bound is zero, before requiring robust or nonoverlapping cases. No date, including the dominant 2 March, supplies one. This rules out a direction comparison on these fixed sets within those ranges. It leaves open reselecting events under different clocks. The identity of the full score was checked at nominal times only.

**Labels.** Repeating selection after [@sergey-nechaev's two repairs](../s19a-rows/README.md) keeps all original row and route keys and adds two on 2 March for B = 061a. Both have C shallower than 5 m. Among common keys the exact end time changes three times. Just one change moves a sample index, on both A and B. No class changes. A split row keeps its number for the first part, so a shared key need not mean the same click sequence. Each version has as many distinct rows as decisions. These are repeated observations from the same three dates.

**Scope.** T-4229 asked about motion relative to A, with earlier movement and shifted times as controls. We did not re-estimate the behavioral result after repairing the labels. Even genuine responses could give identical scores with the two targets. Shared dive phase remains plausible. Focal assignment, reception by B and silence of C are unverified. The duplicate screen can miss common calls as documented for [S19A](../../SOURCES.md#s19a-retagged-deployment). The test covers vertical direction, without horizontal range. For a future target comparison, first find independent encounters with B between the two depths and verify timing, reception and prior movement.

The [listener guide](../../theories/current/listener-summary.md) and [listener map](../../theories/current/listener-map.md) still call for new synchronized observations. This technical check concerns a possible target substitution on the existing sample. Related checks include [tempo versus always moving towards the caller](../../theories/failed/companion-tempo-step.md), [choosing a feeding companion in Norway](https://github.com/DenisSergeevitch/whales2human/pull/333) and [dive timing on the same 31 March](https://github.com/DenisSergeevitch/whales2human/pull/5806). None supplies an independent replication here.

## Reproduce

Use Python 3.12 and NumPy (tested with 3.12.10 and 2.3.5). Keep all data outside the checkout. Set D to the external directory with the [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV and [S06](../../SOURCES.md#s06-depth-and-posture) v2 files in the layout of [inputs.sha256](../inputs.sha256). The nine files are sw15_ followed by a tag in the [plan](PLAN.md) and prh10.mat. Choose an unused path for the repaired CSV. From the repository root run

```sh
raw="$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
fixed="$D/third-depth-repaired.csv"
python3 -I experiments/s19a-rows/mend.py "$raw" "$fixed"
python3 -I experiments/third-depth-targets/replay.py "$raw" "$fixed" "$D/S06"
```

The replay checks the hashes of both CSVs and all nine MATs. It reads only pressure and sampling rate, applies the [pressure fixes](../../tools/s06.py) and checks that every retained sample is finite. Thus the original finite-window checks remove nothing. Selection columns in route order are Focal, duplicates removed, mapped, covered and worn, depth, gap and follow-up. The five counts give unavailable C, shallow C, small gap, same direction and opposite directions. The separate “identical” count also requires the same previous-minute correction. Expect

```
total [170, 25, 0, 51, 0] identical 51 class changes via B 0 possible opposite 0
total [170, 27, 0, 51, 0] identical 51 class changes via B 0 possible opposite 0
common, lost, added 246 0 2
changed end, A index, B index, class, identity, via, possibility [3, 1, 1, 0, 0, 0, 0]
```

The Dominica Sperm Whale Project collected the field recordings. Coda labels from [Assayag, Gero, Paradise and Diamant](https://doi.org/10.1080/09524622.2026.2684665), original table and repaired copy for local use only. Depth from [Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, v2](https://doi.org/10.17632/msvscjgtfp.2) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Only code, method and aggregate results are shared.

Codex designed the comparison, wrote the replay and checked it against two separately written implementations on common inputs. Their 246 and 248 records agreed field by field. Explicit pair enumeration also agreed with the bound using extrema. No independent human review is claimed.
