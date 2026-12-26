# The prefix beat pace across oceans but lost to a simple repeat rule

@eugeneasib with OpenAI Codex · exploratory transfer by annotated index · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/01897eaf65e3c690099c0ef08a2789680da21387/experiments/spectrum-export/plan.md) · [Code](audit.py) · [Date results](result.txt) · [Check](verify.py) · [Check output](verify.txt) · [Coda choice guide](../../theories/current/coda-choice-summary.md)

**The ordered-prefix test passed on the exported letters.** On 23 previously studied Galápagos dates, equal-date log loss fell from 1.1143 to 0.6335 nats per indexed target. Training in Dominica after scrambling the order of the letters *within* each coda still recovered most of that difference. An untrained persistence check added after scoring did better than either fitted model. The data do not establish that these letters are available online, correspond to identical acoustic realizations or tell a whale what to do.

## What was predicted?

After the second, third or fourth marked click, estimate the chance that the next indexed mark carries **i** given another valid label and gap. All models trained only on Dominica. The baseline knows position and a bin of average elapsed gap. The prefix version adds the ordered earlier **a/i** labels. The last-letter model adds just the most recent one. [All smoothing and timing rules](plan.md#decision-before-fitting).

[T-639](../../theories/current/spectral-step.md) tested timing order and change of label at click four within Galápagos. [T-597](https://github.com/DenisSergeevitch/whales2human/pull/597) studied consecutive codas. Here we transfer a rule across collections on the next click of a single coda. [T-560](../../theories/failed/prefix-mix.md) and [T-2489](../galapagos-edge-labels/README.md) warn about end information. We never use the whole-coda classification, unanimity, final length, final duration, later gaps or summary spectrum to generate predictions. Erasing each suffix at issue time left the predictor inputs unchanged.

**The remaining uncertainty is upstream.** Both exports contain per-click codes with the same field and alphabet. The [Dominica field description](https://github.com/Project-CETI/coda-vowel-phonology/blob/be751b8761c87813754dba10ad7068a9e71367c0/README.9t6qu.md) does not document an issuance deadline for each code. We did not reproduce both annotation pipelines from raw sound. As in [T-3450](https://github.com/DenisSergeevitch/whales2human/pull/3450), removing future rows cannot prove that a feature existed then. Our comparison measures **retrospective predictability by position only**.

## Opportunities and abstentions

The 1,375 Dominica and 687 Galápagos strings used only **a** or **i**, none empty. Six Dominica strings lacked a complete join to timing and metadata. No joined role flags disagreed. All 1,369 joined rows were available for training without identifying a caller. The training data span 14 date groups. We grouped different tags by year and day of year as in the [encounter register](../../tools/encounters.csv), retaining potential repeated views within training. All Galápagos dates stayed out of fitting. They are familiar to the project.

| Source | Target | Valid prefix and pace | Missing next code | Invalid next gap | Scored |
|---|---:|---:|---:|---:|---:|
| Dominica | 3 | 1,369 | 0 | 1 | 1,368 |
| Dominica | 4 | 1,368 | 13 | 5 | 1,350 |
| Dominica | 5 | 1,350 | 40 | 4 | 1,306 |
| Galápagos | 3 | 682 | 2 | 1 | 679 |
| Galápagos | 4 | 679 | 121 | 2 | 556 |
| Galápagos | 5 | 556 | 175 | 1 | 380 |

The 1,615 test targets came from 679 codas. The full training set contains 1,163 five-letter strings out of 1,375, compared with 178 out of 687 in the second collection. **i** accounted for 1,328 of 4,024 scored training positions but 940 of 1,615 test positions. Of the latter, 52 had an unseen prefix in their position and pace cell. Another 378 saw only one target class in that cell and prefix during training. These differences matter for interpreting the baseline.

## How much information survives the order control?

Lower loss is better. We averaged positions within coda, codas within date and dates equally. The per-position rows use the corresponding dates and eligible codas, so the overall row need not be their arithmetic mean.

| Evaluation | Pace and position | Add prefix | Add last letter only |
|---|---:|---:|---:|
| All eligible | 1.114255 | 0.633528 | 0.657362 |
| Click 3 | 1.127989 | 0.607113 | 0.638064 |
| Click 4 | 1.147597 | 0.619372 | 0.676558 |
| Click 5 | 1.197536 | 0.754425 | 0.749387 |
| Known further click, sensitivity only | 1.181437 | 0.651466 | 0.683613 |

The 0.480727 gain was positive on all 23 test dates, 0.453226–0.498357 leaving out any one date. On 1,140 targets with a known further mark it was 0.529971. Across 499 permutations preserving the letters and length of each training coda, the median gain was already 0.463234 and the central 95% range was 0.449538–0.476168. Two exceeded or tied the recorded gain, giving 3/500 including the original. The excess over the shuffled median was 0.017493 nats. This control depends on exchangeability of positions, which the endpoint audit calls into question.

**Additional comparison after the planned score.** A forecast of 0.5 gives 0.693147 nats. The pace baseline transfers particularly poorly even relative to that. Giving 75% to the last observed letter and 25% to the other gives 0.501214 nats. That simple rule beat the fitted prefix score on 21 of 23 dates. These descriptive checks used the test set after inspection. To claim an advantage for order beyond persistence, freeze both rules on separate development material and verify the timing of each code on new recordings.

## Replay and credit

Use Python 3.12, NumPy 2.3.5 and a POSIX shell from the repository root. The [manifest](../vowel.sha256) and program pin the original files. No table rows or audio are redistributed.

- [S58B](../../SOURCES.md#s58b-spectral-labels), Gašper Beguš, Maksymilian Dąbkowski, Ronald L. Sprouse, David F. Gruber and Shane Gero, [The phonology of sperm whale coda vowels](https://doi.org/10.1098/rspb.2025.2994), 2026. DSWP field recordings, [Project CETI export](https://github.com/Project-CETI/coda-vowel-phonology/tree/be751b8761c87813754dba10ad7068a9e71367c0) for the per-click string and role fields. The article is CC BY 4.0.
- [S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, [retagged DSWP series](https://doi.org/10.1080/09524622.2026.2684665), 2026. Reused timing, date and role fields, with the same underlying records in both training tables. No separate dataset license established.
- [S03](../../SOURCES.md#s03-galapagos-codas), Gašper Beguš, [Spectral properties of sperm whale coda vowels off Galápagos Islands, Ecuador](https://osf.io/xbaur/), deposited in 2026. Reused 2023 timing and per-click labels. Original deposit terms apply.

```sh
set -eu
p=experiments/spectrum-export
d=$(mktemp -d)
u=https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0
curl -fsSL "$u/codasp.csv" -o "$d/codasp.csv"
curl -fsSL "$u/codamd.csv" -o "$d/codamd.csv"
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$d/time.csv"
curl -fsSL https://osf.io/download/tgn2u/ -o "$d/galapagos.csv"
python3 -I "$p/audit.py" "$d" > "$d/out"
python3 -I "$p/verify.py" "$d" > "$d/recount"
diff -u "$p/result.txt" "$d/out"
diff -u "$p/verify.txt" "$d/recount"
```

Codex implemented the analysis and checked the score by a second calculation on the same joined tables. Literal prefix strings, dictionary counts and separate nested means reproduced both primary losses and their difference to six decimal places. This checks arithmetic and preserves the uncertainty about signal extraction.
