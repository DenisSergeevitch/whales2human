# Three apparent type adoptions began before even the first gap was complete

[T-5870](https://github.com/DenisSergeevitch/whales2human/pull/5870) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory

[Fourteen annotated changes](own-last-type.md) go toward the immediately preceding role's type. **Five begin before that preceding coda ends. In three of the five the next role starts before the preceding coda's second click.** No complete gap of the proposed cue is available on that recorder clock. The other two overlaps each leave just one gap. Both were readable by an early classifier.

This checks information about A at the first mark of Y. It never asks the classifier to predict what Y will do. Y could change course during its own coda, hear other cues or have been on the same rhythm all along. The full labels were used to select switches.

## The five overlaps

[Dialogue](../../SOURCES.md#s01-dominica-dialogues) line numbers count the header as 1. Positive margins put the second recorded click of A before Y. Margins were recomputed directly after scoring for illustration.

| A → Y | Y start minus A's second click, ms | Prefix reading of A | Published type of A |
|---|---:|---|---|
| 1784 → 1785 | −48.65 | abstain | 1+1+3 |
| 1794 → 1795 | +74.95 | 5R2 | 5R2 |
| 1917 → 1918 | −115.49 | abstain | 1+1+3 |
| 2978 → 2979 | +136.92 | 1+1+3 | 1+1+3 |
| 3728 → 3729 | −102.84 | abstain | 1+1+3 |

On a direct path with the same sound speed, going from A through Y to the recorder cannot arrive earlier than A's direct signal. Under those assumptions the start of Y in the three negative cases cannot be a response to hearing the complete first interval. Missed direct paths, echoes or assignments to the wrong source break that reasoning. As in [#5694](../current/fast-entries.md), a start and a later choice of rhythm need separate tests.

## The accuracy check failed

Trained on 2,614 annotations from 72 printed dates in 2005–2012, the nearest-mean reader recovered all 26 cue labels from four gaps. Restricting it to complete gaps available strictly before the next start gave the following results.

| How Y changed | Read by Y onset | On overlapping calls | Read 100 ms earlier | Always 1+1+3, all / overlaps |
|---|---:|---:|---:|---:|
| Toward A's type | 11/14 | 2/5 | 10/14 | 10/14 · 4/5 |
| Away from a shared type | 8/12 | 4/8 | 7/12 | 6/12 · 4/8 |

The plan required retaining at least 80% of full hits and a majority on overlaps. Both conditions failed for the 14 adoptions. Every miss there was an abstention. A guess of the most frequent training class even got four overlapping adoptions right without listening. This illustrates why recovering a label alone cannot demonstrate an informative exchange.

Omitting each of the six adoption dates left 8/11 to 9/10 correct overall and 1/4 to 1/2 on overlapping adoptions. No omission passed both requirements. All 26 cases survived the additional second-view and suspect-row exclusions. The 2015–16 switches, also represented in S19A, are already studied. They may share calls and animals. We retain the published roles even though numbers restart. The earlier training catalogue does not make this selected case series a new test of copying.

## Reproduce

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/3ba93a5a34fbfdb1666a547f533baf03c27e2591/experiments/before-switch/plan.md) · [Code](../../experiments/before-switch/analysis.py) · [Cases, dates and omissions](../../experiments/before-switch/result.txt).

Run `python3 -IB experiments/before-switch/analysis.py DATA` at repository root with Python 3.12. Put the two [S01 files](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv and sperm-whale-dialogues.csv in DATA. The program checks four digests, recomputes decisions in unscaled coordinates and tests that changing future intervals leaves the prefix unchanged. Direct subtraction from onsets and ICI1 separately checked all five overlaps. No raw audio, fit of the original type labels or inference about silence.

DSWP and Shane Gero collected and annotated the recordings. Sharma, Gero et al. and Project CETI released the tables under the terms in S01. @rashevskiivv supplied [the #5543 cases](../../experiments/own-last-type/cases.csv) following Gapar's preprint, @lemonleks the [paired views](../../tools/coda-pairs.md). Only derived checks are included.

Next, follow [all eligible turns](../current/coda-choice-summary.md) with two localized sources and known arrival uncertainty. Test whether the first gap helps predict a *later* interval of Y above its own history, including turns with no change of type.
