# Does A's opening pick a sole participant or just the first starter?

T02 · 28 December 2026 · @ormeilu with OpenAI Codex · exploratory

Closest is [#2102](../who-next/README.md) on the same 13 Dominica dates below. If a match signals selective continuation despite a noisy race to go first, it should beat recent activity and turn order when **both** candidates starting before A repeats cancels their directional advantage, even where first-place scoring loses.

I know the parent's 307 issues, 182 choices, 40/87 order hits vs 57 for recency, its linked-choice artifact, [#3391](../trio-middle/README.md) timing bounds and the results of [#1050](../../theories/failed/trio-replies.md), [#3705](../../theories/current/record-match.md) and [#111](https://github.com/DenisSergeevitch/whales2human/pull/111). [#3955](https://github.com/DenisSergeevitch/whales2human/pull/3955) considers two subsequent starts after a final click and changes the history model. Here keep #2102's opening and weights fixed. Test how scoring the whole interval between A starts affects the comparison. See [shared rhythm](../../theories/current/shared-rhythm.md), [listener](../../theories/current/listener-summary.md), [choice](../../theories/current/coda-choice-summary.md), [chance](../../theories/current/chance-summary.md), [paired map](../../theories/current/paired-recipient-map.md) and [requests](https://github.com/DenisSergeevitch/whales2human/issues/1062). No new localized trios identified. No reserved data, fits, claim about absence of a response or progress check. This audit can bound the effect of credit for shared turns on a known forecast.

## One view per date

Use only [S01](../../SOURCES.md#s01-dominica-dialogues) dialogues by Sharma et al. (2024), DSWP collection and annotation, CETI curation. [Pinned input](../who-next/inputs.tsv) line 1, revision 7228c8e, SHA-256 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2. Identical [Zenodo copy](https://doi.org/10.5281/zenodo.10817697) CC BY 4.0, link only. [Development and spent](../../tools/encounters.csv), respectively, in date order:

* 16, 24, 29 April 2014 (106a 114b 119a), 2, 19, 26, 31 March 2015 (061b 078a 085a 090a).
* 1, 7, 10 April 2015 (091b 097a 100b), 24 April and 12, 13 May 2016 (115b 133b 134a).

Exclude all other views including S06, S19A, clips and other tags of these events. Reproduce the parent with May 12–13 pooled. Also pool March 31–April 1 for all new comparisons given [possible continuity](../../theories/current/paired-recipient-map.md). No split across these dates. No individual generalization.

## Make the choice at A's third click

Copy [#2102](../who-next/plan.md). Header 1, REC[2:6] tags above. Within each full REC order by TsTo then line, segment at consecutive start gaps >8 s. Keep all marks. Round TsTo, ICI1 and ICI2 individually to nearest even microsecond. Require both A gaps in [20,600] ms. Reject tied A onset or competing onset through click three inclusive. Reject ties anywhere in segment history [A onset −30 s, A onset). B and C are latest two distinct other Whale numbers, B more recent. Require both latest openings with same gap limits and third clicks strictly before A onset. No backfill. Verify against prefix alone and insert a competing onset exactly at issue (must veto).

B,C history weights start at 2,1. Add for each its number of starts plus immediate A→it adjacencies in history plus two if last among these adjacencies. Normalize for B share. When B and C have opposite nonzero signs of ICI1 minus ICI2 and A has a nonzero sign, double the matching weight then normalize again. Controls: reverse A sign, or average loss over every circular shift including zero of A signs across all issues per segment and ordered triple, holding references fixed (offline, breaks drift). Also score fixed recency 2/3 and neutral 1/2. All forecasts share the same contemporaneous histories and group conditions. Shared pace, movement, range, call overlap and observation bias remain possible. No ending, future label or follow-up enters the forecast.

## Follow through A's next start

First reproduce #2102. Immediate next start by A onset +8 s inclusive, reject ties then lag <100 ms from issue then A or outsider, score B=1 C=0. For the new endpoint retain the issue list. In order:

1. Treat exact REC sw061b002, sw061b003, sw061b004 and sw100b003 as unresolved throughout using [#2595's published list](../one-name/counts.txt) derived with Assayag et al. S19A. Repeat separately with those numbers read literally for annotation sensitivity only.
2. Within the segment through A onset +8 s inclusive require another A onset. Otherwise open, never infer silence. Stop at first such A inclusive. Any tied onset in this follow-up including a tie with closing A, then first start <100 ms after issue, then any role outside A/B/C before closure makes the interval unresolved, in that priority order.
3. Before closure count distinct candidates. B alone scores 1, C alone 0, both or neither 1/2. List both separately from neither and identify first in shared turns. This target is half plus half the difference of the two presence indicators. No assumption of continuous audio, exact simultaneity or biological absence.

Only local marks on one receiver clock. [Known faults](../../tools/known-faults.md) include missing clicks, repeated labels and conflicting wearer credits. No wearer claim, no pairing, no 133a, no cross-device offset. Echoes, direct path, sample precision, drift, filtering, masking, onset in progress, independent identity and arrival at B or C are unresolved. Check sensitivity excluding issues with rows 52 or 129 among A/B/C and separately keeping only issues spaced >8 s by A onset greedily from first per segment, even if unresolved. Keep rotation pools unchanged.

## Decision and checks

Mean squared error on closed, resolved intervals within group then equal nonempty groups. Demand ≥40 resolved on ≥4 groups and ≥15 updates across ≥3 groups as in #2102, otherwise inconclusive. Require history loss minus updated loss ≥0.005 (parent scale), positive in every single-group omission and lower updated loss than all controls. Missing a numerical gate with support fails the fixed rule. Any success would only concern recorded marks. No independent-trial p values.

On the same intervals show the change if both go to the first starter, and extremes giving each shared interval entirely to either B or C at will. For each issue compare the two squared losses at both endpoints. Their difference is linear in credit. Average minima and maxima separately using unchanged weights. Repeat bounds on **all** issues with resolved credits fixed including shared halves and each unresolved credit free in [0,1]. These are score bounds with frozen histories, not reconstructions of consistent whale identities. Show group and cue counts, omissions, every miss by line, and compare the first and shared credits. Independently reconstruct from source using a second implementation.

Run with Python 3.11+ from root, CSV outside git:

```sh
python3 -I experiments/before-repeat/score.py "$CSV"
python3 -I experiments/before-repeat/check.py "$CSV"
```
