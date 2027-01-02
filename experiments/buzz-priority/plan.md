# Does the first of two recent feeding trains pick the third tag's next depth?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory follow-up to
[T-2061](../../theories/failed/towards-buzz.md) · [movement guide](../../theories/current/listener-summary.md).

Closest is [#3157](../../theories/failed/buzz-depth-decoy.md) on this same
10 September 2003 Mediterranean trio, where the buzzing companion was
deeper on all five opposing choices for a. With **two** marked companions
and each tag in turn as B, an advantage for the earlier train even when
shallower, beyond B's prior travel and own recent chase, could distinguish
priority from simply following the deeper layer.

[#3368](../../theories/current/pace-depth-choice.md) and
[#3367](https://github.com/DenisSergeevitch/whales2human/pull/3367) used
ordinary click pace elsewhere. [#100](../../theories/failed/buzz-depth.md)
and [#333](https://github.com/DenisSergeevitch/whales2human/pull/333)
contrasted a single positive with another bin off Norway.
[#3003](../../theories/current/recent-buzz-layer.md) took two depths of
one donor. I saw these summaries and the parent and decoy results, no new
scores. No new trio with verified arrivals located in
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
One spent encounter across all tags, excerpts, hunts and directions,
no fit, reservation or independent test. No partial dates admitted.

## Read the lists in time order

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
(Marques and field teams, supplement f35af43), original clall.txt SHA-256
`266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
Local use only. Sort sss then z, keep first at a repeated time. Use decimal
seconds rounded to nearest microsecond, ties even. Positive depth down.
Use all listed times of each view, limiting decisions by coverage below.

| Tag | Added s from [#1284](../sonar-on/clock.txt) | Roles |
| --- | ---: | --- |
| sw03_253a | 0 | A, B, C |
| sw03_253b | 582.55 | A, B, C |
| sw03_253c | 2363.91 | A, B, C |

Modify [#2061](../towards-buzz/plan.md) for a forecast. Mark the 11th
click of each maximal run of successive gaps strictly under 0.1 s
(ten such gaps suffice). Ignore later clicks in the run. No merging
using the future. Depth of the mark is z there. Number marks per tag
from 1 before exclusions. No raw click counts as predictors.
A mark becomes available 5 s later (parent travel allowance, hypothetical,
no claim of reception). At each newly available mark on C, for each
other B take the latest strictly earlier mark on remaining A. Require
A to precede C by at most 180 s (three-minute horizon of #3003) and
strictly more than 5 s. A means first of this pair, not first in a dive.

At t = C mark + 5 s apply these screens in order after the time screen.

1. For both marks reject possible copies if another list has any mark
   within ±5 s inclusive of that mark, using only clicks up to t.
2. Both marked depths ≥200 m, separated by ≥30 m (#2061 depth scales).
3. At t, t−60 and t−120 s for B and t for both companions take last
   listed depth at or before that time within 10 s, all needed and
   ≥200 m. Require no adjacent B click gap ≥480 s from the selected
   t−120 click through t. No later hunt definitions or interpolation.
4. Greedy in t order within B, reject if t is less than 60 s after the
   last issue or either donor mark already used for B. Break ties by
   C letter. Consume both at issue, including missing targets.

Score B's last listed depth in [t+50,t+60] s, otherwise missing. This
forecasts recorded points only. Tabulate exclusions, issued and missing
by depth order, clicks and marks by tag, all errors by B and mark ID.
Truncate each list at issue and check unchanged features and decisions.

## Challenge the ordering

Write z for B at t. Motion M = z + 0.5(z − B at t−60), a damped
continuation as in #100 adapted to one minute. Own H adds half the
correction toward B's last ≥200 m mark in [t−180,t] if present, else
zero. Correction toward x from y is x−y clipped to ±10 m (#100).
From H make two forecasts by adding the correction toward A or C's
marked depth respectively. Compare A with their mean (same layers
and history), C (swap order), deeper of the two, H and M. Swapping
breaks priority while keeping the moment, prey setting and both marks.
Always score endpoint absolute error in m. Average over scored decisions,
including identical forecasts. Report changed forecasts, wins, ties,
misses versus mean, and best possible saving if always choosing better.
Separate A shallower (key disagreement), deeper, B recent mark yes/no,
and each B. Count whether actual endpoint is nearer A than C, ties apart.

Pretrend control: at A's **first click of the run** minus one microsecond,
repeat the B history and forecasts including both later target depths,
using the same B screens and outcome window shifted back to end at this
pre-cue cutoff (decision 60 s before cutoff). Compare A's saving over
the mean before and after on the same supported rows. This intentional
look-ahead diagnoses an existing trend. Also split by whether B's final
60 s change up to that cutoff points toward A's marked depth from the
start of that minute (positive product, zero counts as no).
Report unmatched counts. Rerun selection under all four combinations
of ±1 s on b and c (triangle mismatch 0.38 s) and also ±20 s for c
alone per [#3156](../buzz-hunt-control/README.md). List changed keys.
Drop one B and one occupied hour (floor t/3600) at a time without
reselection. Check the key counts and errors independently from source.

## What could this study detect?

As in #3368 require ≥1 m saving over averaging overall and when A is
shallower, lower error than H, M, deeper and swap overall, positive
saving over averaging after each deletion and clock stress and larger
saving after than before. A failed numeric requirement retires this
rule here. If support is missing for a comparison or even oracle
selection cannot reach 1 m overall or on disagreements, call it
inconclusive and preserve failures. One date gives minimum one-sided
sign probability 1/2, zero power at 5% even for perfect agreement.
Dropping the date leaves nothing. No absence inference or progress check.

[Known faults](../../tools/known-faults.md): these tags are outside the
listed sonar, short-list, alias and skipped-time faults. Their completeness
is unverified. Missing marks do not imply silence. Distinct pressure
tracks, deep marks and a coincidence veto cannot rule out partial copies,
echoes, masks, uncertain wear or another caller. The shared-click clock
has no drift bound. Sample rates, filtering delay and direct arrivals
are unavailable. No ordering of heard sounds claimed. Shared prey, phase
and continuing motion can explain a win. A decisive test needs fresh
trios with measured prey, continuous pressure and assigned arrivals.

Replay with Python 3.11+ from root, no manual labels:

~~~sh
python3 -I experiments/buzz-priority/score.py "$D/clall.txt"
python3 -I experiments/buzz-priority/check.py "$D/clall.txt"
~~~
