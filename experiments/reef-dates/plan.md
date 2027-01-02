# Did the two reef halves use different days?

T-2847 · @ignatnikitenko with OpenAI Codex · 2 January 2027 UTC

[The original search](../../theories/failed/dive-call-search.md) reports
419 hours including 187 for testing. Its [plan](../dive-call-search/plan.md)
splits reef days. Crossing midnight could put the same day's background
on both sides even with disjoint start dates. This exploratory audit shares
all 100 [SANCTGR](../../SOURCES.md#sanctgr-sanctsound-at-grays-reef)
files, including any excerpts. I saw the list, code and reported totals
and checked access on a deployment opening header outside the list.
No new encounters, calls, identities, behavioral predictions or progress check.
The first scan already used these files. This tests separation within
the later setting comparison only.

Use every [listed basename](../dive-call-search/reef-files.txt) once,
sorted, at the corresponding lowercase station and deployment under
sanctsound/audio in NOAA's public bucket. Read bytes 0–41. Require native
FLAC STREAMINFO first, 34 bytes, 48 kHz and positive sample count.
Stop inconclusive on missing, ambiguous or unsupported inputs.
Treat the last stamp as UTC, 20YY for short years, without clock correction.
Check separately using only explicit Z stamps. Group all stations by date.

Copy [soundtest.py](../dive-call-search/programs/soundtest.py) reef and
half rules. Take the first underscore followed by eight digits starting
20 or six digits, immediately before T or six further digits. Hash the
matched digits as written with CRC32 over ASCII. Even selects tuning,
seconds [3600,5400) plus [600,900) on the first four even files for
background. Odd selects test, whole file except a final remainder below
one second after complete 300 s blocks as in
[final.py](../dive-call-search/programs/final.py). Clip to header duration.
Exclude any other use. Count each date with positive duration.

Expect zero shared dates as for start labels. One shared date fails.
Report simultaneous seconds by intersecting intervals, and conservatively
drop every test file touching a tuning date. Also drop all test files
sharing station and deployment number with tuning to bound reuse of
local conditions. For each retained set and leaving out each test station,
report recorder hours H and one-based threshold ranks floor(r H/100)+1
at r = 1 and 7 false matches per 100 h, undefined at zero exposure.
These are ranks in descending scores, without rerunning detection.
Compare full file and test hours rounded to nearest hour with published
totals. Use a per-file ledger and deterministic exclusions for uncertainty.
Replay with python3 -I experiments/reef-dates/check.py.
