# T-300 · Will the other whale turn?

20 December 2026 · @lazarevtill with OpenAI Codex · exploratory

[Two turns](../theories/failed/buzz-level.md#what-the-continuous-records-show)
motivated this test. I have seen both Dominica dates, Norwegian minute
changes, the Gulf work in [#174](../theories/failed/gulf-ascent.md),
[#199](../theories/failed/trio-choice.md),
[#334](https://github.com/DenisSergeevitch/whales2human/pull/334) and
[#344](https://github.com/DenisSergeevitch/whales2human/pull/344).
No reversal scores or Gulf reversal labels examined. Keep all earlier
scores. This tests any feeding mark and a turn within a minute.
[#179](https://github.com/DenisSergeevitch/whales2human/pull/179)
tests repeat marks and net change. [#347](https://github.com/DenisSergeevitch/whales2human/pull/347)
tests approach to a companion's layer.

## Freeze the direction before the turn

At minute t, B is ≥100 m down and travelled ≥20 m each of the last
two minutes in the same vertical direction. Require ≥3 m further in
that direction over the last 15 s and finish within 2 m of the furthest
point in that direction in those 15 s. This excludes turns already
visible. Look for a mark on a different whale during [t−180,t−120)
seconds. Allow for clock and travel uncertainty. A mark never proves
arrival or hearing. Compare to no visible mark on a covered plot.
Never infer silence.

**Outcome** in the following 60 s. Orient depth positive along B's
earlier direction. From the largest oriented depth anywhere during
[t,t+60], including t, B must be ≥10 m back at t+60 and must move
≥3 m in the opposite direction over the final 15 s. Score all samples,
no smoothing or gap filling. Also report net reversal ≥10 m past the
starting depth and the old ±10 m endpoint. Test whether removing the
final 15 s requirement or requiring a 20 m return changes the conclusion.

## One separate encounter with continuous tracks

Use the 11 September 2002 Gulf trio, [S174G](../SOURCES.md#s174g-gulf-trio)
Fig. 5.7.6 and [Marques and Thomas, LATTE V2](https://hdl.handle.net/10023/7720)
appendix Fig. 1 (SHA-256 764f42ccabc5e98badad5d228d0218704b97c6f7f75de16ca23ab0a7522da963).
Follow #344 and #334. Expect 5,851 consecutive three-second depths per
animal from 2450 to 20000 s. Top/middle/bottom = B/C/A. Local time =
LATTE + 37732 s. Take latest reading at or before each boundary.
Require mean absolute disagreement below 25 m per panel during
11:15–13:15 and 13:16–15:30, and ≥10 m overall advantage in the
latter over C/B/A + 37723. Otherwise stop the join. Use #199's
detector at 31 of 37 pixels. The triangles are candidate creaks
without an explicit key. No caller/echo audit possible.

One case per B per whole local minute with all three tracks and
plots continuously covered from t−240 to t+60. Compare exactly one
marked companion against neither. Abstain for both. Match without
replacement to another minute of B moving the same way in the same
exposure category (t in [736,860) local minutes or outside). Require
depth within 150 m. Sort edges by the sum of absolute differences
in B depth / 100, previous and last minute changes / 40 each, last
15 s change / 10, mean companion depth at t−120 / 200, mean companion
change from t−180 to t−120 / 60, elapsed minutes / 60 and two binary
mismatches (B marked during [t−180,t−60), any companion marked in
[t−240,t−180)). Break ties by marked then control time. Greedily take
unused endpoints. Shared dive phase or prey could produce a reversal
without any response.

If one of two matched minutes turns, predict the marked minute with
probability .60 (odds 1.5) against .50 given similar histories. Report
conditional Brier loss, lower better, plus raw and paired rates and
ties. This is a ranking test, no fitted model or real-time knowledge
of which pairs disagree. Require ≥10 discordant pairs on ≥2 recipients
to judge the score. No saving retires the rule. A candidate needs
≥.01 saving, positive after dropping each B and better than 95% of
joint circular shifts of the three mark trains over their common
whole minutes, rematching each time (compare marked minus control
turn rate over all matched pairs). Otherwise inconclusive. Report
support, omissions, misses and per-whale counts. Shift LATTE by ±30 s,
tighten the symbol detector to 36 and exclude exposure. No independent
trials assumption. One group cannot replicate a result.

## Checks with different limitations

- Replay the [Dominica extraction](buzz-arrival-plan.md) on every
  eligible whole calf minute using all pressure samples. Tabulate
  April receiver and May corrected adult marks separately against
  unmarked windows, repeat literal May, omit the two known turns
  and shift marks ±5 minutes. April lacks continuous annotation.
  These are descriptive probes only. Neither date confirms the idea.
- On Norway's original 621 training and 1,726 transfer minutes rerun
  the [fixed history model](buzz-level-plan.md#contest-and-decision)
  with y = ≥10 m **net** movement opposite prior direction. Use the
  same 1.5 odds, pair weighting, split, omissions, log loss and timing
  control. Compare to both histories and B alone. Worse overall or
  on ≥3 transfer pairs defeats this endpoint proxy. It cannot score
  within-minute turns. Do not combine scores across regions.

Run from the root with Python 3.13, using the previous inputs and
the two reports outside the repo. Planned command
`python -m experiments.buzz_turn GULF_DIR DOMINICA_DIR EARLY LATE --cases`.
Emit decision locators, failures and pairings. Recount decisive cases
from PDF operators and sensor samples separately. No fresh dates
held back. Seek simultaneous pulse matches and pressure on new dates.

## Decision log and additional falsification

[Plan](https://github.com/lazarevtill/whales2human/commit/600c8f9a83d3effd07f861688095596c17ae5413)
· [First scorer](https://github.com/lazarevtill/whales2human/commit/b8edb3c45e909e6d1f0a2d6ddb1f0f56186d5012).
The Gulf gave 4 marked vs 1 control turn in 49 pairs, Brier .20 vs
.25. Only five pairs disagree. Forty of 268 shifts tie or beat it.
All four marked turns lie in the broad exposure window. The Norway
proxy lost overall (.18544418 to .18585310). May gave 3/7 vs 1/7,
with the two motivating examples included. April gave 0/4 vs 1/51.

**After seeing all five discordant pairs**, I noticed the marked
recipient often slowed more than its control, and two controls were
the immediately preceding minute. Test if the sound changes the
ranking at all against this rival. Prefer the minute with smaller
absolute movement in the last 15 s as a fraction of absolute movement
in the last 60 s, at the same .60 confidence (.50 if equal). Add
the same 1.5 odds for the marked side, with opposing bets cancelling.
Report rankings across all matches and errors on discordant ones.
Check all pairs separated by at least five minutes so their windows
share no interior. Vary the LATTE alignment every 3 s over the already
tested ±30 s. No new selection, fitted weights or upgrade of status.
These checks explain the result on spent examples.

### Final checks

[Slowing plan](https://github.com/lazarevtill/whales2human/commit/6d83d4f57ee419e63a645bc1d4005fc2b9bf43af).
Slowing and the mark each scored .20. They made the same five
choices. The combination scored .171598. Requiring separate windows
within pairs gave 1 vs 1 in 20 pairs, .26 for each rule and .286982
combined. Every alignment had 2–6 disagreements. Keep the Gulf
result inconclusive. The original thresholds stand.

- [Recount](buzz_turn_check.py) reads LATTE rectangle operators
  through pypdf, uses [#174](gulf_ascent.py) for marks in place
  of [#199](trio_choice.py), tests ascending and descending cases
  separately and forms a distance matrix per whale. All 237 cases
  and 49 matches agreed. The two detectors share a symbol template.
- Repeated the [independent Dominica extraction](buzz-arrival-plan.md#decision-record).
  On calf seconds 10–16803 and 2342–16308 respectively, scan minutes
  with room for the cue and follow-up. Test separate minimum and
  maximum inequalities as in the Gulf recount. All 55 April decisions
  and all 14 May decisions agreed, including both May symbol choices.
- The [second Norwegian scorer](buzz_level_check.py) with `--turns`
  checked all 2,347 row pairs and scores to 1e−8. Its first-block
  diagnostic also lost (.165541 to .166215). Default mode reproduced
  both original levelling scores. A clean code export in a fresh
  environment with the pinned inputs reproduced the results.

See [all results and limitations](../theories/failed/buzz-level.md#does-the-other-whale-reverse-direction)
and the [replay commands](README.md#reversals-during-vertical-travel).
