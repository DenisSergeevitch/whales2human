# Plan · How robust is the W03 paired-start synchrony association?

Status: **frozen before scoring.** Owner @Serouce. Parent
[W03](../discoveries/paired-starts.md). Related:
[#43](https://github.com/DenisSergeevitch/whales2human/pull/43) (April array
assignment failure). Input: the published derived
[paired-starts.csv](paired-starts.csv) (19 coded opportunities, 5 recordings).

## The question

W03 reports that within 250 ms, **3 of 4** close pairs both changed to split-five
rhythm, against **0 of 15** farther pairs, with a same-file rotation expectation of
0.98 (4/252 rotations as high). The discovery page already cautions that the
histories overlap, the observations helped shape the rule, and widening to 300 ms
gives 3/8. This page **quantifies** that fragility: the full boundary-sensitivity
curve, leave-one-recording-out and leave-one-date-out, the overlapping-history
structure, and the exact rotation tail.

## Fixed design (decided before scoring)

| Setting | Choice |
| --- | --- |
| Unit | One coded opportunity (adjacent cross-role start pair). Group by recording and by date. |
| Rule | Unchanged W03: close = lag_ms ≤ cutoff; joint = both_split. Replay the published rotation null (cyclic shift of both_split within recording, preserving order). |
| Boundary curve | Cutoffs 150, 200, 250, 260, 300, 350, 400, 500 ms: close joint / near, farther joint / far. |
| Leave-one-out | Drop each recording and each date in turn; report close joint / near at 250 ms. |
| Overlap | Count pair-pairs within a recording that share a call (overlapping histories). |
| Margin sign | Tabulate margin_ms sign for joint vs non-joint close pairs. |
| Caller / recipient | Local acoustic tracks; roles retrospective, may pool callers. **No identity, hearing or recipient claim.** |
| Independence | The 19 opportunities are reused launch data → exploratory reanalysis, not replication. |

### Frozen descriptive gates

- **Boundary-robust** if the clean separation (all joint changes close, zero farther)
  holds for every cutoff in [200, 300] ms; otherwise **boundary-sensitive**.
- **Leave-one-date-out fragile** if dropping any single date leaves fewer than 2
  close joint changes.
- Report the rotation mean and tail exactly. The overall verdict is descriptive
  (W03 is already labelled exploratory); this page does not overturn W03 but
  quantifies how much of the association rests on the tuned boundary, two dates and
  three events.

Gates fixed now; none relaxed after scoring.

## Data already examined (exploratory scouting, labelled)

Before freezing I scouted: boundary curve (clean 3/4 vs 0/15 only at 250 ms; 200 ms
gives 2/3 vs 1/16; 300 ms gives 3/8 vs 0/11); leave-one-recording-out (2/2 or 2/3);
leave-one-date-out (drop 2015-03-26 → 1/1); rotation mean 0.976, 4/252; shared-call
pair-pairs (sw085a003: 3, sw140b: 2). The three joint pairs all have negative margin
(−48.7, −115.5, −77.0 ms); the close exception 1796/1797 has +28.9 ms. These are
exploratory; the formal analysis re-derives them with an independent check. Gates
fixed independently.

## Verification plan

- `experiments/w03_robustness.py` reads paired-starts.csv, reproduces the launch
  250/300 ms result and rotation, prints the boundary curve, leave-one-out tables,
  overlap counts, margin-sign table and the descriptive verdict.
- `experiments/w03_robustness_check.py` is a **second implementation** (own reader,
  own rotation via explicit permutation enumeration; imports neither the analysis
  nor paired_starts.py) that must agree on every published count.
- Only derived aggregates and scripts committed; the input CSV is already in the
  repo (no new source data).

## Review correction (2026-12-21)

The maintainer noted that the largest joint lag is 235.8 ms. At 240 ms the split
is 3/4 vs 0/15, at 260 ms 3/5 vs 0/14 and at 300 ms 3/8 vs 0/11. The exact split
is therefore not unique to 250 ms. Wider cutoffs keep all three joint events near
and dilute the near fraction. Frozen launch guards are unchanged.
