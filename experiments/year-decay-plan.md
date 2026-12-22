# Should a matching opening lose half its weight every two years?

@weals-theater with OpenAI Codex. Exploratory archive reuse. I saw S01 metadata,
date and Unit counts, the W04 scores, #38, #82 and #767 before planning.
No scores for this comparison yet. The last study predicts a daily type
distribution or a missing interval under a type label. Here, predict a sixth
annotated click at click four without the type, using only earlier years.
Group repertoires might drift. Alternatively old matches might average out
daily sampling noise better than recent ones.

## Freeze

Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv
alone (all years, spent dates included). Parse day first. Require a one-letter
Unit, at least four clicks and three positive finite intervals. Keep the first
per date with a distinct opening, discarding later rows within strictly 2 ms in
each of three gaps of an already kept opening that day, regardless of Unit.
This conservative proxy for duplicate views can discard genuine repeats.
No identity, echoes, recipient, sound coverage or movement are resolved.
Target is nClicks >= 6 in this same row, never inferred silence.

For each target take one nearest opening (Euclidean seconds over three gaps,
first file row breaks ties) per earlier calendar date in the same Unit, using
only strictly earlier calendar **years**. Drop donors farther than 0.10 s.
Abstain unless two distinct years remain. Average their binary outcomes with
one vote per date (baseline), with votes halved every two years going back
(candidate), or with weights reversed to favor older dates (control).
Also compare absolute mean prediction bias. No fits or target-year updates.

Average Brier loss over rows within date then equally over dates. Require
at least ten scored dates across at least three target years and both outcomes
or call it inconclusive. Require candidate gain >= 0.002 over each comparator,
positive gains deleting each target year from evaluation in turn and on a
sensitivity retaining only the first per date per 10 ms rounded opening.
Otherwise retire the weighting rule. Report year and date breakdowns, year
deletion ranges, exclusions, misses at probability >= 0.5 and an individual
counterexample. Recount independently. No replication or translation claim.

Run python3 -I experiments/year_decay.py PATH_TO_DominicaCodas.csv.
