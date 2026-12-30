# W01 · Does a mapped slowdown warning still point to the same next start?

2026-12-29 · @SeiOkami with Codex · exploratory annotation audit.

[#4347](../../theories/failed/w01-entry.md) found 8/20 warnings versus 13/20 at click nine for the next listed start of another local role. [#1187](../w01-overlap.md) found near-identical cue marks across releases for matched W01 **endings**. Here the cue can survive reannotation while a different prior turn or next start changes the recipient forecast. We compare the releases on fixed opportunities and count where the two levels of agreement diverge.

## Inputs and opportunities

Reuse the seven #4347 recorder dates with their original half-open attachment windows in seconds.

| Date | Tag | Window |
| --- | --- | --- |
| 2014-04-16 | sw106a | 9925–30598 |
| 2014-04-24 | sw114b | 0–23339 |
| 2014-04-29 | sw119b | 0–31572 |
| 2015-03-02 | sw061b | 0–26738 |
| 2015-03-19 | sw078a | 0–35538 |
| 2015-03-26 | sw085a | 0–34153 |
| 2015-03-31 | sw090b | 0–32423 |

Use S19A (Assayag, Gero, Paradise and Diamant, DSWP, no clear separate table licence) SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` and S01 dialogues (Sharma et al. and DSWP, CC BY 4.0 archive) SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. #4347 and #1187 already used these groups. No raw rows leave local storage. Group by date and keep one tag per date. Use decimal TsTo and cumulatively add up to nClicks−1 ICI values, stopping at missing, nonfinite or nonpositive gaps. S01 tag is the first six REC characters. Use within-tag clocks without merging tag clocks or reading printed dates. Include onsets in the attachment window and require nonempty REC and Whale, plus Bout in S19A.

Rebuild #4347's opportunities on S19A. The first eight A gaps must each be ≥15 ms and the first two ≤230 ms. Require median of the first six in [30,60] ms. If either first gap is ≥100 ms, use the six after the greater of the two (first on tie). Let t be click nine and require t+10 before detachment. Within Tag/REC/Bout, the latest other-role onset strictly before t must be within 10 s and precede A's onset. Its preceding distinct onset must be at most 30 s earlier. Break time ties by lowest physical CSV line (header is 1). Reject any B mark in [A onset,t). Keep the first A per (Tag,REC,Bout,B,last B onset), ordered by (t,line). B's target is its first onset in [t,t+10]. Retain missing follow-up as unknown.

## Portability and decision

Link calls by same tag and unique mutual agreement within ±1 ms on onset and both initial gaps before checking any later marks. Repeat with S01 onsets shifted ±30 s each. Any shifted link stops the comparison. S01 has no Bout. For each linked A, inherit its S19A bout for mapped calls only, requiring those calls also share A's **full S01 REC**. A whole opportunity is unresolved if any otherwise readable unmapped S01 onset on that REC falls in [t−40,t+10]. Using S01 A and labels, replay the same opening, B selection and target rule in this mapped group. Keep the original opportunity roster. No S01 replacement A or substituted link. An eligible warning is the mark completing the first gap ≥100 ms from click nine through t+10. Compare timing within 1 ms or paired abstentions. If the S01 opening fails, cue portability fails. If no A link, cue portability is unknown. At both warnings and click nine, use strict (alarm,alarm+2] for hits. Abstention misses. Report both B-history anchors and the target as same linked events, changed, or unresolved. No-target cases are unresolved, as is a required anchor without a unique link. Compare hits only when both use the same target, even if prior histories differ.

Retain all rows during selection. Afterward, exclude entire cases touching flagged S19A rows as A, either anchor or target, or with such a row onset or usable mark in [t−40,t+10] in the same Tag/REC/Bout. Apply this window and member check to known S01 lines 52, 129 and 3514 in linked A's REC in S01. Do not create neighbors. Run a separate panel omitting cases with A/B mark coincidences ≤1 ms in any compared A, B anchor or target, or any gap <15 ms in those rows. The [#4592 inventory](https://github.com/sergey-nechaev/whales2human/blob/10adfd0e015aedc4486f2325b11192cbf93173a4/experiments/s19a-rows/rows.csv), credited to @sergey-nechaev, supplies the S19A physical lines below.

` 106, 110, 156, 161, 166, 169, 175, 176, 182, 269, 293, 396, 465, 550, 552, 555, 558, 644, 779, 781, 859, 860, 883, 892, 896, 1013, 1038, 1072, 1194, 1198, 1206, 1237, 1238, 1340, 1347, 1376, 1379, 1391, 1432, 1458, 1473, 1637, 1644, 1645, 1650, 1657, 1695, 1699, 1753, 1802, 1843, 1882, 1883, 2197, 2238, 2254, 2420, 2452, 2459, 2555, 2571, 2605, 2708, 2773, 2774, 2838, 2860, 3137, 3165, 3228, 3313, 3367, 3368, 3415, 3462, 3641 `

Count per date and pooled, then omit each date. One resolved episode with a preserved warning but changed anchors or target refutes exact transfer. Missing links are indeterminate. Give the lower and upper counts of failures if all unresolved episodes favor or oppose transfer. This does not test contact, hearing, silence, or a biological listener. No movement, IPI or wearer identity enters the audit.

Run `python -I experiments/w01-next-role-transfer/check.py retag.csv sperm-whale-dialogues.csv` with user-provided inputs and both digests verified. A second implementation rebuilds opportunity, linkage and score counts without importing the scorer.
