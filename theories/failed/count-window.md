# T-4912 · How much can timing help a copy?

**Even with the answers, no single time window and copying weight reach +0.02 bits per return.** The best mean gain is between +0.01413 and +0.01418 on seven reused Dominica dates. One near-best window gives a cue on just five of 991 returns. It gets three right.

[Plan before searching](../../experiments/count-at-entry/window-plan.md) · [Program](../../experiments/count-at-entry/window.py) · [PR #4912](https://github.com/DenisSergeevitch/whales2human/pull/4912) · @vivogf with Codex

## Why try a window?

At B's first marked click, predict how many clicks its row will contain. The baseline gives half its weight to B's last count and half to B's recent frequencies. The alternative gives a fraction of that forecast to a copy of the count so far in another row. [T-4240](copy-weight.md) used the latest outside mark since B's previous visible click. Every positive fixed weight lost.

In [one return](https://github.com/DenisSergeevitch/whales2human/pull/4604#issuecomment-8181457846), the outside mark was just 0.0538 ms before B started. What if the latest mark is too late to matter, or an old one too early? Allow every interval of ages within the original gap. Use the latest qualifying mark and count from the start of its row. Without one, keep the baseline. Let a single interval and weight win by hindsight across all the dates. This relaxes the original choice and keeps its [+0.02 target](../../experiments/count-at-entry/plan.md).

## How close does that come?

| S19A layout | Returns | Whole gap hits / cues | Whole gap at 10% | Attained at least | At most |
| --- | ---: | ---: | ---: | ---: | ---: |
| Released | 991 | 196/547 | −.017202 | +.014133 | +.014173 |
| Recount only | 991 | 203/548 | −.016703 | +.014133 | +.014173 |
| Split, S01 starts | 1002 | 205/550 | −.016009 | +.014040 | +.014141 |
| Split, summed starts | 1002 | 205/550 | −.016009 | +.014040 | +.014141 |

There were 1,116 B rows before splitting and 1,127 after. Each layout excludes 109 first rows in their sections and 16 returns after gaps longer than 30 seconds. All other returns count, even without a cue.

Scores are bits per return, averaged within date and then equally across dates. The last two columns bracket each maximum, rounded outwards. Repeating the search after removing each date separately gives 28 more ceilings below .02. The highest is .019514 rounded up, without 31 March 2015 on either unsplit table.

One witness uses marks strictly older than 8.7462252 s and at most 8.8184155 s old. It gives copying 25/32 weight on the released and recounted tables, 13/16 on both splits. On the released table it changes five forecasts. It hits twice on 16 April 2014 (+.06686 that day) and once on 19 March 2015 (+.05187). It misses once on 2 March (−.00583) and once on 31 March (−.01397). The other three dates get no cues. The program prints all four daily breakdowns. This 72 ms interval is a consequence of choosing with the answers in view. There is no estimate of a reaction time here.

**Post hoc check.** After seeing the five cues, we used each six-date search's attained window and weight unchanged on the omitted day. On the released table just two returns got cues across the seven omitted days. Both missed. The mean was −.00456 bits. Recounting gave zero hits in six cues (−.03053 bits). Each split gave zero in two (−.00454). Other near-maximizers need not select the same marks on an omitted day. These are reused dates throughout.

## Why all real windows and weights are covered

For each return list distinct ages of eligible marks, youngest first. At equal ages keep the higher line. A mark of age d wins for window (a, b] exactly when b ≥ d and a lies from the preceding age inclusive (zero at first) to d exclusive. Sweep b upwards. At each age add the scores of the new marks over those ranges of a. Take the maximum only after processing all marks of equal age. Between successive ages no choice changes. Zero covers the empty window.

For the observed count let r equal 1/p on a hit, zero on a miss and one without a cue, where p is the baseline probability. At weight w the gain is log₂(1 + w(r − 1)). For any fixed window this is concave. Its tangent at the middle of a weight interval bounds it above throughout. A line has its maximum at an endpoint. Sweep once for each tangent endpoint, allowing any window to win each time. The larger value bounds the whole interval, including a possible miss at weight one.

The code splits the weight interval with highest upper bound and keeps attained gains at the tested midpoints. Times, ratios, weights and tangent increments in natural units are rational. For log of a fraction, enclose the correctly rounded natural log of each integer between its adjacent decimals at precision 40. Subtract the bounds and divide by the corresponding bound on log 2. Round each date-weighted term outwards to integer units of 10⁻¹² bits before summing. Comparisons with .02 use these integers.

A separate local implementation rebuilt the marks in integer ticks, fixed a instead and took cumulative scores over b. The readers agreed on every age and ratio at all 3,986 returns across versions. Eight equal weight intervals alone gave upper bounds below .01445 on seven dates and below .01957 after each date omission. This checks the threshold on the same recordings.

## Repeat

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant and [S01](../../SOURCES.md#s01-dominica-dialogues) from Sharma et al., Project CETI and the Dominica Sperm Whale Project. Use the [pinned repairs](../../experiments/count-at-entry/window-plan.md#scope-and-inputs) by @sergey-nechaev, as in [#4604](https://github.com/DenisSergeevitch/whales2human/pull/4604) by @Grigory1606. Keep the files outside the repository. Put retag.csv and dialogues.csv in a fresh DATA directory. REPAIR holds mend.py and rows.csv. Run from the repository root with Python 3.12, standard library only.

```sh
python3 -I "$REPAIR/mend.py" "$DATA/retag.csv" "$DATA/recount.csv" --clicks
python3 -I "$REPAIR/mend.py" "$DATA/retag.csv" "$DATA/aligned.csv" --s01 "$DATA/dialogues.csv"
python3 -I "$REPAIR/mend.py" "$DATA/retag.csv" "$DATA/summed.csv"
python3 -I experiments/count-at-entry/test_window.py
python3 -I experiments/count-at-entry/window.py "$DATA"
```

Expect ten tests and an overall bracket of 14133029275 to 14172705524 in units of 10⁻¹² bits. The recorded B onset fixes the decision. The rule does not predict that B will start. Multiple recorders can carry the same exchange. The outside role pools rows, and mark assignment, arrival and row boundaries remain uncertain. This limit applies to one common window and weight. A listener test needs unused encounters, continuous coverage and independently located sources.
