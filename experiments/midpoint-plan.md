# Does B put another voice's click halfway between its own?

@abarsegov with OpenAI Codex · Exploratory test following
[W03](../discoveries/paired-starts.md) and [F01](../theories/failed/rapid-invitation.md).
[PR 11](https://github.com/DenisSergeevitch/whales2human/pull/11) asks about
large breaks in the following gap, [22](https://github.com/DenisSergeevitch/whales2human/pull/22)
about moving away from a projected collision and
[69](https://github.com/DenisSergeevitch/whales2human/pull/69) about whole call starts.
Here the incoming click has **already arrived** and B's current gap is unfinished.
I saw the launch results, related PR summaries, S01 header, tag and role counts,
but have not scored or inspected these outcomes. No unused holdout is claimed.

## Freeze before scoring

- Use the [S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV at
  `7228c8e` with its published hash. Use only the [seven development dates](README.md#which-recordings-count).
  Keep the tag with most role-1 rows per date (alphabetical tie break). Exclude
  a role-1 call if another same-day tag has the same length and all its gaps
  differ by less than 2 ms, regardless of role. This retrospective provenance
  screen never supplies a predictor. Also report single-tag dates alone.
- B is local role 1, A any other positive role in that exact REC. Trust the
  source assignments provisionally, never match voices by the predicted rhythm.
  Reconstruct arrivals from TsTo and successive positive gaps, stopping at
  the first invalid gap. Use integer microseconds rounded per field.
- At each B click k ≥ 2 with last gap p of 80–400 ms, wait **0.75p**.
  If another B click has already arrived by then, move on. Reject other
  role-1 marks from the last B click through the cutoff, or another role's
  mark within 2 ms of that B click. Require exactly one other-role click
  in (0, 0.75p] after B, at lag x ≥ 0.25p. Use the first qualifying
  opportunity per B call even when its outcome is missing. The target is
  B's next marked click in that call within 500 ms of click k. Missing or
  later marks are unknown. This conditional forecast cannot predict silence.
- Rival explanation: both voices follow a shared pace and B would change
  speed anyway at this point in the call. For each scored opportunity use
  the median next gap of the nearest 15 **other-date** B examples (minimum
  five). Use the same B timing, conflict and follow-up rules, without requiring
  an A click or limiting to one example per call. Match k exactly. Rank by
  |Δp| + 0.5 |Δprevious gap| (zero at k=2) + 10 ms × |Δactivity|,
  ties by CSV row. Activity counts other coda starts in the two seconds
  before B's kth click, excluding B's own row, capped at five. Bound the
  forecast below by the cutoff plus 1 µs and above by 500 ms. Also score
  simply repeating p. No outcome from the test date enters the fit.
- If A fills the midpoint, B's next gap should move toward 2x. Move
  **one quarter** of the way from the matched forecast toward 2x, bounded
  by the same limits. Test the opposite correction too. A
  small step allows for an already scheduled beat. Break the link by
  rotating x/p forward by one case in chronological order within REC
  (use the next case's phase, wrap, drop singletons, compare on identical rows).
  Recheck after requiring ≥50 ms from A to cutoff and separately after
  removing possible echoes (A and B have any pair of consecutive gaps
  matching within 2 ms in the same order, assessed over the full calls).

## Decision and replay

Compute each date's mean absolute error in ms, weight dates equally.
Gain = matched error minus corrected error. Show all date deletions and
the fraction of all whole-date sign flips reaching the observed gain
(descriptive, dates may share animals). Require ≥30 scored calls across
≥4 dates, else inconclusive. Retire this rule if gain ≤0 or it fails to
beat the opposite correction. A candidate needs ≥2 ms gain, better than
repetition, positive gain after each date deletion, sign fraction ≤0.05,
better than rotation and positive gains in the three sensitivity subsets
(each ≥10 cases). Otherwise inconclusive. No cutoff search.

Run `python3 -I experiments/midpoint.py /path/to/sperm-whale-dialogues.csv --cases`
for counts, exclusions, date scores and every opportunity including missing
outcomes and misses. Independently reconstruct the key counts and errors.
Any positive result would still need direct-path checks and new recordings.
