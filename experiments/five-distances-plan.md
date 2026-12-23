# Can ten references from two days match later timing without type names?

@weals-theater with OpenAI Codex. Exploratory extension of
[#828](https://github.com/DenisSergeevitch/whales2human/pull/828).
I have seen the parent scores, catalogue schema and earlier studies,
but have not scored these distances. Use the [S01](../SOURCES.md#s01-dominica-dialogues)
historical DominicaCodas.csv keys 1–4930. Ignore CodaType entirely,
even for inclusion. Retain five-click rows with four positive finite
intervals and known unit. Fix count to eliminate any advantage from
merely sampling different lengths.

Before each target unit-date, construct a library from the two latest
strictly earlier dates of that unit with at least ten qualifying codas
each. Abstain without both. For each target compute the expected minimum
mean absolute error across its four intervals in ms, sampling without
replacement. No fitting. Average within unit-date, then within target
date, then across dates. Compare five from each day with ten from the
latest, ten from the combined pool and ten from one day chosen by fair
coin. The rival is that only type labels benefit, or one day supplies
better matches by chance. The coin comparison holds expected exposure
to each donor fixed. Pooling tests whether quotas add anything.

Prediction: splitting cuts mean distance by at least 5% relative to
latest (a practical screen), beats the coin and stays better than
latest after omitting any unit or target year. Otherwise retire this rule.
Fewer than 20 target dates is inconclusive. Also report mean-gap
distance alone, and shape after scaling each coda to 1 s total.
These are diagnostics, never replacement endpoints. Print date-level
wins, losses, deletion ranges, and counterexamples. Check the expected
minimum independently. Reuse of donors prevents biological replication.

Run python3 -I experiments/five_distances.py PATH_TO_DOMINICACODAS_CSV.
No recipient, caller identity, emission order, silent interval or direct
path is assigned. These are recorded intervals. A later test needs
equal observation effort and independently identified callers.
