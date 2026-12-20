# Does a surprise at click three carry to the other voice?

@GusevV1987 · Codex chose this exploratory test following [W03](../discoveries/paired-starts.md) and [T02](../theories/current/shared-rhythm.md). [#8](https://github.com/DenisSergeevitch/whales2human/pull/8) forecasts an opening and [#11](https://github.com/DenisSergeevitch/whales2human/pull/11) tests disruption during overlap. Here B has already made two clicks. Can A tell us when B's **third** will land, even given B's first gap?

Before scoring I read the launch results and open PRs, checked the [S01](../SOURCES.md#s01-dominica-dialogues) header, hash and recording/role counts. No new outcomes inspected. These are reused annotations. No fresh replication or claim about a particular whale hearing A.

## Freeze the opportunity at B's second arrival

- Use the seven [development dates](README.md#which-recordings-count) only, one tag per day fixed by most table rows (ties alphabetical). In date order use sw106a, sw114b, sw119a, sw061b, sw078a, sw085a, sw090a. No stitching or wearer inference. Group within exact REC, sort by TsTo then source row (header is 1). Use nearest microsecond for starts and each gap.
- One opportunity per B row. A is the immediately previous start and must have a different local Whale label. P is the latest start of B's label before A. Require P to start within 20 s before B and A within 5 s before B. Require P3 at least 100 ms before A1 and A3 at least 100 ms before B1. Reject tied starts of P, A or B. All five known gaps (P1→2, P2→3, A1→2, A2→3, B1→2) must be 15–600 ms inclusive. No requirements on the ends of calls. Reject possible copies if A and B first gaps differ by at most 2 ms and their starts are at most 1 s apart. Labels and groupings are supplied retrospectively. Different labels do not rule out echoes or errors.
- At B2 predict time to B3. Score only an annotated third click 15–600 ms later. Tally missing or out-of-range separately, never as silence. A and B could both be following a common rhythm. B has already started, so the target is timing within a call, never initiation.

## Two forecasts on exactly the same cases

Hold out each whole date in turn. For each query take the 15 closest scorable triples on other dates (ties by B row, abstain with fewer than 15). Distance is summed absolute difference on these features divided by these scales, respectively.

| Inputs at B2 | Scales |
| --- | --- |
| B first gap, P first and second gaps, A first gap | 20, 50, 50, 50 ms |
| B1 minus A1, B1 minus P1 | 2, 5 s |
| Other annotated starts in [B1 − 5 s, B1) within REC | 3 starts |

Predict the median B second gap of those neighbors. Add **one quarter of A's surprise**, its actual second gap minus the same neighbors' median A second gap. A late third click should predict a later B3, an early one an earlier B3. No clipping. Also compare simply repeating B's first gap. No tuning.

## Try to break it

- Primary saving in ms = mean absolute error without the cue minus error with it. Average within date then equally across scored dates. Report counts, wins/ties/losses, every miss by source row and the range after dropping each date from the score. Recheck after removing the largest date from both training and scoring (earliest on ties). Also score the fixed predictions excluding any triple with another start between B1 and B2 or an A or P click within 2 ms of any of B's first three clicks. This collision check alone uses future information.
- Rotate A surprises forward by one scorable opportunity cyclically in time within each REC and ordered role pair. Compare real and displaced forecasts only in groups of at least two. Shared short-term conditions can survive this shift.
- Give following every advantage. Compute the **largest** equal-date saving possible for *any single weight from zero to one* on the same surprises, even letting it see the answers. Check the endpoints and every in-range weight where a forecast is exact. Piecewise linear error cannot do better in between. This is an in-sample bound, never a new forecast.
- Inconclusive below 50 scored cases or four dates. Otherwise retire the quarter rule if saving is below 2 ms (the scale of the duplicate tolerance) or it fails to beat repetition. A candidate also needs positive saving on every date omission, on the refit and collision check, and to beat rotation on at least 20 rotatable cases. If only these checks fail or lack support, call it inconclusive. No threshold search. Independently reconstruct cases and scores. Next test on new recordings would need independently localized voices and blind click marking.
- Replay from the repository root with Python 3.11+ and the pinned S01 file in [the setup](README.md#start-with-one-file). Run `python3 -I experiments/third_click.py "$D/S01/sperm-whale-dialogues.csv" --cases`.

## Clarifications before scoring

New question. A gain available only after B starts fails T02's requirement to forecast a joint switch before B enters. This test cannot decide that earlier question. The sample overlaps the studies above.

“Largest” means most scored cases. For the rotation check require at least 20 scored opportunities in total across rotatable groups. On that identical subset the real quarter-rule forecast must have strictly smaller date-equal mean absolute error than the shifted forecast. Otherwise a candidate stays inconclusive. Neither change alters a forecast.
