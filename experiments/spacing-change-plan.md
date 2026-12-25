# Does one voice's change in spacing predict how much another changes?

@Oyshoboy with OpenAI Codex. Exploratory. Read the published S01 summaries
and related work, including [T-52](../theories/failed/regularity.md) and
[#264](https://github.com/DenisSergeevitch/whales2human/pull/264) on CV levels,
[#73](https://github.com/DenisSergeevitch/whales2human/pull/73) on duration
switches and [T-310](../theories/current/reciprocity.md) on direction.
No new scores viewed. Here a move toward **more even** spacing also
predicts a bigger reply change, in either direction, even at constant tempo.

Use [S01](../SOURCES.md#s01-dominica-dialogues) pinned dialogues, development
only, tags 106a 114b 119a 061b 078a 085a 090a. Exact REC, local A=2 and B=1.
Use the first three gaps (20–500 ms each), population CV × 100, ignoring
order and speed. At A4 + 2 ms require latest prior A and B starts within
20 s before A and fourth clicks before A, no B click during A through
decision. Issue once per prior B in decision order. Score first B onset
after decision only if 0.25–8 s later and measurable. No inference from
missing rows. Reject competing marks within 2 ms through measurement,
near copies (onsets within 1 s and three gaps within 2 ms when available)
and retrospectively disputed B credits (another same-day tag's role 1
matching three gaps within 2 ms). Roles may pool whales. Arrival at one
tag cannot verify hearing or preparation.

Predict absolute B CV change. For each held-out date use median outcome
of nine nearest training cases by summed absolute differences. Inputs are
prior B CV, current A CV (both /10), A and B onset lags (/10 s), count
of starts in previous 20 s (/10), log spans of both A calls and prior B,
and their coarse classes (max/min >1.5, one per mismatch). Tie by cue
line. Rival explanation is persistence and shared repertoire. Add 20%
of absolute A CV change minus its median among those neighbors (difference
times 0.2, floor forecast at zero). Compare also to zero change.

Primary gain is baseline minus augmented absolute error averaged within
date then across dates. Require ≥30 returns on ≥4 dates else inconclusive.
Nonpositive gain retires this rule given support. Candidate requires ≥0.5
points, beating zero change, positive after each date deletion with refit,
whole-date sign tail ≤0.05 (descriptive), and beating a one-step circular
cue-change shift within REC on ≥15 movable cases with refit. Also require
positive gain on unchanged A class and on ≥1 s leads separately (same fits).
Other outcomes inconclusive. Report exclusions, dates and all misses by
line. Replay with python3 -I experiments/spacing_change.py input.csv.
Independently recount from consecutive B pairs. No cutoff retries.
