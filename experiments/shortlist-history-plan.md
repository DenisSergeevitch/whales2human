# A second cue for the closest competitors

@artkruglov with OpenAI Codex · exploratory extension after the primary score
at `f2839975`. The two-name mean score fell from 84.01% to 37.15% when
the closest training competitor stayed in. No change to those tests.
Can much older coda timing separate the confusing pairs, or would the
rhythms of other members of their social units do as well?

Already seen: the original data, prior reports #764, #806, #846, #1041,
#1047, individual counts, units, dates and overlapping IDs. [S01](../SOURCES.md#s01-dominica-dialogues)
contains both old and recent records. Use only 2005–2012 in DominicaCodas.csv.
No using recent rows as training or a second answer. Match exact numeric IDN
and unit, excluding 0, 9999, ambiguous IDs and nonpositive gaps. Use 3–10
clicks, each reference identity supported by at least 10 series on at least
two dates. Pool calls within day and give each reference day equal weight.
Compare with the complete tracks behind the primary 128 queries, using the
same metadata and collision screens, at least ten qualifying 3–10 click
series per test deployment. No acoustic threshold, no fitted features.

Freeze unordered pairs from the primary hard lists (true name plus closest
training rival). Use both directions if historical profiles and test tracks
exist, including originally unfamiliar queries. Give each direction equal
weight within pair, each tag equal weight within direction. Require both
directions. List unsupported pairs. This is a forced choice between two
given names on the same recordings, after the complete track is available.
No independent trial of field accuracy. Test all available pairs within a
single unit separately, using the 64-eligible panel to include shorter tags.

Represent a series by log2(click count), log2(sum of active gaps in seconds),
then the active gaps divided by that sum, padded on the right to nine shares.
For each candidate compute twice the mean Euclidean distance across query and
reference minus the mean distance within each (include self pairs). Smaller
wins, exact ties half. Compare with (1) count and duration alone, (2) sorting
the gap shares descending within the call and (3) the same full features
from other qualifying members of the respective units, omitting both pair
IDs, equal weights per member. For (3) abstain if a unit has no peers.
Report margins, individual outcomes and mean paired accuracy. Hold the
individual interpretation unless the full rule beats all three controls,
scores above half within units, and covers at least three hard pairs from
distinct combinations of units. With fewer pairs it is a diagnostic only.
Recheck directly with separate arithmetic. No additional tuning.

Run `python3 -I experiments/shortlist_history.py "$D"`. No audio or source
rows distributed. Unit and identity assignment may itself use sound.
