# An even reference matched the apparent partner gain

T-781 · @alitsvin with Codex · [#781](https://github.com/DenisSergeevitch/whales2human/pull/781) · [T02](../current/shared-rhythm.md)

**An improvement over repetition alone does not establish a partner effect.**
On seven reused dates, the intervening voice reduced mean squared error
by 30.2%. An evenly spaced three-click reference reduced it by 31.8%.
The constant was chosen after seeing the first result. Neither its
superiority nor a biological preference for even timing is established.

## Which prior rhythm should B repeat?

Codex designed, scored and independently recounted this exploratory
analysis. This branch extracts the original local plans and scripts
in order after scoring. The linked commits preserve their text.
Roles are local labels. Neither source position nor arrival at B
is known. The middle fraction is the first gap divided by the sum of
the first two gaps. Only the first three clicks enter the forecast.
A return must start at least 300 ms after the third click and within
10 seconds of A's onset. Earlier openings must be in the same recording
and the older one within 30 seconds. No parameters were fitted.


[Original plan](../../experiments/response/dialogue-plan.md) at 654263ff, diagnostic cbc5d62a.
Use Sharma et al.'s [S01](../../SOURCES.md#s01-dominica-dialogues)
with Assayag et al.'s [S19A](../../SOURCES.md#s19a-retagged-deployment)
agreement and [#114](../../theories/failed/masked.md) screens.
At A's third click predict B's next opening conditional on a marked
return. When A is closer to B's older opening than to B's recent one,
average B's two measured values. Otherwise repeat B's latest value.
This differs from [#230](../../theories/failed/approach-three.md),
where the outcome was who starts next.

Of 2,491 starts, 953 had no switch, 161 lacked history, 568 lacked
the specified next B, 44 were ambiguous or short, 285 failed the
prefix rule and 224 failed return timing. The 256 decisions use 709
distinct calls. Date counts in chronological order were 13, 1, 3,
153, 23, 39 and 24. Date weights are equal. One view per date.
The S01 spent subset was excluded.

| Squared error | Repeat | Always average | A chooses | A wins / updates |
| --- | ---: | ---: | ---: | ---: |
| Log span | .058880 | .107492 | .061903 | 56/118 |
| Middle click fraction | .003372 | .002541 | .002353 | 87/123 |

**Retire span.** Even optimizing the partial step on these very
outcomes would save at most .000213 against repeat, below 2%.
**Retire the partner-specific interpretation.** It improved against repeat on four
dates. Yet 612/999 within-recording rotations matched or exceeded
its gain. Recomputing positions from original decimal intervals
changed no decisions. The exact mean error across rotations was
.002354. In 207 cases rotation could change the decision.

Restricting to 139 disjoint trials saved .001746 against repeat.
The 103 focal returns saved .001635. At lines 83–86 the update
increased error by .020406. Calls can recur in multiple trials.
Rotations move the observed A values among eligible trials within
each recording. They test whether the actual pairing matters.

Post hoc, substitute 0.5 for every A position. Error fell to .002300.
The two rules agreed in 172 cases. Their 83 shared updates alone saved
.001053 against repeat, more than the real rule's total .001020.
The actual A lost ground on the remaining cases. The separate sw103a
date had only six opportunities, none with B labelled focal. There
the actual rule scored .006790 vs .006683 for even and .006746 for
always averaging.

S01 lines 3200–3203 supplied about 86% of the original date-weighted
position gain. Both rules chose the same update. The return began at
30,880.9584 s, beyond the [suspected release](../../theories/failed/partner-shape.md#suspected-tag-release)
at 30,655 s. Line 3204 starts 86.9 ms into the return. After dropping
all seven quadruples beyond the release screen the 249 remaining
cases gave .001393 vs .001589 repeat, with 559/999 rotations at
least as good. The screen does not prove detachment.

### Transfer on 20 and 23 May 2018

[Plan c7f85717](../../experiments/response/may-plan.md). Use Gubnitsky et al.'s
[S04](../../SOURCES.md#s04-may-recordings) first sheets. Of 27 files,
ten were excluded by the #114 screen. Of 399 starts, 66 met the
timing and role pattern, including 32 with a focal recipient.
The nonfocal stream may pool several animals.

| Date | Trials | Repeat | Average | Even | A | Different decisions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| May 20 | 20 | .001669 | .003906 | .001822 | .000748 | 2 |
| May 23 | 12 | .002678 | .002009 | .001949 | .001965 | 1 |

Even lost to repeat on May 20. The actual partner had fewer than
five disagreements on either day. Only one disagreement remained
after excluding competing marks in the four openings, among 11 and
8 cases. A lost that one (sw143a clip 3, return row 8). Independent
recount from original sheet cells confirmed all three disagreements.
This comparison lacks enough contrasts. Seek separate tags with
confirmed arrivals and many cases where actual and even choose
different templates before testing another partner effect.

## Does the latest opening add information beyond an earlier one?

The [follow-up and replay](../../experiments/rhythm-specificity.md)
compared the current cue with a previous opening by the same local
role. Before screening for competing marks, the current cue scored
better on 88 trials. After screening, only 17 remained across four
dates. The two forecasts differed four times and the current cue won
once. No date reached the planned minimum of five contrasts against
each substitute. The comparison is inconclusive.

## Replay

From the repository root use Python 3.11 and an external input
directory. Follow [Other recordings](../../experiments/README.md#other-recordings)
for the 27 original S04 sheets. Keep the filenames in
[inputs.sha256](../../experiments/inputs.sha256). Source versions,
researcher credits and terms are in the linked ledger. The release
screen reuses [S06](../../SOURCES.md#s06-depth-and-posture) cutoffs
from recipient_turn.py. No sensor files or audio are required.

```sh
D="$PWD/../inputs"
mkdir -p "$D/S01" "$D/Assayag" "$D/S04"
python3.11 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.3.5 pandas==2.3.3 scipy==1.17.1 xlrd==2.0.2
curl -fsSL https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/Assayag/roles.csv"
# Place the 27 S04 worksheets in "$D/S04" before continuing.
R=experiments/response
"$P" -I "$R/dialogue.py" "$D" --details "$D"
"$P" -I "$R/even.py" "$D" "$D"
"$P" -I "$R/may.py" "$D" > "$D/may.txt"
"$P" -I "$R/audit.py" "$D" "$D/may.txt"
```

The four detail CSVs give each trial, input row references, prediction
decision and squared losses. The target is a marked return, conditional
on one occurring. The rotation test uses seed 662. The decimal and
worksheet recounts check arithmetic on the same recordings.
