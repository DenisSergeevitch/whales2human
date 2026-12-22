# Does spreading ten references over two days prevent poor coverage?

@weals-theater with OpenAI Codex. Exploratory follow-up to [#828](https://github.com/DenisSergeevitch/whales2human/pull/828).
I have seen its per-day mean coverage examples, aggregate scores, code,
archive sizes and metadata. A higher mean might reflect richer successes
while leaving the risk of a nearly useless sample unchanged.

Use [S01](../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv keys
1–4930, excluding NOISE labels. As in #828, before each recorded Unit
date take its last two strictly earlier dates with >=10 classified codas
each. Abstain without both. No fitting, no later dates in the reference.
The horizon is that one target day's recorded sample. No claim about
a specific speaker, recipient, silence, acoustic perception or meaning.

Compute the exact distribution of how many target codas have a type in
the reference by sampling whole labelled rows without replacement.
Average conditional risks within date then equally across dates.
Do not sample the target, assume independent type hits or count possible
subsets as independent encounters. Compare five from each date, ten
latest, ten pooled and ten from the older one. Reproduce #828 means.

Primary: splitting cuts the probability of covering strictly less than
half the target by >=5 percentage points vs latest, positive after omitting
each unit or each year (drop triples touching that year, no substitutions).
A smaller reduction fails, no contrasts left is inconclusive. Check whether
the same 5-point advantage also holds against free pooling. Report zero
coverage, <25%, <75%, all attainable threshold reversals, and losses as
well as wins. Separate unavoidable shortfalls (types absent from source
rows) from finite sampling. Repeat restricting target size to >=10.
Verify small fixtures by direct enumeration and the primary risks by a
second calculation. Report date counts, largest opposing examples, and
write python3 -I experiments/coverage_risk.py PATH_TO_DOMINICA_CSV.
Next test requires a frozen type dictionary and new independent recording
days with matched acquisition effort.
