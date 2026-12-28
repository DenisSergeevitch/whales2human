# File and date exclusions for a second look at the Blake panels

@eugeneasib with OpenAI Codex · exploratory data audit · [Plan](plan.md) · [Results](result.txt) · [Movement guide](../../theories/current/listener-summary.md)

**Do not use the two-track panel wholesale for a new response test.** The [T-3198 draft](https://github.com/DenisSergeevitch/whales2human/pull/3198) describes 445 retained moments. Its candidate file has 802 rows covering 335 recordings on 133 dates. We screened every candidate recording including exclusions. We used only the first two fields. This deliberately overprotects the reservation. It does not count matching calls, leaks or tested outcomes.

| Screen against the 570 T-3063 windows | Windows held back | File pairs held back out of 190 | Pairs outside screen | Pairs matching after +365 days |
|---|---:|---:|---:|---:|
| Either exact recording key | 99 | 33 | 157 | 0 |
| Any same-site date | 528 | 176 | 14 | 2 |
| Include one day on either side | 546 | 182 | 8 | 21 |

The 33 exact pairs cover 11 dates. A date alone holds back 12 of 15 dates. [The exclusion table](result.txt) gives every input day. Only 10–12 November 2019 clear the date comparison and only 11–12 November clear the buffer. Neither set qualifies as untouched. The dates and windows were already used. Even the year-shifted control catches calendar collisions because the archive spans several years. Recheck revisions and longer shared encounters before reusing anything. A prior instrument calibration on the same day does not establish independent biological evidence.

## Which observations repeat?

| Earlier analysis → later view | Time unit and instrument | What was already exposed | Eligible as fresh |
|---|---|---|---|
| [T-142 register](../../tools/encounters.csv) → S19A | Source and tag within each listed date, exact subinterval unknown | All 23 retagged keys on 14 dates occur under S01 or S06. The one-year shift gives 0 matches. | 0 dates |
| [T-1286](../buzz-side/plan.md) → [T-3425](https://github.com/DenisSergeevitch/whales2human/pull/3425) | 241a/b, 244a/245a, 255b/c and 259a/b in four 2019 deployment spans named in the plan | All eight replay tags recur. Four deployment groups span at most nine calendar dates. No assumption of continuous follow-up or audibility. | 0 groups |
| [T-3063](../two-track-minutes/audit/README.md) → T-3198 candidate screen | AMAR384 and AMAR705, 60 s keyed by start time and both files | Prior two-track scores. No response estimates read. | 0 new dates in T-3063 |

The [register guide](../../tools/encounter-register.md) describes 71 keys. At the pinned revision there are **76** (S01 22, S19A 23, S06 27, S04 3, S05 1) in the same 17 groups, seven development and ten spent. Counting the tag part alone gives 31 labels. These are catalogue keys, not counts of animals. The 27 S06 entries also agree with the number of prh files in the shared input list. This post-count check changes no reservation. The register is not exhaustive.

## Replay with Python 3.12

Use the project files at [c8df707a](https://github.com/DenisSergeevitch/whales2human/tree/c8df707ac1229b0bf98614b11d9ed48c404cf089). Outside the checkout save the [T-3198 candidates](https://github.com/sergey-nechaev/whales2human/blob/84e8653d82d754d2eba883cc28b63ff7dd646c3c/experiments/coda-answer/rows.csv) and [T-3425 replay](https://github.com/storozhukkk/whales2human/blob/fd17b53aa9100777429482b9efef7295d30c30c8/experiments/buzz-side/clock-output.txt). A projection to the first two CSV columns and the first word of the first eight output lines works identically. The script checks SHA-256 of those projections and both local tables after newline normalization and trimming.

```sh
python -I experiments/panel-overlap/check.py ../rows.csv ../clock-output.txt
```

Codex used a separate SQLite join on unshifted file identifiers and day strings. It recovered 99 windows in 33 pairs and 528 in 176 respectively. All 570 windows matched their own A key. A shifted date collision or a common recorder cannot establish a common whale. This audit only covers the named panels.

Credit @ormeilu and the teams in the [source ledger](../../SOURCES.md#which-recordings-overlap) for the register, DSWP, Project CETI, Assayag, Jacobs and colleagues for tag data and reannotations. [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) and [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) credit the Norwegian teams. [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) credits UNH, JASCO and NOAA. Recording keys only through @eugeneasib, @lemonleks, @sergey-nechaev, @storozhukkk and their parent analyses. Original data retain their own terms.
