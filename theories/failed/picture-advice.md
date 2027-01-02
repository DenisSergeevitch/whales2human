# Revised votes changed none of 373 two-reader decisions on planted picture candidates

T-5942 · [#5942](https://github.com/DenisSergeevitch/whales2human/pull/5942) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/ee51f7690ec11d6fd14f300c5727771d5348b1ca/experiments/picture-advice/plan.md) · [Analysis](../../experiments/picture-advice/analysis.py) · [Output](../../experiments/picture-advice/result.txt) · Related [#3287](https://github.com/DenisSergeevitch/whales2human/pull/3287)

## Did the revised picture labels recover missed planted clicks at a cost in false additions?

**Adding only unanimous votes to the program recovered one extra true click and added one false mark, both before and after revision. A single-vote rule gained one more false mark after revision.**

[#3287](https://github.com/DenisSergeevitch/whales2human/pull/3287) · [Ending guide](../current/ending-guide.md)

The [study of buzz endings](../current/buzz-ends-in-sound.md) cautions that the early picture readers consulted another model. We tested what changed in a specific recovery rule. Keep every program detection and add a candidate only if both readers mark it as belonging to the row.

| Rule for 118 planted positives and 255 negatives | Missed | False additions including program errors |
| --- | ---: | ---: |
| Program | 6 | 2 |
| Both votes, earlier or revised | 5 | 3 |
| Either vote, earlier | 5 | 4 |
| Either vote, revised | 5 | 5 |

All 373 decisions stayed identical under the two-vote rule, even when comparing individual candidates. Thus the prediction of lower total error fails. Under the one-vote rule, the revised calls add one false mark on 23 May 2019 in the buzz family, and remove none. If missing a target costs one and adding a false mark costs c, revisions change the loss by zero with two votes and by c with one.

The 871 remaining rows lacked a planted binary comparison. Blank votes never count as endorsements. The result concerns 211 buzz and 162 call candidates in the old sheets and does not replace the later test of complete endings. Readers could still make the same error together.

## Scope and next test

Only printed candidates in the old sheets have paired votes and planted truth. This cannot measure errors on sounds that received no picture or the causal effect of advice. Randomize access to advice on matched unseen images and retain a complete ledger of planted targets, including those without an image.

These are exploratory checks on reused tables. All dates are spent, and repeated recordings and annotations can share the same animals. Nothing here establishes caller identity, a listener response, or a biological replication. No change to the progress bar.

## Reproduce the counts

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (University of New Hampshire and JASCO, NOAA NCEI), [S01](../../SOURCES.md#s01-dominica-dialogues) (Sharma, Gero and colleagues) and [S744C](../../SOURCES.md#s744c-buzz-counts) (Zaffina and colleagues) via @maksim201242 #3287, old picture votes against planted truth. The source ledger gives credits, archive links and terms. Only derived summaries are used. No audio or underlying tables are redistributed.

From the repository root, run the following with Python 3.11 or later, standard library only.

```sh
python3 -I experiments/picture-advice/analysis.py | diff -u experiments/picture-advice/result.txt -
```

Expect no differences. The [plan](../../experiments/picture-advice/plan.md) pins inputs and rules. The [program](../../experiments/picture-advice/analysis.py) checks file digests before counting. Paired switches match the differences of independently counted confusion tables. All ten date omissions leave the unanimous contrast at zero. See the [complete output](../../experiments/picture-advice/result.txt).
