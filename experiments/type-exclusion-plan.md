# Do two common four-click types avoid the same file?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory plan before scoring

[Hersh et al. S782M](../SOURCES.md#s782m-mediterranean-dialects)
Mediterranean analysed codas. [#805](https://github.com/DenisSergeevitch/whales2human/pull/805)
compared whole file profiles. Here predict a deficit of joint
occurrences of a specific pair in a later file. Familiar archive,
357 files and 83 multi-file repertoire-area-dates before filters.
No pair scores seen. This is a catalogue test, with no inference
about individuals, listeners, sound arrival or intentional avoidance.

Use complete dates, valid four-click rows (the most frequent length),
known dialect and positive intervals. Within each area and dialect
use only earlier years. Once two earlier dates exist, name the two
most common types by mean daily frequency, breaking ties by numeric
type code. Require each to have occurred on two dates. Group current
files by area, date, grpvar and dialect. Require at least two files
containing fours and both predicted types in the pool. Use a binary
hit if a file contains both. Keep all such files including small
ones. Average files within date and dates equally. Files and dates
are reused observations from the existing survey.

Shuffle four-click labels within each pool, preserving counts and
file sizes. Calculate expected co-occurrence exactly by sampling
without replacement. Compare the equal-date deficit with 9,999
joint within-pool shuffles (seed 35, upper tail with ties and plus
one correction). Independently calculate the expectation and
observed value. Show dates, years, counterexamples and both areas.
Require ten dates and three per area. Require a positive deficit,
one-sided p ≤.05, and positive deficits omitting either area. Also
show .0125 as a stricter reference for four rhythm pilots. Failure
retires this prediction on supported data, inadequate support
leaves it open. Repeat restricting scored files to 3–10 fours,
retaining the original pools as references. This checks call
counts only. File durations are absent, so matching actual effort
needs recording logs. Dialect selection and file cuts can induce
dependence even under a real statistical deficit.
