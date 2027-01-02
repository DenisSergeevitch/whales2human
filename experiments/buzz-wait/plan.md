# Does a companion's completed buzz shorten the wait to the next listed buzz?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory, before counting

On the Norwegian 255 and 259 encounters shared with [T-2066](../../theories/failed/buzz-after-buzz.md)
(and the six groups of [T-3404](../../theories/failed/paired-effort.md)),
a shorter restricted wait on B after a **completed** A buzz than at
earlier matched search moments, surviving a stale cue and uncertain
marks, would distinguish recent timing from both tags feeding in spells.
T-2066 counted any onset after another onset using click lists which
[miss trains](../buzz-marks/README.md). Two waits can differ with the
same binary outcome. [T-3649](../../theories/failed/slow-search-end.md)
matched search age for slow clicks and any ending. [#4258](https://github.com/DenisSergeevitch/whales2human/pull/4258)
tested turning and [#2410](https://github.com/DenisSergeevitch/whales2human/pull/2410)
regular click acceleration at US arrays, with no shared encounter here.
See [movement and hunting](../../theories/current/listener-summary.md).
Prior counts, corrections, methods and archive layout seen. No new split,
fit, reservation, independent replication or progress check.

## Observations

Use Burslem, Miller and Isojunno's [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
OSF g698z v1, CC BY 4.0, SHA-256
`22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.
As in [T-3404](../paired-effort.py), take minute times from mtab_all
datetime, event times from the first minute's datetime minus sfromtot
plus event sfromtot, add duration before rounding each endpoint to
nearest millisecond (ties even). Require tag origin range below 1 ms
and event GMTtime discrepancy at most 1 s. Use only positive finite
RC, BUZZ and BUZZ? intervals (exact label), union touching or overlapping
RCs. Use [T-3847](../tagged-course/norway/headings.csv.gz) sonar flags
by row, SHA-256 `40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b`.
Discard the first sonar or non-Baseline minute and all later ones
per tag. Only use minutes with audits = 1. Discard gaps, no interpolation.

Use T-3404's directions on 18 July 2005 199a→b→c→a, both directions
1 and 5 July 2017 182a/b and 186a/b respectively, 1, 12 and 16 September
2019 244a/245a, 255b/c and 259a/b respectively. Keep all overnight views,
other tags, charts, S429C, S148M and S160W in the same spent encounter.
Exclude 241 (missing minute track), duplicate wearers and 255d (pressure).
Deployment evidence [2005](../../SOURCES.md#s95t-norway-deployment-clocks),
[2017](../../SOURCES.md#s101t-paired-tag-times),
[2019](../../SOURCES.md#s164f-double-deployments) separates devices,
not necessarily emitters. No raw channels, arrival, filter delay,
attachment checks throughout, echo, clipping or masking bounds. Even
two similar starts [can be ambiguous](../../theories/failed/buzz-twins.md).
No inference about hearing, capture, causation or actual absence.

## Risk before looking forward

At B minute starts and 30 s later from its first row use only marks
strictly before t. Assume tags stream active labels and report an end
only after it passes. This tests that prefix of the annotations, not
real-time sound classification. Require the latest three completed
minutes on each tag audited and consecutive, most recent end less
than 60 s old, all six depth_first values finite and the latest on
each tag ≥100 m. B must have a continuous RC for the last 5 s up
to t (end at t allowed), no BUZZ or BUZZ? intersecting [t−10,t).
A must have some RC in [t−60,t). Reject possible copies where a BUZZ
or BUZZ? start on either tag in [t−180,t) is within 2 s of such a
start on the other in the same interval. Keep B age since current RC
start and time since last BUZZ end strictly before t (cap both at 180 s,
use 180 if missing). Exposure is any A BUZZ end in [t−30,t).
Stale control replaces this by [t−150,t−120) on the same risk set.
No retrospective removal for later cues.

For each exposed time chronologically take one unexposed grid time
30 to 900 s earlier on this ordered pair, without replacement.
Require latest depths within 100 m each, same B phase (latest minus
oldest depth >30 m descending, <−30 ascending, else level), and
B ages within 30 s for RC and 60 s for BUZZ. Minimize sum of absolute
differences divided by those four limits, latest wins ties. No match
means abstain. Match before testing follow-up. For scoring both tags'
audited baseline minutes must cover [t,t+30) at both times. Lose the
pair otherwise. This separate check can censor unequally.

## Decision and stress

Time to first listed B BUZZ start in [t,t+30), with unmarked windows
assigned 30 s by definition. Score mean control minus exposed seconds
within each group then equally over groups with scores. Report starts,
misses, group omissions and paired rows. Require ≥10 scored matches on
each of ≥4 groups in both main and stale analyses or call inconclusive.
On common scored groups require ≥1 s saving (one extra onset halfway
through per 15 opportunities), better than stale, positive on every
single common group omission, and positive overall after each stress.
Otherwise retire the prediction. Even six independent symmetric signs
could only give a one-sided 1/64 for six wins and 7/64 for five or more.
No population or power claim about absent responses.

Shift all A times ±5 s and rerun. Separately count BUZZ? as BUZZ on
both sides throughout, then remove every fifth confirmed BUZZ per
tag by chronological rank (1-based, ties by archive row), including
from history, and rerun. These are sensitivity scenarios, not measured
miss rates. Also bound score changes on fixed matches from one missing
B onset in an otherwise empty window per group, allowing either arm
and any latency, without rematching. Verify decisions under truncation
and a B start exactly at issue. Recount matches and waits by a second
implementation. Replay with Python 3.11+,
`python3 -I experiments/buzz-wait/score.py experiment_clean.RData`.

28 December, implementation details before scoring. A completed minute
ends at or before t. Use the 30 s B grid from the first minute start
through the last minute's midpoint, retaining partial final forecasts
until the follow-up check. The depth change is in metres positive down.
Use the pair's exact four distances in listed order (A, B, RC, BUZZ)
and binary64 arithmetic. Compare recent with stale on shared groups.
For each separate stress report its own supported groups, averaging
all groups with matches. Require a positive stress score even when
coverage shrinks. Removing a BUZZ deletes that label only. Previous
time controls may have served in other scenarios, never twice within
one. No biological inference from a missing mark.
