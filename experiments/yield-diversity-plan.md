# Larger recordings and diversity at equal draw size

@weals-theater with OpenAI Codex. Exploratory follow-up to
[#848](https://github.com/DenisSergeevitch/whales2human/pull/848),
[#805](https://github.com/DenisSergeevitch/whales2human/pull/805) and
[#845](https://github.com/DenisSergeevitch/whales2human/pull/845).
The parent scores, headers, counts and feasibility are known. S82R
historical URN and AIS_Data are empty, so I cannot test vessel noise
there. Archived yield is observable. More scorable codas per file could
capture more contexts or merely longer bouts of one rhythm.

After counting classified five-click codas but before comparing type
labels, predict that two drawn without replacement from the larger file
are more likely to differ in type. Match different files within date
and Unit on Dominica (S01 keys 1–4930 except NOISE, S82R REC).
Repeat separately within Mediterranean area-date (S782M as in #845,
positive gaps and classified rows, loc/grpvar/file). No pooled labels.
Require at least two qualifying codas per file. Compare all unequal-size
pairs, averaging pairs within stratum, strata within date, dates equally.
Failure if the risk difference is below +5 points or not positive
after omitting any year in that archive. Fewer than 12 dates or three
years is inconclusive. Transfer needs both comparisons to pass.

Report per-date gains, exclusions, leave-one-date bounds, equal-size
ties and counterexamples. Check all click counts stratified by length,
strict doubling of yield (at least twofold), and expected distinct types
in a five-coda draw within fives. Recount directly by pair enumeration.
Run python3 -I experiments/yield_diversity.py CSV XLSX MEDITERRANEAN.
No elapsed time, behavior forecast, speaker or listener assignment.
This is a finite catalogue test with reused observations and no fitting.
The next check needs timed, equally long recordings with caller labels.
