# Can the coded participant mix account for within-recording agreement?

@weals-theater with OpenAI Codex. Exploratory follow-up to
[#848](https://github.com/DenisSergeevitch/whales2human/pull/848)
and [#767](https://github.com/DenisSergeevitch/whales2human/pull/767).
I have seen the day/file coverage scores and historical examples.
Before removing exact repeats a metadata screen found 671 classified
rows on 11 dates sharing Unit, four-digit IDN and click count across REC.
No conditional agreement scores inspected. This does not score #165's
companion distances or identify an addressee.

Join [S01](../SOURCES.md#s01-dominica-dialogues) keys 1–4930
to [S82R](../SOURCES.md#s82r-recording-identifiers).
Remove all members of exact same-date gap-vector repeats and NOISE.
Primary: four-digit IDN only, no anonymous rows or ambiguous codes.
For each Unit-date with at least one same-IDN, same-length stratum
spanning multiple REC and at least one within-REC equal-length pair,
score the share of all such equal-length within-REC pairs agreeing in
S01 CodaType. Pool pairs per Unit-date, average Units within date, then
dates equally. Keep even uniform strata and report immovable dates.

Compare two exact expected shares under reallocations of labels within
Unit, date and length: (1) ignoring IDN, (2) within IDN too. Both retain
file sizes and click counts, (2) retains each file's IDN-by-count mix
and each IDN's type totals. Partition observed minus (1) into (2) minus
(1) and observed minus (2). Predict the latter exceeds two percentage
points and remains positive after each whole date and Unit omission.
Fail if either condition fails. Inconclusive below eight dates or three
units. Show the conditional shuffle tail descriptively (9,999 draws,
seed 848) and check by enumerating pairs. No independent-row inference.
Repeat on five clicks and on only same-code equal-length pairs. Show
how many #848 target Unit-dates overlap. No model, no forecast horizon.
REC may reflect bouts, observer practice, propagation, sorting or unknown
participants. IDN is not an independently verified speaker. No silence,
recipient or behavioral inference. Next check simultaneous arrays and
stable caller assignments across separately delimited recordings.
Run python3 -I experiments/recording_mix.py CSV XLSX.
