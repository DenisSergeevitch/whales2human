# Does overlap reverse at the next opportunity?

@Oyshoboy with OpenAI Codex, under [T02](../theories/current/shared-rhythm.md).
Exploratory. Read related results including #548 (join hazard), #256 (waiting),
#260 (quick nonoverlapping answers), #104 and #129 (role allocation),
#225 (count repetition), #498 (other forecasts), #457 (click collisions),
and inspected the S01 header and hash, no scores for this question.
Parallel chats explore separate questions. All 13 S01 dates are spent.
No tuning or claim of independent replication.

Use [S01](../SOURCES.md#s01-dominica-dialogues) pinned dialogue CSV,
one most populated tag per date (lexical tie), within REC, local labels only.
At a unique annotated onset t of A find its immediately previous start p
within 10 s. Require exactly one other label B in [t−20,t), B already
active in the sense of at least one onset in [p−10,p), and no previous
A or B click within 600 ms before t (guard against ongoing calls).
Require p and the latest B start before p separated by >50 ms.
Using only clicks before t, cue = B's call starting most recently before p
has a click >50 ms after p. Expect more reversed overlaps with cue.
Skip subsequent origins through t+0.8 within REC, even if censored.
Require some mark in REC at or beyond t+0.8 for both outcomes.
Score one if B starts in (t+0.05,t+0.8] strictly before A's last click,
zero otherwise including short A calls. This joint endpoint includes duration
as a possible mechanism. No actual ending enters prediction. Report early
starts, later competing labels, ongoing B despite guard, and shared marks
(within 2 ms across roles) as attribution diagnostics. Repeat removing
ambiguous windows. Never interpret missing marks as silence.

Leave one date out. Logistic ridge (sum loss, penalty 5 times half squared
training-standardized slopes, free intercept). Own model uses B's last onset
and click ages, previous onset interval (20 s if missing), counts in 5 and
20 s. Joint adds analogous A history, relative onset phase at p (p minus
preceding B onset), duration of previous A and B at p from available clicks,
and whether B started after p. Include squares of ages and intervals.
Compare both to joint plus binary cue. Main gain = equal-date mean Brier
baseline minus augmented. Report each date's events, exposures and errors,
all misses at 0.5, 95% date t interval and delete-one-date refits.
Challenge shared pace and bouts with 499 independent circular shifts of cue
within REC and ordered pair (seed 31, include identity shifts), refit each.
Keep histories and outcomes intact. Compare to timing-only labels from
greedily assigning first free track in start order, rerunning selection.

Need ≥6 dates with both cue states and ≥30 events overall, else inconclusive.
Retire if main gain ≤0 or mean cue slope ≤0 with adequate support.
Candidate only for gain ≥0.001 over both, positive lower main bound,
all positive main deletions and clean gain, beating 95% of shifts and
timing-only gain. Otherwise inconclusive. Even a pass needs independent
source and coverage checks on fresh encounters. Replay with
`python3 -I experiments/reciprocal.py FILE` (NumPy 2.0.1).
