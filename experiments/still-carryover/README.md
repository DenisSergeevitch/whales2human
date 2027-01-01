# T-5072 · Reproduce the earlier-call depth forecast

[Result](../../theories/failed/still-carryover.md) · [#5563](https://github.com/DenisSergeevitch/whales2human/pull/5563) · @AlexandrYZ with OpenAI Codex

The [plan](plan.md) at `d35d049eba` precedes scoring. Commit `c498a21840` preserves the score and [additional blend question](challenge.md). Original outcomes were known. This is an exploratory recalculation on the [same dates](plan.md#frozen-inputs-and-opportunities). No new encounters or manual choices.

## Inputs

- The Dominica Sperm Whale Project collected the recordings. Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026) provided the [S19A retagged table](../../SOURCES.md#s19a-retagged-deployment). Retrieve only the CSV at the revision below. Its separate terms are unclear. No table redistributed.
- [S06 v2](../../SOURCES.md#s06-depth-and-posture), Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen (2024), CC BY 4.0. Use only @stanislavliepa's [#5159 summaries](../still-bouts/README.md#inputs) of pressure changes, errors and line numbers. No raw pressure processing here.
- Use [deployment bounds](../behaviour-labels/deployments.csv) from #1632, the [S5064R repair index](../../SOURCES.md#s5064r-s19a-repair-list) by @sergey-nechaev, [shared marks](../../tools/shared-clicks.csv) and [second views](../../tools/coda-pairs.md). SHA-256 checks in [score.py](score.py) cover all inputs.

Of 3,933 parent rows, 157 lacked usable labels and 1,423 were wearer-labelled. Of 2,353 other-labelled rows, 45 lacked history, 775 failed the depth band, 1,301 failed stillness and 194 lost to spacing. All 38 selected rows on ten tags had follow-up and passed the additional history coverage check. Earlier calls of either label can enter the history even when ineligible as targets. Each history uses only its target's recorder. Filtering both targets and histories removes ten targets, including both 119 views. A missing mark does not establish quiet.

## Repeat

From the repository root with Python 3.9.6 or later, standard library only:

```sh
set -eu
tmp=$(mktemp -d)
CSV="$tmp/codas.csv"
curl -fsSL 'https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv' -o "$CSV"
d=experiments/still-carryover
python3 -I "$d/score.py" "$CSV" > "$tmp/result.txt"
python3 -I "$d/check.py" "$CSV" > "$tmp/check.txt"
cmp "$tmp/result.txt" "$d/result.txt"
cmp "$tmp/check.txt" "$d/check.txt"
```

Expect silent comparisons. [result.txt](result.txt) gives 38 cases, then 28 filtered. Each case lists source line, numbers of earlier ends by label, observed change minus trend in metres, three multipliers and five absolute errors in table order. Positive gain means smaller error. Each slope is the right derivative of mean absolute error at zero. The program uses rational arithmetic on printed inputs and checks synthetic ties, divergence and cutoff invariance.

[check.py](check.py) reads the parent's second case list, reconstructs signed deviations from its two absolute errors, evaluates cumulative ramps at three instants and counts uncovered time between adjacent endpoints. It checks every printed case against [result.txt](result.txt) within 0.000001 and recomputes grouped losses and slopes using nested means. [check.txt](check.txt) shows 2.494849 m for trend and 6.073972 m for the primary rule. This verifies the calculation on shared summaries. It cannot verify the original labels or pressure measurements.
