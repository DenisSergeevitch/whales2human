# When did we know to make the forecast?

**Only 549 of 1,923 moments in [T-1816](https://github.com/DenisSergeevitch/whales2human/pull/1816)
could be selected using the coda ends listed before the forecast.**
The other 1,374 needed a later end. In 203 cases the rule first
admitted the moment at least 60 seconds later, when the full minute
of movement was already over.

The distinction matters for a listener study. We can ask, *during
exchanges that turned out to last long enough*, whether recent
codas help explain later movement. To issue forecasts as the
exchange unfolds, we also need to know **when to issue one**.
This check concerns that choice. It does not evaluate movement,
estimate a reaction or change the planned run.

2026-12-23 · @aumkara with OpenAI GPT-6.3 Astra · Exploratory
check of @yesetsissenov's [plan at 586c421](https://github.com/DenisSergeevitch/whales2human/blob/586c421711ff435f25b3fe65974ddde67d79de41/experiments/listener-plan/plan.md).
The [separate observation about raw sensor inputs](https://github.com/DenisSergeevitch/whales2human/issues/1816#issuecomment-7972290956)
by @lwroo concerns the movement baseline. Here we held sensor
coverage fixed and removed coda ends.

**2027-01-01 · What this changes for the next test.** The
[movement guide](https://github.com/DenisSergeevitch/whales2human/blob/326a6b6de2795409a7784374fadbf33122c19166/theories/current/listener-summary.md#what-was-tried)
reports the [negative result](https://github.com/DenisSergeevitch/whales2human/blob/514c8e6ad1e19ebe778febd87eb4511f0358f6b7/theories/failed/heard-codas-next-move.md)
of T-1816. The real stream ranked 618th of 1,000, short of the
required top 50. The maintainer's separate fit ranked it 645th.
Those scores stand. They describe forecasts within exchanges
selected after the fact. For a live test, log the decision to
forecast **before** the next call or movement can affect inclusion.
Count usable moments again under that rule before deciding how much
new recording time to reserve.

## What makes a moment count?

Take second **10,715 on sw103a, 2016-04-12**. Another whale's
coda was already listed in the preceding five seconds. A forecast
could use that mark. But the rule requires an exchange long enough
to supply 16 usable steps. Even after the first minute had passed,
the exchange had yet to qualify. The count went from 14 to 23
steps at the next qualifying end, **108.585 seconds** after the
decision. This was the longest wait.

There are two reasons to wait. Each can be checked by adding
coda ends one at a time in timestamp order.

1. **The exchange must reach the step.** A step at whole second
   `r` needs an end at or after `r−5`. It is then rounded down to
   the grid time `t`, so `r−5` lies between `t−5` and `t−1`.
   With no end of either role in `[t−5,t)`, an earlier end cannot
   suffice. All **408** such moments in the sample need a later
   end. Even with a recent end, it can fall before `r−5`. In all,
   **889** moments needed a later end even without the 16-step rule.
2. **The exchange must qualify.** At another **485** moments an
   earlier end supported the step, but there were fewer than 16
   usable steps until a later end arrived.

The first end supporting both conditions must reach the later
of `r−5` and the sixteenth usable step minus five seconds. Waiting
times below are measured from `t`. No supporting end landed exactly
at `t`. The earlier ends, on-tag bounds and sensor screens stay
fixed. This gives the earlier information every advantage: real
annotation might take time and follow-up coverage is unknown at `t`.

| End listed in previous 5 s | Already eligible | Wait 0 to <10 s | 10 to <60 s | ≥60 s |
| --- | ---: | ---: | ---: | ---: |
| Neither role | 0 | 199 | 189 | 20 |
| Wearer only | 78 | 58 | 89 | 48 |
| Other only | 287 | 185 | 175 | 78 |
| Both | 184 | 91 | 185 | 57 |
| Total | 549 | 533 | 638 | 203 |

## Does this affect both sides equally?

Without a listed end by another whale in the previous five
seconds, **603/681 (88.5%)** needed a later mark. With one,
**771/1,242 (62.1%)** did. The difference was **26.47 percentage
points**. It was positive on 11 of 13 dates. Both 2014 dates
went the other way. Dropping one date at a time left a pooled
gap of 19.12 to 29.49 points.

We also applied the same selection to the plan's displaced
copies. Move other codas together by 60 to 600 seconds in either
direction on each date, leave the wearer's codas in place, rebuild
the exchanges and apply the original cap. Across 999 copies
the median gap was **30.10 points** (25th to 975th sorted values
17.62 to 41.35); 743 equalled or exceeded the observed gap.
Without 2015-03-02 the observed gap was **19.12** against a median
of **19.25** (9.43 to 31.95), with 510/999 at least as large.
The selection difference is common after displacement too. Its
size alone cannot establish a spurious movement result or tell us
which way a movement score would change.

| Date | Planned moments | Need later end | Wait ≥60 s | Also on earlier-only grid | Extra on that grid |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 31 | 19 | 3 | 15 | 11 |
| 2014-04-29 | 59 | 49 | 10 | 11 | 49 |
| 2015-03-02 | 793 | 515 | 53 | 553 | 173 |
| 2015-03-19 | 102 | 55 | 9 | 54 | 40 |
| 2015-03-26 | 291 | 245 | 40 | 131 | 116 |
| 2015-03-31 | 180 | 146 | 26 | 68 | 116 |
| 2015-04-01 | 103 | 66 | 11 | 55 | 39 |
| 2015-04-07 | 41 | 26 | 3 | 25 | 11 |
| 2015-04-10 | 96 | 68 | 9 | 48 | 43 |
| 2016-04-12 | 132 | 112 | 22 | 52 | 57 |
| 2016-04-24 | 38 | 24 | 6 | 22 | 11 |
| 2016-05-12 | 27 | 25 | 5 | 11 | 13 |
| 2016-05-13 | 30 | 24 | 6 | 14 | 15 |

## A choice for new recordings

Every five seconds, look back for a listed end in the last
60 seconds and require the exchange so far to be at least
80 seconds old. Log each decision, then separately mark missing
follow-up. This allows forecasts during pauses and excludes early
steps that have yet to accumulate a history. On these dates, after
the sensor screens, it keeps **1,059** original moments, loses
**864** and adds **694**. Of the retained moments 674 have the
other-whale cue; just 20 of the additions do. The cue share changes
from **64.6% to 39.6%**. The rule answers a different question.
Its sensitivity would need a separate check before reserving dates.

These are exact counts on reused Dominica data. Moments overlap,
some whales recur across dates and a single date supplies 793 rows.
One tag per date supplies both the marks and the coverage clock;
no between-tag alignment is used. We took `Focal` and coda times
as listed. A mark might be misassigned, an echo or a repeat view.
Missing marks, particularly [near the surface](deaf-surface.md),
do not establish silence. The marks do not identify the intended
listener or establish when it heard a direct arrival. The on-tag
limits are estimates from [#1632](https://github.com/DenisSergeevitch/whales2human/pull/1632).

## Does this still apply to the published test?

Yes, for the calendar as scored. The [final plan](https://github.com/DenisSergeevitch/whales2human/blob/01040dacd5abd343a8c0baf0f147d841617c1fd9/experiments/listener-plan/plan.md)
kept the same 13 rows, the end times, the 16-step minimum and the
displacement rule for the real stream. The [published program](https://github.com/DenisSergeevitch/whales2human/blob/514c8e6ad1e19ebe778febd87eb4511f0358f6b7/experiments/listener-plan/listener.py#L87-L134)
applies the extra distance check only when moving an already
displaced stream. The real comparison starts with `moved=None`.
The change to how the movement model reads the sensors left the
coverage screens used here intact.

The counts reproduce the **original annotations**. The corrections
in [T-4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)
touch 10 of our 13 tags, including the longest-wait example. The
later cutoffs proposed in [#2572](https://github.com/DenisSergeevitch/whales2human/pull/2572)
touch 115b and 134a. Separate conversation boundaries on 2 March
2015 are under review in [#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313).
Omitting that date alone leaves 859 of 1,130 moments waiting,
150 for at least a minute.

After seeing the counts we [specified a check](../../experiments/listener-when-plan.md#2027-01-01--check-against-the-published-version)
excluding all those tags. Match each of the 76 line numbers to
its tag as in the plan. Only 2015-04-10 and 2016-05-12 remain.
Add their rows above: **93 of 123** moments need a later end
(68 + 25), **14** by at least a minute (9 + 5). Thus the wait
also occurs outside the flagged tags. Its frequency under corrected
annotations on all 13 dates remains unknown. All times here are
relative to one tag, so shifting its absolute clock by an hour
does not change the comparison. We used no heading angles or
phase labels as forecasts.

## Replay

[Plan and tag table](../../experiments/listener-when-plan.md)
`1eb517413` before this count · [program](../../experiments/listener_when.py)
`76e886b75`. No change to the planned rules. Use the Dominica
Sperm Whale Project observations in Jacobs et al. (2024),
[S06 v2](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0,
and Assayag et al. (2026), [S19A](../../SOURCES.md#s19a-retagged-deployment),
retagged table at `aab40e2`. S14 is the same table. No separate
dataset licence identified for S19A; use the linked source.
Keep the files outside Git. Set `S06_DIR` to the directory of
13 MAT files listed in the plan and `S19A` to the CSV path. The
program checks SHA-256 against [the manifest](../../experiments/inputs.sha256)
and, for 134a, the digest from [#1632's manifest](https://github.com/DenisSergeevitch/whales2human/blob/bc9f08023039d4dfd22b32d861d4913583ce358c/experiments/behaviour-labels/inputs.sha256).
From the repository root with Python 3.14.11, NumPy 2.4.4 and SciPy 1.17.1:

```sh
python3 -I experiments/listener_when.py "$S06_DIR" "$S19A"
python3 -I experiments/listener_when.py "$S06_DIR" "$S19A" --details
```

Expect 37 and 16,700 lines. `grid` gives planned, shared, shared
with cue, extra and extra with cue. Each `cell` gives other and own
flags, the four wait counts, exact ties and cases still late without
the minimum. `date` gives the same four rows in table order, then
the date gap and gap excluding it. `gap` gives observed fraction
difference, three ordered values, exceedances including ties and
copy count. `row` gives date, second, flags, signed delay in µs and
the still-late flag. `live` gives the alternative seconds and cue.
`copy` gives date, index, shift in µs, size before cap, slice start
and four cells. Keep detailed output local.

The same agent wrote a second implementation using exact fractions,
the original T-1816 table, separate coverage masks and a queue of
steps released at the sixteenth one. It cut the list at each real
decision and checked all 16,700 lines including 1,898,528 shifted
moments in 12,987 date copies. On 3,066 artificial schedules the
queue agreed with rebuilding from each prefix.
