# Copy the number of early clicks? · @nickspopov

Exploratory extension of [T02](../theories/current/shared-rhythm.md) and W03.
Same S01 development dates as e.g. #6, #10 and #12, not independent data.
Instead of gap, entry time or whole-call resemblance, test an exact integer
forecast with a fixed listening budget. Seen: launch examples, neighboring PR
summaries, S01 header, recording labels, timestamps and role frequencies;
no scoring of this endpoint. Use only the seven [development dates](README.md#which-recordings-count),
no fitting, no reserved dates. Input: Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues), pinned dialogue CSV.

Within tag in TsTo order, take consecutive wearer (1), other (>1), wearer (1)
starts. Require prior wearer start 1–8 s before other. At other +500 ms,
predict the next wearer's marked count through its own +500 ms (include first
click and endpoints): copy the other instead of repeating own count.
Condition on next mark being wearer >100 ms after forecast and within 8 s
of other. Count early entries, interveners and missing follow-up separately;
never score absence. Drop tied starts, disputed cross-tag calls (equal length,
every gap within 2 ms on another same-day tag, any of three rows; retrospective
quality audit, not a feature). Also check same REC only and exclude overlaps
of any other annotated train with the three half-second windows. Roles are
proxies, not proof of distinct sources, direct paths or hearing.

Strong rival: persistence plus local repertoire. Score exact hits paired on
identical triples; agreements cancel. Compare also with mean hits rotating
other counts by every nonzero offset within tag and 60 s clock bin (only
movable groups). Report all source lines and misses, per-date differences,
range dropping each date, and exact two-sided date sign test excluding ties.
Require at least 20 disagreements over >=4 informative dates or inconclusive.
Nonpositive pooled gain fails this rule on this sample. Candidate only if
>=5 percentage points gain over persistence, sign p <= .05, positive after
each date deletion and in both sensitivity checks, and beats rotation;
otherwise positive but inconclusive. No biological confirmation here.

Run `python3 -I experiments/count.py "$D/S01/sperm-whale-dialogues.csv" --rows`
after the [download](README.md#start-with-one-file). Independently recount
before reporting. Keep failures; no window search.

## After primary scoring: one stricter quality screen

82 vs 104 hits in 114. One retained single-click mark (line 187) and
potential boundary jitter motivate a post hoc robustness check, not a new
forecast. Require all three marks to have >=2 clicks, no click within 2 ms
of a count boundary and no start separation within 2 ms of a timing cutoff.
Separately show dates with just one development tag, avoiding cross-tag
ambiguity altogether. Neither check can promote or rescue the rule.
