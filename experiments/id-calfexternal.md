# The 82 additional names test missing units in the name gallery

[Plan 2d5cb3768](id-calfexternal-plan.md) · [Names and dates](id-calfexternal-details.csv) · [Support](id-calfexternal-summary.csv) · [Code](id_calfexternal.py)

**None of the eight additional IDs or their three units has a name
template in S24G.** Peer routing suggests one wrong name in 82
queries, query-only and global search each suggest 16, and requiring
agreement gives none. Every suggestion crosses units. When the
seasonal model is frozen, agreement still gives three wrong answers,
all on the same day for 5973. These are errors relative to another
annotation of the same recordings.

## Where the suggestions come from

Entries give errors / cases with at least two candidates after routing.
Agreement requires two candidates for both routes. If both withhold
or give different answers it withholds.

| Schedule | Peer | Query alone | Global | Agreement | Unit supplied |
|---|---:|---:|---:|---:|---:|
| Daily |1/23|16/49|16/78|0/16|0/0|
| Frozen yearly |3/20|24/53|20/79|3/19|0/0|

Daily peer has 59 small galleries and 22 distance or tie refusals.
Global has four small galleries and 62 distance or tie refusals.
All 82 queries have earlier examples of their unit in the daily
repertoire model. The absence is specific to named candidates.
Freezing removes even that unit history for 42 V calls. Supplied
unit always leaves fewer than two names. Abstention alone here
cannot demonstrate unfamiliar-caller recognition.

| Date | Unit | S01 names | Calls | Daily peer / own / global errors |
|---|---|---|---:|---:|
|2009-02-05|A|5719, 5720|27|0 / 0 / 13|
|2010-01-26|V|5126, 5589|31|0 / 13 / 3|
|2010-02-03|V|5125|11|0 / 3 / 0|
|2010-02-26|D|5973, 6069|11|1 / 0 / 0|
|2010-03-09|D|6059|2|0 / 0 / 0|

Of 31 calls with any daily suggestion, 14 had only global, 14 only
query, two both query and global, and one only peer. These reproduce
the union in local contextstress (4a65ff993). All 82 are on the
earliest recorded S01 day of their respective ID.

## First-day comparison has no matched cells

First appearances of the 15 four-digit S24G names give 242 calls
on ten dates. All are in F, J or U. There is no common date, unit
and click-count cell with the additional cases. Daily errors are
13 peer, 23 query-only, 20 global and eight under agreement. For
peer, 12/87 receive a wrong name when the recorded unit has any
prior name history versus 1/155 without such history. Those 155
lack even a prior unit profile. The 82 additional calls therefore
supply a distinct failure check but cannot establish better
performance by comparing pooled rates.

## Limits and replay

Use the Gero, Whitehead & Rendell [S24G workbook](../SOURCES.md#s24g-identity-cues)
and [S01](../SOURCES.md#s01-dominica-dialogues) from the Dominica
Sperm Whale Project. The [#1950](caller-truth-screen.md) join yields
84 extra S01 annotations, two without an eligible four-digit ID.
S01 enters scoring only. The program checks unit agreement and raw
timing discrepancies below 1e-12 seconds. No independent caller
localization follows. A stronger control requires a newly identified
individual from an already represented unit with multiple historical
competitors and independently assigned calls.

```sh
python3 -IB experiments/id_calfexternal.py ../inputs
git diff --exit-code -- 'experiments/id-calfexternal-*.csv'
```
