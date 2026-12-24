# Does an entry close to the expected start predict a longer wait?

Exploratory follow-up to [#108](../theories/failed/early-entry.md) and
[#19](../theories/current/return-clock.md). I saw those results and the
loader before planning, no scores for this comparison. Use only the seven
previously studied development dates, one primary view per date, with
[masked.py](masked.py) data(root, False) screening [S01](../SOURCES.md#s01-dominica-dialogues)
against [S19A](../SOURCES.md#s19a-retagged-deployment). No training or reserved test.

Within REC, project one repeat of the last role 1 start interval P (1–6 s)
from each wearer start. At that common landmark require no intervening
wearer start through the landmark and exactly one other role start after
the anchor through the landmark. Compare its final third of P against
the first two thirds. Use annotated onset only, with retrospective role QC.
Require a next marked wearer start in REC and all rows from previous
wearer through return valid with distinct starts. Score seconds from
landmark to that mark capped at 2 s. This conditions on recorded returns
and cannot detect silence.

Shared tempo and activity may explain a difference. Match within date
on P (ratio ≤1.25) and number of other starts strictly between the previous
two wearer starts (0, 1, 2+), greedily taking smallest absolute log ratio
first without replacement, ties by late then early S01 key. Compare mean
late minus early residual wait across pairs. Break the link by independently
swapping labels per date, enumerate all signs. Require ≥15 pairs across
≥4 dates, else inconclusive. With support require ≥0.1 s longer, positive
after omitting any date and one-sided sign randomization tail ≤0.10,
else retire. Print pair differences including misses and exclusions.
Recheck from row locators. Replay with Python and NumPy from repo root
using `python -IB experiments/entry_deferral.py ../inputs`, pinned files
as for masked.py. Even a pass needs new paired tags and verified arrivals.
