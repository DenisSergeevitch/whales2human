# T02 · Did the wearer switch to a rhythm neither voice just used?

**Inconclusive.** Every switch came on 2 March 2015. All four forecasts
rewarded for anticipating a third rhythm came from one excerpt and covered
only three distinct returns. Removing that excerpt reversed the apparent gain.

@Oyshoboy · 2026-12-20 · exploratory search 4 of ten.
OpenAI Codex selected the question, froze [one rule](../../experiments/rhythm-choice/plan.md)
in `eaf9ca36`, wrote both calculations and ran the checks. This reuses
[shared rhythm](../current/shared-rhythm.md) recordings. [Switch contagion](type-switch.md)
and [copying](https://github.com/DenisSergeevitch/whales2human/pull/317)
are related. Here the question concerns where a switch goes, holding the
chance of staying put constant.

## Forecast

In [S01](../../SOURCES.md#s01-dominica-dialogues), take a nonwearer mark A
that differs from the last wearer mark B in its first two gaps. F means
the first gap is at least 30% longer, L means the second is at least 30%
longer, E covers the rest. At A's last annotated click plus 0.5 seconds
predict the next annotated B opening starting by ten seconds after that click.
A mark already underway or starting during the margin blocks prediction.
Boundaries are supplied retrospectively. A live system would need an end detector.

Start each family with weight one. In the preceding two minutes of the
same excerpt count each valid completed wearer call twice and others once.
Add four to B's last family, then normalize. This tracks local prevalence,
recent activity and persistence. Double the odds of the unused family
against A's family within the remaining switch probability. The opposite
rule doubles copying odds. A control substitutes A's last valid earlier
opening in that history, staying at baseline if it matches B. It preserves
local role and repertoire but can share a real longer-lived signal.

## Results

Positive gain means lower log loss than history alone. No model fitting,
parameter selection or sharing between recording dates. Every prediction
uses only prior marks and A for features. Quality exclusions also use
retrospective checks. Each nonempty date counts equally.

| Date | Tag | Repeat / copy / third | Baseline bits | Third gain | Copy gain |
|---|---|---|---:|---:|---:|
| 2014-04-16 | 106a | 1 / 0 / 0 | .199309 | 0 | 0 |
| 2014-04-24 | 114b | 0 / 0 / 0 | — | — | — |
| 2014-04-29 | 119b | 0 / 0 / 0 | — | — | — |
| 2015-03-02 | 061b | 10 / 5 / 4 | 1.139258 | .063554 | −.104175 |
| 2015-03-19 | 078a | 1 / 0 / 0 | .246640 | 0 | 0 |
| 2015-03-26 | 085a | 3 / 0 / 0 | .405004 | 0 | 0 |
| 2015-03-31 | 090b | 0 / 0 / 0 | — | — | — |
| Date mean | | 15 / 5 / 4 total | .497553 | .015889 | −.026044 |

Third-family loss was .481664 bits. Pooling cues gave +.050314 gain.
On 23 cues with a lag comparison, current A gained .016771 versus
.015028 bits for lagged A, both zero outside 2 March. Removing one scored
date gave gains from 0 to .021185. Zero fails the strict positivity guard.
Only one date of four required had switches and nine switch opportunities
fell short of ten. With one informative date, reused recordings and possible
repeat individuals, there is no defensible significance test against .005.

All five losses to copying had target CSV lines 145, 214, 616, 754 and
1257 (header line 1). At 143 → 144 → 145, B moved from E to A's F,
costing .192645 bits relative to baseline. All third outcomes were at
237, 254 (cues 252 and 253) and 257. Two **post hoc diagnostics** kept the
same rule. Counting only the latest cue per target gave +.007786 bits.
Dropping sw061b002_11093 gave −.009767. No other searches or threshold changes.

## Coverage and attribution

The seven selected views contain 13,891 clicks in 2,453 annotations across
101 REC excerpts. Set aside 860 wearer marks as cues. First exclusions
were 107 for quality, release or tied cue, 823 for overlap or margin,
405 for absent or unusable prior, 217 for agreement, zero prior echo
vetoes, 16 unknown returns and one unusable target. That leaves 24 cues
in 11 excerpts with 22 distinct returns. Missing annotations cannot show silence.

One tag per day, [suspected release cutoffs](../../experiments/dive.py)
minus 30 seconds and the [disputed wearer check](type-switch.md#cross-view-screen-post-hoc-after-review)
limit mistaken assignments. Equal-length gap vectors agreeing within
2 ms throughout also veto possible A/B echoes. Decimal times preserve
file precision. The tolerance cannot establish timing accuracy or direct
paths. Local roles can pool animals. Travel time, hearing, prior movement
and true identities remain unknown. Repeated calls in one bout could
reflect a shared situation. No listener or translation claim follows.
The six spent later dates were excluded. A decisive test needs new dates
with independently localized pairs, complete coverage and motion history,
with one forecast per return and disagreements across multiple pairs.

## Replay

Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas (2024), Project CETI
and Dominica Sperm Whale Project supplied dialogue timing and roles in
[Contextual and combinatorial structure in sperm whale vocalisations](https://doi.org/10.1038/s41467-024-47221-8).
See [S01](../../SOURCES.md#s01-dominica-dialogues) for version and terms.
The paper is CC BY 4.0. The GitHub data lack a separate license there.
Only original analysis and summaries are included.

From repository root with Python 3.12.8, standard library only, no manual labels.

```sh
D=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/data"
python3 -I experiments/rhythm-choice/score.py "$D/data" > "$D/results"
cat "$D/results"
python3 -I experiments/rhythm-choice/check.py "$D/data" "$D/results"
```

[Scorer](../../experiments/rhythm-choice/score.py) verifies SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`
and emits every forecast and miss. A fresh download reproduced identical output.
[Check](../../experiments/rhythm-choice/check.py) starts from adjacent wearer
calls and directly renormalizes switch probabilities. All 24 triples and
third gains matched to six decimals, date mean .015888555. This checks
arithmetic on the same recordings. Copy and lag scores use the main implementation only.
