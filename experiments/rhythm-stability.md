# Expanding the adult reference from 82 to 177 pairs

**Inconclusive sensitivity check on [#1076](adult-practice.md).** The
[amendment](rhythm-stability-plan.md) followed local scoring. No new
Tweak data entered the calculation. The required 5R1 omission is undefined.

With the same weighting, the first two pairs per adult run of at least
three calls gave .034351 (52 pairs of 1+1+3) and .049159 (30 of 5R1).
Adding short runs and later pairs lowered the first mean and raised the
second. The expanded sample covers nine adult dates. Tweak varied more on average in both types.
The comparison survives removing Fork or any one adult date. Joint matching
on coda duration and repetition spacing is too sparse to separate the
difference from context. One juvenile male on 19 March 2015 versus eight
adult females cannot establish an effect of age, sex or learning.

## Sample and measure

[Plan](rhythm-stability-plan.md) at 5cd750d8, following #1075 and #1076 on
previously examined data. The [script](rhythm_stability.py) reuses the
15 deployment matches from [Tønnesen et al. Table 1](../SOURCES.md#s196t-tag-inventory),
[Sharma et al.](../SOURCES.md#s01-dominica-dialogues) and
[Assayag et al.](../SOURCES.md#s19a-retagged-deployment). Role agreement is
retrospective. Shared annotation errors, echoes and unobserved calls remain
possible. Of 1,223 adult wearer marks, 309 failed agreement, 380 overlapped
and 99 had rival credits. Another 113 were outside the selected types and
82 were singletons. All 63 remaining runs contributed, including 22
two-call runs. Tweak contributed the same three triples as before.
Expanding selection added adult observations only.

Divide each of four gaps by total coda duration. Sum the four absolute
changes in these shares between adjacent repetitions. Higher L1 means more
variation. Average pairs within runs, runs within animals and adult animals
equally by type. Pairs can share calls. The table gives mean L1 and pair count.

| Caller | 1+1+3 | 5R1 |
|---|---:|---:|
| Tweak | .113141 (4) | .116889 (2) |
| Adults | .030009 (115) | .056257 (62) |
| Atwood | .044089 (14) | .065825 (15) |
| Fork | .027072 (35) | — |
| Jocasta | .019615 (4) | .074435 (6) |
| Pinchy | .033454 (39) | .047226 (8) |
| Sally | .037429 (11) | — |
| Sam | — | .031965 (17) |
| Sophocles | .019873 (2) | .071370 (1) |
| TBB | .028535 (10) | .046721 (15) |

Tweak exceeded each caller mean, but individual pairs overlap.
Fork rows 1317–1320 reached .130412, above Tweak’s maximum .125281
for 1+1+3. Fork alone supplied ten same-day adult pairs (.039321).
No adult 5R1 pair qualified that day.

## Checks and limits

- Tweak minus adults was .083132 and .060632 respectively. Removing Fork
  leaves .082642 and .060632. Leaving out each adult date yields
  .081399–.085478 and .053953–.064268. Removing 19 March from both groups
  removes Tweak entirely. Omitting each Tweak 1+1+3 run leaves .088353 or .077911. His only 5R1 run cannot be omitted.
- Disjoint pairs gave .117280 vs .029578 and .123930 vs .054052.
  Euclidean distance, largest share change and equal run weights retained
  the direction. An independent adaptation of the #1075 selection and
  NumPy arithmetic reproduced both primary means.
- The planned nearest adult by summed absolute log ratios of mean duration
  and onset spacing averaged .092683 and .049387. Only two and one distinct
  adult pairs were selected respectively. Atwood rows 7–8 served three
  times. Four of six juvenile spacings fell below the adult range.
- Additional descriptive checks after scoring used larger/smaller ratios
  capped at 1.05, 1.10 and 1.20. With duration alone at 1.10 all six
  juvenile pairs had lower adult comparison means. Requiring both duration
  and onset spacing left 1/6, 1/6 and 3/6 supported respectively. At 1.10
  the only supported pair was 5R1 rows 1533–1534 (.123930 vs .046345 for
  17 pairs from five adults). No reliable joint comparison across both
  types is possible. The caps were not part of the frozen decision rule.

Next compare multiple juveniles and adults of both sexes recorded across
days at overlapping tempos with independently verified calls.

## Replay

Use Python 3.11+ and the [same two inputs as #1076](adult-practice.md#replay).
The script checks hashes before scoring. From the repository root run

```sh
python3 -IB experiments/rhythm_stability.py "$HOME/whales2human-inputs"
```

@alitsvin with Codex. The parent agent replayed the analysis and checked
the means with a separate adaptation of the #1075 selection. Both use
the same material. There is no independent replication.
