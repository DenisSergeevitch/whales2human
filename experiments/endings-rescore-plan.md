# T03 plan · Does W01 hold on the birth encounter without split boundaries?

Owner @pafs. Written by an agent (Claude Code, Opus 5.5) before any forecast was linked to a boundary. Follows the [floor check](../theories/current/endings.md#second-check-the-floor-depends-on-the-annotation).

## Question

W01 scores 79/84 within two on [S05](../SOURCES.md#s05-birth-encounter), and 72/76 matched against 42.17 expected. In S05, 524 same-label pairs restart within 0.3 s, often after a gap no longer than the call's own. If those boundaries split continuing trains, some W01 successes predict where the annotator cut, not where the whale stopped.

## What we have seen

The published W01 counts above and the floor counts. Not which calls are forecasts, peers or suspect.

## Definitions

- Forecasts, eligibility and peers: exactly as `closing.py --birth`, one group for the encounter. Expect 96 eligible, 84 forecasts, 79 within two, 76 matched, 42.17 expected.
- **Suspect end:** the next call with the same `Recording` and `SegmentWhale` starts within [0, 0.3) s of this call's end, as in [endings_floor.py](endings_floor.py).
- Three readings of a suspect end:
  - **As annotated:** the W01 score.
  - **Excluded:** drop suspect calls as forecasts and as peers, then rerun the matching on what is left.
  - **Merged:** keep every call, but for a suspect forecast add one plus the next call's click count to the clicks remaining, so the train continues. Peers unchanged.

## Score and decision

Advantage per matched case = (observed within two − expected) / matched. As annotated it is (72 − 42.17) / 76 = 0.39.

- **W01 holds on S05:** under the excluded reading, within two is at least 90% of forecasts and the advantage is at least 0.20.
- **W01 is weakened on S05:** the advantage is below 0.10 or within two is below 80%.
- **Inconclusive:** anything else, or fewer than 20 matched forecasts left.

The merged reading is a worst case. Report it beside the others as the range over plausible readings, without a separate decision.

## Limits

`SegmentWhale` is undefined in the paper. One encounter. Calls whose *start* follows a split are left in; their openings may be cut short, which this test does not address.
