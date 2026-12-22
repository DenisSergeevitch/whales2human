# Plan · Does an ornament precede a change in chorusing, once position is held fixed?

**Frozen before any control below was computed.** Inputs, both from [S01](../SOURCES.md#s01-dominica-dialogues) at revision `7228c8e`: `sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`, and the authors' ornament labels `ornaments.p`, SHA-256 `8e37ba3e6ee9938286cc255be0a5fd07067fd8aa4b0393c8978e9968c1655f1d`.

## The claim

Sharma et al. (2024) report the one published result that has the form this repository is looking for: a specific sound that precedes a change in another whale's behaviour. An **ornament** is an extra final click on a coda. In their words, "ornamented codas from the leading whale are disproportionately succeeded by a change in chorusing behaviour from the following whale (Fisher's exact test, two-sided, odds ratio 1.56, p = 0.009)". The same section reports that ornaments sit at the beginning (odds ratio 2.00) and end (1.71) of call sequences. No page or open pull request here has tested it.

## What the published test computes

Read from the authors' public notebook `code/5-ornament.ipynb` (SHA-256 `e8baacd2335ea7c597abb34b557dfea5f0c8ad3128230083b12ef5f7c45a70d1`), as text; nothing was executed.

- **Block:** consecutive rows of one deployment with less than 12 s between consecutive starts.
- **Flag:** scanning a block from its start, two consecutive codas that start less than 2 s apart are both flagged 1 and skipped as a pair; any other coda is flagged 0. Whale identity is not used.
- **Change after coda j:** the opposite of its own flag occurs among the flags at positions j to j+4, the block's final position excluded; **or coda j is the last coda of its block.** Blocks of zero duration are skipped.
- **Groups:** ornamented codas, against unornamented codas with no ornament at positions j−4 to j+3.
- **Published counts:** 93 changes and 57 none after ornaments; 1,524 and 1,461 otherwise.

Two things follow from that reading and motivate the controls. The test names no leading or following whale: any coda by anyone can produce the change. And every block-final coda counts as a change, while ornaments are, by the same paper, over-represented at the ends of sequences.

## Prediction, in this repository's terms

- **Acoustic distinction:** an extra final click, as labelled by the authors.
- **Prediction time:** the end of the ornamented coda. **Caller:** its local role. **Recipient:** any role in the block. **Behaviour:** a flip of the flag within the next four codas. **Unit:** one coda; dates are reported beside it.
- **Expected direction:** more changes after ornaments (odds ratio above 1).
- **Strongest competing explanation:** position. Chorusing starts and stops at the edges of an exchange whatever is called there, and ornaments sit at the edges.

## Steps, fixed here

**R0 · Reproduction.** The published algorithm, all 3,840 rows, the authors' labels. Expected: 93/57 against 1,524/1,461, odds ratio 1.564, p 0.0094; and the two position tables, 41/594/100/2,893 and 37/598/104/2,889. If the counts differ, the difference is reported and every later step uses what this implementation gives.

**C1 · Without the block-end clause.** Block-final codas are removed from both groups. Reported with the share of each group that is block-final.

**C2 · Position and state held fixed (primary).** Strata are position class × own flag. Position class, first match wins: *first* coda of the block, *last*, *early* (positions 1–3), *late* (the four before the last), *middle*. Outcome as published. Statistic: the number of ornamented codas followed by a change, against 10,000 permutations of the ornament label within strata; two-sided p; the Mantel–Haenszel odds ratio beside it.

**C3 · The same test run backwards.** Flags as computed. The outcome is mirrored in time: the opposite flag among positions j−4 to j, the block's first position excluded, or coda j is the first of its block. Groups and strata are mirrored the same way. An ornament that *precedes* change should show more of it after than before.

**C4 · Unit.** The C2 odds ratio by recording date, for dates with at least five ornamented codas; the seven development dates and the six later dates separately; and one deployment per date, keeping the deployment with the most rows.

**C5 · Labels.** Ornaments recomputed from the paper's sentence — a coda with one more click than the nearest preceding or following coda of the same role within 10 s in the same deployment — compared with the authors' labels, and R0 and C2 repeated with them.

**C6 · Two roles required.** The flag is recomputed so that a pair counts only if its two codas come from different roles; R0 and C2 repeated.

## Readings

| Reading | Requires |
| --- | --- |
| **Survives** | C2 has an odds ratio above 1 with p < 0.05, **and** C3 backwards has p ≥ 0.05 |
| **Marks an unstable stretch, no direction** | C2 has p < 0.05 and C3 backwards also has p < 0.05 with an odds ratio above 1 |
| **Position accounts for it** | C2 has p ≥ 0.05 |
| **Mixed** | anything else |

**Abstain** if fewer than 50 ornamented codas fall in strata that also hold unornamented codas with both outcomes.

C1, C4, C5 and C6 are reported beside the reading and do not change it.

## Limits known in advance

- **Same recordings as the paper.** This checks a published analysis against a rival explanation on the data it was computed from. It is a reanalysis, not a replication, and says nothing about other populations.
- **All 13 dates are used**, as in the paper, because a reproduction needs the same rows. Six of them are spent in this repository ([F04](../theories/failed/dive-state.md)). No setting is chosen on any date; the development and later dates are reported separately.
- **Multiple tags on one date are not independent encounters.** The published counts treat every row alike. C4 reports what one deployment per date gives.
- **A recorder is not a listener**, role labels are annotations, and a missing annotation is not silence. A flag flip is an annotated timing event.
- **Reading the labels.** `ornaments.p` is a pickle. It is not unpickled: the script walks its opcode stream with `pickletools.genops`, which constructs no object, and accepts only a flat list of the integers 0 and 1. It holds 3,840 integers, 151 of them 1.
- Whatever the reading, this is a timing pattern on reused recordings and moves no progress-bar check.

## Verify

```sh
D="$HOME/whales2human-inputs"
python3 -I experiments/ornament_change.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --ornaments "$D/S01/ornaments.p"
```

## Already seen (exploratory disclosure)

The published counts and odds ratios quoted above, and the notebook's code and printed outputs. On S01: cross-role timing by lag ([T-1027](https://github.com/DenisSergeevitch/whales2human/pull/1027)), co-onset counts ([T-1002](https://github.com/DenisSergeevitch/whales2human/pull/1002)) and opportunity counts ([T-978](https://github.com/DenisSergeevitch/whales2human/pull/978)). Of the label file: its length and the count of ones. I had **not** computed anything about ornaments on S01: no position of any ornament, no flag, and none of R0 or C1–C6.
