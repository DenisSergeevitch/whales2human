# T01 · The paired-start summaries do not forecast a listener's move

**No listener forecast is established.** The 45-row W02 summary records the
caller’s own movement. `descending` means the tagged caller was already
descending before click one; `away` means its next sustained visit to the top
10 m came at least 20 minutes after click five. In the 19-pair W03 summary,
`both_split` means both new calls met the split-five rhythm. Three pairs did.
Those three later starts preceded the earlier call’s second click reaching the
recorder. None of these tables records a separately identified listener’s
movement. These are exploratory reuses of familiar recordings.

The plan commit preserved the initial field-level reading. After review, the
result uses the definitions in the committed W02 and W03 documentation above;
no thresholds or outcomes were changed.

This audits the proposed W05 claim in [open PR #937](https://github.com/DenisSergeevitch/whales2human/pull/937), not a merged finding. The exact plan is
[here](../../experiments/listener-follow-audit-plan.md); reproduce the
arithmetic from the repository root with:

```sh
python3 -I experiments/listener_follow_audit.py
```

## What the summaries say

The 45 W02 event rows in `experiments/dive-events.csv` give this caller-side
contrast:

| Opening | Events | Caller already descending before click one | Caller away for at least 20 min after click five |
| --- | ---: | ---: | ---: |
| Fast | 20 | 17/20 (85%) | 19/20 (95%) |
| Slow | 25 | 2/25 (8%) | 2/25 (8%) |

This describes the tagged caller, not a listener. Five of the seven dates have
both speeds; none of the 45 rows contains a listener outcome. The existing
[fast-listener check](fast-listener.md) scored 0/9 fast and 2/28 slower
listener windows for a 3 m depth change after 20 s. In the [paired descent
check](../current/paired-descent.md), all 28 later-moving listener windows
came from four excursions on one date, and the potential listener was already
descending before the call. This audit adds no recipient prediction. It shows
why W02 caller outcomes cannot be presented as listener evidence and places
the separate W03 timing evidence beside those prior listener checks.

In `experiments/paired-starts.csv`, `both_split=1` means both new calls met
the split-five rhythm. Three of 19 pairs did so; 16 did not. All three joint
changes are within 250 ms, matching W03’s result of 3/4 within 250 ms vs 0/15
farther apart. The later starts precede arrival of click two from the earlier
call by 48.65160 ms and 115.49160 ms in two March 2015 examples, and 77.01667
ms in a May 2018 example. The source assignment for rows 1784/1785 is
especially uncertain, so the other two cases carry the stronger timing
challenge. Under the recorded assignments, the second click could not
initiate these starts along direct paths. This does not exclude click one, a
shared beat, a common event or shared movement.
| File | Rows | SHA-256 |
| --- | ---: | --- |
| `dive-events.csv` | 45 | `12b3e74147c3ee497712ee967bd9b88346ae4936aa61e3519be10cac7efb1429` |
| `paired-starts.csv` | 19 | `72b11eed24a749b91aa6f5bf2cf1fbfd6a1a18118c57215a18b3b3ea4113f6a4` |
| `two-tag-starts.csv` | 37 | `05cbdfcfc2e1eaeb6ebff70aff517d74b0cacde80a0368212f2e28849d6efcf2` |

## What this rules out, and what it does not

It rules out treating W02’s caller-side 19/20 vs 2/25 long-stay counts as a
scored listener forecast. It also rules out click two as the cause of the
three W03 joint split-five starts if their assignments and direct paths hold.
It does **not** show that another whale never responds, that click one was too
late, or that the rows identify two individual whales. The annotations do not
resolve echoes, direct propagation to a listener, hearing, or whether a
listener’s movement was already underway.

The next decisive test needs synchronized, independently localized caller and
recipient tracks, a continuously observed recipient movement series, measured
arrival time at the recipient, and a frozen comparison against the
recipient's pre-cue movement and the pair's shared state. Keep all views of
each encounter in one split and report every miss and ambiguous assignment.

## Sources and status

Exploratory reanalysis of the W02 and W03 committed summaries. W02’s 45 dive
decisions derive from [S01 Dominica dialogues](../../SOURCES.md#s01-dominica-dialogues)
and [S06 depth and posture](../../SOURCES.md#s06-depth-and-posture); W03’s
paired starts derive from [S01](../../SOURCES.md#s01-dominica-dialogues) and
[S04 May recordings](../../SOURCES.md#s04-may-recordings). No source files or
new external material were added. The original source tables, identities and
sound paths were not independently reconstructed here. This is a calculation
check and interpretation audit, not biological replication.
