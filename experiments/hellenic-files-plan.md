# Does a second day help at fixed recording count in the Hellenic sample?

@weals-theater with OpenAI Codex. Exploratory cross-check of
[#845](https://github.com/DenisSergeevitch/whales2human/pull/845)
with [#848](https://github.com/DenisSergeevitch/whales2human/pull/848)'s
two-recording comparison. Related #805 tested within-day file
heterogeneity. I know the parent results. A metadata check suggests
only ten matched Hellenic dates. I have not scored the file policies.

Use Hersh et al. S782M analyzed codas, pinned as in #845. Keep its
Hellenic probable-unit codes, valid labelled positive-gap rows, dates
and file keys. For each target unit-day use the last two strictly
earlier unit dates with >=10 eligible codas each. Choose five from a
uniform eligible recent file and five from either a different recent
file or one older file, uniform and without replacement within file.
Each file needs >=5 eligible rows. Require two recent files and one
older, with no substitution of dates. Else abstain. Compare exact
expected fraction of target codas covered by published type. Average
within target date and equally over dates. No fitting or assigned
caller, recipient, reply, silence or meaning.

Retain #848's gate of >=2 percentage points across minus within,
positive after omitting each code and each year on either side.
Fewer than 12 matched dates or three codes makes this inconclusive.
Report attrition and #845 scores on retained vs excluded dates.
Check sensitivity to dropping Bestend and Chromo together.

Challenge: file-specific concentration beyond the mix of click counts
might change this difference. Compare it with 4,999 random allocations
of donor labels among rows of the same unit, day and click count, preserving
file sizes and length histograms. Reuse one allocation per unit-day
across all triples. Seed 845848. Give central 95% of shuffled contrasts
and both tails with plus-one correction. Check that unrestricted within-day
random allocation recovers whole-day expectations on the same dates.
These are conditional allocation diagnostics even if the gate fails.
Verify the primary contrasts separately via sequential no-hit products.
Print date examples and exclusions with python3 -I experiments/hellenic_files.py CSV.
Next test needs enough new repeated unit days with matched survey effort.
