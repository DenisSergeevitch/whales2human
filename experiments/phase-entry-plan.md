# T02 · An interruption of the wearer's own pause

@AlexVolkov31 with OpenAI Codex. Exploratory, before this count. We have seen
these recordings and #110, #125, #134, #461, #465 and #493. #493 counts joins
after a wearer starts. Reverse the direction and anchor on a predicted pause.
Do other voices enter when the wearer B is about to break its own schedule?

- S01 one view per date (106a 114b 119a 061b 078a 085a 090a, then the spent
  091b 097a 100b 115b 133b 134a). Separate S04 check on the May worksheets,
  excluding the two unclear sheets as in #134. Within REC or sheet use role
  1 or Focal 1 as B, pool other labels as A. Exclude ambiguous same-day
  cross-tag credits (same length, each gap within 2 ms), nonbinary May
  labels and overlapping B histories. Do not bridge clips.
- Predict at t = one second after B's annotated end. Prior silence between
  the two latest B series must be 2–15 s, so repeating it predicts no start
  in the next second. B has not restarted by t. Require a mark at or beyond
  t+1 in the clip. Exposure is any marked A onset in (t−1,t]. Compare B
  returns in (t,t+1] to landmarks without that onset, within tag and date.
  All absences concern annotations. This is retrospective event selection.
- Greedily pair in time order without reuse, nearest previous silence
  (within factor two), then nearest B duration (within 0.75 s), then row ID.
  Give dates equal weight, report paired hit difference, misses and exact
  one-sided date sign flips, largest-date removal and all exclusions.
  Repeat with the A window moved by +3 and −5 s (only within clip bounds).
  Challenge by dropping B returns in the first 100 ms after t from hits.
- Require ≥12 pairs over ≥3 dates and both exposures. Otherwise inconclusive.
  Reject a gain ≤0 or one beaten by either supported shift. A candidate
  needs a gain ≥10 percentage points, p≤.05, positive off the largest
  date and on May data, and survival of the latency check. Otherwise
  unresolved. No training, independent hearing or inference of intent.
  Replay with `python3 -I experiments/phase_entry.py S01.csv S04`
  (xlrd 2.0.2). Recount paired starts independently from row keys.
