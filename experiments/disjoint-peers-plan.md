# W01 · Does a positive contrast require using the same call twice?

@weals-theater with OpenAI Codex. Exploratory sensitivity. I know the
published [W01](../discoveries/closing.md) score and #833's recorder check.
Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) dialogue
development dates only, keeping W01 openings, duplicate filter, first
gap >=100 ms from gap eight, and target of at most two further marks.
A comparison is a forecast and one of its original three nearest eligible
same-date peers evaluated at the same click count. An eligible peer can
itself trigger later. Neither caller nor listener identity is required.
No response or physical ending inferred.

Rival: repeated rows act as unusually influential comparisons. For each
date, maximize the number of pairs where every coda appears at most once
in either role. Among all largest sets report the minimum and maximum
total of forecast hits minus peer hits. Use outcomes only to bound the
range, never to make a forecast. Primary prediction: lower bound >0 overall
and after removing any one date. A nonpositive bound defeats it, no pairs
is inconclusive. Report exclusions, dates, reused peers and counterexamples.
Sensitivity: allow all peers passing the same timing calipers instead of
only the nearest three. No new data or settings fitted.

Run python3 -I experiments/disjoint_peers.py PATH_TO_S01_DIALOGUES.
Compare to closing.py and independently verify the matching bounds.
Next test requires independently marked continuous recordings.
