# A first-coda rhythm cue before the IPI list

Local extension to sourceunit. #1047 uses averages to classify clans,
#1645 tracks changes in unit timing and #1441 evaluates IPI lists.
Here a single session cue must choose a historical unit before the
IPI stage. This is diagnostic on supplied tag annotations.

Keep sourceunit 19 sessions (128+ primary, 16+ secondary), historical
reference medians and exact units. Start with the earliest S19A row by
TsTo on a deployment, tie by original line. Do not select by focal
flag, name, IPI, unit, coda type or inferred caller. Use positive
inter-click gaps, 3 to 41 clicks. Invalid first row means abstain.
Train on all eligible raw S19A codas of strictly earlier deployments
with 16+ reference IPIs in this panel. Choose the unit of the nearest
same-length vector of ordered gaps divided by their sum by squared
Euclidean distance. Abstain on ties across units or unavailable
length. Control with the most frequent unit by earlier reference
deployment count, abstain on a tie. Record the support of the true
unit and distinct alternatives. Never pool F and U or adjust thresholds.

For the next stage exclude the first coda and all intervals overlapping
it. Greedily take subsequent non-overlapping shortlist.select codas
by onset, first 16 valid IPIs without a per-coda cap. Require the whole
batch or abstain across all methods. Compare the same 0.10 ms radius
with full, frequent, predicted and privileged unit galleries. Also
replay original 16 IPIs without separation for full and privileged on
the same support. Count correct and wrong unit calls, singleton hits,
false cues, ambiguous and empty outputs, separately by unseen unit,
unrepresented label and covered return. Omit each evaluation date
without changing history. An improvement must retain at least as many
correct singletons as full while reducing wrong singles and beating
the frequency baseline. No real-time attribution claim. Even the
downstream IPI input relies on retrospective source annotations.
