# Is a second recording name enough, or does the date also matter?

@weals-theater with OpenAI Codex. Exploratory control for
[#828](https://github.com/DenisSergeevitch/whales2human/pull/828),
[#805](https://github.com/DenisSergeevitch/whales2human/pull/805)
and [#844](https://github.com/DenisSergeevitch/whales2human/pull/844).
I know the earlier coverage examples and risks. A metadata-only feasibility
check found 27 possible unit-days with the required file sizes. Neither
file-policy contrast has been scored. More recording names per reference
could explain a two-date advantage even if the date adds nothing.

Use [S01](../SOURCES.md#s01-dominica-dialogues) historical keys 1–4930
with [S82R](../SOURCES.md#s82r-recording-identifiers) REC, verifying
the join. As #828 exclude NOISE and use the last two earlier Unit dates
with at least ten classified rows apiece. Before the target date choose
one recent REC uniformly and take five classified rows. Take five more
from a second, different REC uniformly on (a) the older date, versus
(b) the recent date. Require >=5 rows per eligible REC and two recent
RECs plus one older, otherwise abstain. Reject shared REC across dates
within a triple. Exact expected fraction of the next recorded sample
covered by type, drawing without replacement. Same initial REC law for
both, average Units within target date then equal dates. No fitting,
recipient assignment or inference of silence, detection or meaning.

Predict >=2 percentage points more for two dates, positive after removing
each Unit and each year touching either donors or target. Fail otherwise,
inconclusive below 12 matched dates or fewer than three units. Also
report original whole-day split vs latest on the matched subset and full
archive, weight candidate files by classified size in both draws as a
sensitivity, and give each target file equal weight within Unit date.
Report heterogeneity over possible file choices, counterexamples, counts,
missed opportunities and exact dates. Verify by an independent calculation.
Run python3 -I experiments/two_recordings.py CSV XLSX. Next use two
recordings of matched length each day with independent caller labels.
