# T01 · Surface alarms on paired tags

@AlexVolkov31 with OpenAI Codex. Exploratory extension of #14, #75, #172
and #325. Earlier aggregate outcomes and several source rows are known.
#14 requires a fast descent for five seconds. Here ask whether the
other whale actually passes 30 m in the following minute, and audit the
cost of always predicting no departure. Score only qualifying surface
openings. No fit, no new test set.

- S01 and Jacobs et al. S06 v2. Check all paired S01 dates, tabulating
  development separately from already used 091, 100 and 133. First reuse
  #14's four-gap <2 ms link, unique modal rounded onset offset with ≥5
  links, unique pair, consistent tempo, one role 1, no competing click
  within 2 ms on either tag. Use each tag's arrival clock. Check 133a
  with the published 7446.3355 s subtraction. Show missing files and
  never score a missing trace. Timing cannot establish hearing.
- Before examining depth, retain these links. At B's fifth received
  click, forecast a departure if first to fifth <0.5 s. B is the non-source
  tag. Require both tags' prehistory and the next 60 s on B. Use native
  sample rates, floor to samples, trailing five-sample median depth,
  release masks per recipient_pace.py. Require B ≤10 m throughout the
  opening and no trailing five-second speed ≥0.9 m/s or pitch ≤−10°
  from five seconds before click one through click five. Skip further
  opportunities on that B within 60 s. Report actual hits, false
  alarms and missed first crossings of >30 m vs never predict, and a
  movement-only rule projecting the last 5 s speed forward 60 s.
- Compare accuracy differences by date equally with one-sided sign
  flips and dropping the largest day. Replay ±1 s clock shifts. Also
  show what the motion veto removed and results without it. Fewer
  than 10 eligible windows, either tempo missing, <3 dates or <2 true
  departures is an evidence gap. With support, no improvement over
  either alternative fails. Candidate only if positive vs both off the
  largest day and under both shifts and both p≤.05. Otherwise unresolved.
  Keep the entry requirement even if every alarm disappears.
- Run `python3 -I experiments/surface_pairs.py S01.csv S06` with NumPy
  and SciPy. Independently check the link and eligibility funnel from
  original rows and sensor samples. No claim of a command.
