# Does an extra-click label agree across recordings?

[T02 · Shared rhythm](../theories/current/shared-rhythm.md) · [Plan, prior knowledge and additional checks](ornament-agreement-plan.md) · @ZabelinK with OpenAI Codex · exploratory source audit · 21 December 2026

**Only 11 of 407 candidate links between recordings have an ornament on either side. Four agree positive and seven disagree.** In two disagreements the relative times of all clicks agree within 0.2 ms. In the other five, the shorter train can be aligned to the longer one within 2 ms by skipping internal marks. Every such alignment retains the final mark.

An ornament is a contextual label for an extra final click. The result matters for forecasting. Choosing a recording can change the supplied cue even when the last click lines up. An analyst should check click marking and the context on both views before treating the label as a property of the focal sound alone. We have no ground truth for matching or for the label.

## What was already known

Sharma et al. (2024) define ornaments relative to nearby calls. @AlexVolkov31 in [#66](https://github.com/DenisSergeevitch/whales2human/pull/66) and [#98](https://github.com/DenisSergeevitch/whales2human/pull/98) checked caller credit and timing across recordings, including a five- versus six-click mismatch. See also [#110](https://github.com/DenisSergeevitch/whales2human/pull/110). @vdor in [#115](https://github.com/DenisSergeevitch/whales2human/pull/115) and @sergey-nechaev in [#1034](https://github.com/DenisSergeevitch/whales2human/pull/1034) restricted the ornament comparison to one tag per date as a control. @crimeacs in [#116](https://github.com/DenisSergeevitch/whales2human/pull/116) checked pairing and @9yocat-rgb in [#392](https://github.com/DenisSergeevitch/whales2human/pull/392) studied earlier and later neighbors. [#1052](https://github.com/DenisSergeevitch/whales2human/pull/1052) asks whether a **change in chorusing** favors the time after a supplied ornament. Here we ask whether **the input label itself** agrees between candidate recordings. [#1045](https://github.com/DenisSergeevitch/whales2human/pull/1045) studies missed clicks on a different array.

All 13 dates were previously used. The first reconstruction defined the five-start comparison knowing that recorder choice mattered on date 090. The [release plan](ornament-agreement-plan.md) distinguishes results already seen from the additional controls. No listener behavior, effect of hearing, or independent forecast is evaluated.

## Match without using the label or click count

Use all 3,840 S01 rows. Take each of the ten pairs of tags sharing a date, including those with no qualifying window. Compare five consecutive starts on each tag in source order. Each within-tag gap must be positive and below 12 s. Subtract the corresponding onset times across tags. Require a range of at most 20 ms across the five differences. This allows one local clock shift with residuals at most 10 ms.

Reject the entire window if any constituent has another possible partner in any qualifying window of that tag pair or another onset within 20 ms on its own tag. Collapse overlapping windows into unique row pairs within each tag pair. Read the supplied indicators in dialogue file order. The order of the four counts in the replay is neither, right only, left only, both.

|Tags|Windows retained|Neither|Right only|Left only|Both|
|---|---:|---:|---:|---:|---:|
|078a/b|1|4|0|0|1|
|078a/c|3|6|0|0|1|
|090a/b|160|226|4|1|1|
|091a/b|42|64|2|0|0|
|119a/b|62|89|0|0|1|
|133a/b|3|7|0|0|0|
|078b/c, 100a/b, 106a/b and 114a/b|0|0|0|0|0|
|Total|271|396|6|1|4|

The headline 400/407 agreement includes 396 double negatives. Among positive marks across the two sides, 8/15 have a positive counterpart. The two positive agreements on 078 reuse one row. Connecting all linked rows yields 403 components, 393 all negative, three all positive and seven mixed. Dropping every link touching a reused row gives 390 double negatives, two double positives and the same seven disagreements. A component need not be a single biological event. Most material comes from date 090. No binomial independence assumption across these links is justified.

## What differs within the calls?

Set each train's first click to zero and accumulate the printed gaps using integer picoseconds for arithmetic. This does not imply picosecond accuracy. For different lengths, try every ordered subset of the longer train keeping its first click. Require every retained click to fall within the stated tolerance of its counterpart. “Interior only” means at least one match exists and **every** feasible match keeps the last click too.

|Tolerance|Equal-count links matching / 396|Disagreements there|Unequal-count disputes matching / 5|Interior only among those 5|Interior only among 6 unequal double negatives|
|---|---:|---:|---:|---:|---:|
|0.5 ms|281|2|3|3|1|
|1 ms|293|2|4|4|1|
|2 ms|307|2|5|5|1|
|5 ms|351|2|5|5|1|

The flagged side is longer in all five unequal-count disputes. At 2 ms none matches the shorter train as a prefix. Four of the six unequal double negatives also admit an alignment at 2 ms, three as a prefix. Thus interior differences are possible without a positive label. The subset check was exploratory after observing the prefix failure. It does not distinguish an omitted mark from an added mark, an echo, overlap, a different caller or a false alignment.

## Can local context account for the difference?

Check each immediate predecessor or successor of the same local role within ten seconds on the same tag. A reference one click shorter on either side reproduces five of seven splits, including one equal-count case. Allowing any role in the immediate-neighbor search reproduces four splits. This comparison need not reproduce the original labeling procedure.

* **090.** The two five-click trains differ by at most 0.0333 ms after alignment to their first click. The recorded local role pattern and the sequence of counts for the focal role differ. A neighbor one click shorter exists for the flagged view alone.
* **091.** Both seven-click trains open their 13-start blocks. Relative click times differ by at most 0.1845 ms. All 13 positions link. The focal call and the other two calls within ten seconds have the same counts, with relative click differences at most 0.2001 ms. Neither view has a one-shorter same-role neighbor. Only the flagged view starts its deployment at this call.

For the second comparison define blocks on a tag by consecutive gaps below 12 s. Rename roles by order of first appearance within each block. Compare block position, the block's full role pattern, the ordered counts for the focal role throughout the block, position and length in the source REC, and all counts and relative onset times within ten seconds on either side including the focal call. Round those lags to 10 ms, ties to even. **117 links agree on all these fields**, with 114 double negatives, two double positives and the 091 split. A deterministic rule restricted to those fields cannot reproduce both supplied labels. When we additionally match whether the call starts its deployment, 116 links remain and the sole split drops out. Absolute role numbers, deployment boundaries, more precise timing, wider context and other annotation inputs are outside the first comparison. This logical comparison does not require the two rows to be the same physical call.

## Check the alignment

|Selection|Links|Either positive|Disagreements|Equal count within 2 ms|Disagreements there|
|---|---:|---:|---:|---:|---:|
|Five starts, 20 ms|407|11|7|307|2|
|Five starts, 5 ms|379|9|6|299|2|
|Five starts, 50 ms|387|11|7|296|2|
|Seven starts, 20 ms|344|7|6|255|2|

The isolation distance changes with the tolerance. A looser clock tolerance need not increase the count. The five-start 20 ms screen yields zero qualifying windows across 221 different-date tag pairs. Distinct dates can have very different rhythms and recording lengths. This comparison supplies no false-match probability for the same date.

1. Refit the shift using the midpoint of the range of the other four time differences. Requiring every supporting window to predict the focal difference within 10 ms retains 405 links including all seven disputes. At 2 ms it retains 330 including six. The initial screen already used the focal times.
2. In an additional check omit one position in each five-start window **during matching**. Try every position. Use only the four remaining starts to set the 20 ms range criterion. Allow a positive gap strictly below 24 s across the omitted position and below 12 s otherwise. Use no focal isolation rule. Require a unique partner in each direction across these candidates before checking the omitted time. There are 446 candidate links and 436 unique both ways. At least one supporting prediction is within 10 ms for 411, every prediction for 404. Both retain seven disagreements. At 2 ms the counts are 360 and 320, both retaining six. The 23 different-date candidates all miss 10 ms. Other windows can use a focal call as an anchor. This check uses source order and future starts.

Selection favors complete runs. Matching by onsets can join distinct calls from a shared rhythm, and individual windows can use different clock shifts. A role number is local to the deployment. No acoustic source separation, localization or travel correction is implied. A useful next test would hide the published labels and compare independent annotations of the same raw channels, including internal clicks, deployment boundaries and surrounding calls, before evaluating any subsequent behavior.

## Inputs and replay

[Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas with Project CETI and the Dominica Sperm Whale Project (2024)](../SOURCES.md#s01-dominica-dialogues) supply the dialogue CSV and the [indicator file](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/ornaments.p) at revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e`. The paper and the checksum-identical dialogue CSV on Zenodo have CC BY 4.0 terms. No standalone license identified for the indicator file. Link only. The reader verifies both SHA-256 digests and checks a fixed literal byte layout without loading serialized objects.

Codex implemented the analysis and separate checks of the clock matches, graph components, click alignment and context comparison. CPython 3.13, standard library. Set `D` to the parent of `S01`. Expect one test confirmation followed by five JSON lines for the four panels in the table and the different-date check.

```sh
python3 -I -B experiments/ornament_agreement.py --test
python3 -I -B experiments/ornament_agreement.py "$D/S01/sperm-whale-dialogues.csv" "$D/S01/ornaments.p"
```
