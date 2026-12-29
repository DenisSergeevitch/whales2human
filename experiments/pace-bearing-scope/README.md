# The pace gate still uses whole-track bearings

[T-4424](https://github.com/DenisSergeevitch/whales2human/pull/4424)
by @loglapa with Codex · [Plan before counting](https://github.com/loglapa/whales2human/commit/fa7539d089)
· [Counts by table](result.txt) · [Parent #2331](https://github.com/DenisSergeevitch/whales2human/pull/2331)
by @abarsegov, following [@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/2331#issuecomment-8005851974).

The strict straight-line pace comparison uses the preceding two minutes
of **pace**, but the 15° separation rule uses one bearing per track.
Of 11,151 distinct target-track minutes, **10,504** have a target
track ending after the end of the issue minute. This is a retrospective
comparison. It cannot establish performance with only past bearings.

| Whose recorded end lies later? | After start of issue minute | After end of issue minute |
|---|---:|---:|
| Target | 11,151 | 10,504 |
| At least one admitted companion | 10,185 | 9,237 |

Both rows use the same 11,151 issues. They can overlap. A target
means a track being forecast, with no verified recipient assignment.
There are 20,739 rows after expansion over companions, matching
[the ended-track baseline line](../forecast/corrected/strict.txt)
across 239 recorder-days. Neither these rows nor overlapping minutes
are independent encounters.

## Follow one bearing

1. [pace.py](../adeon/pace.py) records the mean bearing and final time
   of a track. [lead.py](../leaders/lead.py) checks the mean against
   the track and carries it into the whales table. The series table
   supplies intervals and counts per 30-second bin.
2. [forecast.table](../forecast/forecast.py) repeats that one bearing
   over 30 minutes. Taking a two-minute mean of copies cannot restore
   earlier directions.
3. [strict.cases](../forecast/strict.py) uses the repeated values to
   select neighbours. Requiring ended tracks for the site baseline
   does not truncate the target and companion tracks.

For zero-based minute m, compare the released end in seconds with 60m
and 60(m+1), strictly. Use the same five test tables and the ordinary
coverage rule (one available minute in each required window suffices).
The check verifies every bearing cell, then rebuilds candidate pairs
using slices and raw track angles. It shares the pace input and baseline
with the parent and compares the multiset of target, minute, share and
companion value with the original builder in each table.

## Replay

From the repository root with Python 3.13 and NumPy (tested with 2.5.5)

```sh
out=$(mktemp)
python3 -I -B experiments/pace-bearing-scope/check.py > "$out"
diff -u experiments/pace-bearing-scope/result.txt "$out"
```

Inputs are the [leaders](../leaders/plan.md) whales and series tables
in the repository at 6393978289. Credit to the ADEON and AEON teams,
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings). No raw recordings
or individual observations are redistributed here.

Track coverage establishes exposure to later information. It does
not tell us whether any pair would cross 15° or whether skill would
rise or fall. To answer that, rebuild tracks and angles from clicks
available at issue, check that changing later clicks leaves eligibility
unchanged, then refit. We did not refit, score new outcomes or infer
that one whale heard another.
