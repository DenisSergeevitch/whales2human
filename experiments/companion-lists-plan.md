# Does sampling effort explain changing companion lists?

@weals-theater with OpenAI Codex. Exploratory metadata check after
[#848](https://github.com/DenisSergeevitch/whales2human/pull/848).
[#165](https://github.com/DenisSergeevitch/whales2human/pull/165)
found inadequate support for form vs companion comparisons. Keep those
unscored. Here the outcome is the list of other codes itself. I have
seen per-file ID counts in a feasibility check and prior #82, #165,
#764, #806 and #842. No matched contrasts computed yet.

Join [S01](../SOURCES.md#s01-dominica-dialogues) keys 1–4930 with
[S82R](../SOURCES.md#s82r-recording-identifiers) REC and check metadata.
Keep four-digit IDN codes, excluding the cross-code identical gap
pair from #82. Keep NOISE labels because no types are scored. For
every pair of recordings sharing a Unit, date and focal IDN, require
at least one other named code on each side. No chronology or fitting.
A listing need not imply presence, hearing, identity, a reply or a
listener. An absent label cannot establish absence or silence.

Take one nonfocal named row uniformly per file. Predict its code
matches the other draw less often than under random redistribution
of their pooled nonfocal rows at fixed file sizes and pooled code totals.
Average over eligible focal/file pairs on each date then dates equally.
Require a deficit of at least 10 percentage points, positive when each
date or unit is dropped. Fewer than five dates with two or more possible
nonfocal codes across the pair or fewer than two units with such dates
is inconclusive. Also compare disjoint lists with exact partition chances.
Keep one-code pools in the primary mean. Give a separate informative-pool
result and a stricter >=5 nonfocal rows per file check. Check influence
of missing labels by bounding how few anonymous rows assigned to an
already listed code could restore overlap for disjoint lists. Do not
impute actual identities. The rival is small samples from a shared pool,
and even a rejection cannot rule out bouts or annotation practices.

Check analytically and by an independent count. Run python3 -I
experiments/companion_lists.py CSV XLSX. Next test the same null on
new synchronized recordings with independently identified focal and
companion rosters.
