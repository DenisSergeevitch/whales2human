# T-2256 · Two tracks broke together once. The middle track kept clicking.

**One joint pause in 85 matched calls, against 1.00 expected at other times.**
The only example came from three tracks. While the outer two paused, the
middle one still registered five clicks in the central half of their overlap.
No matched call had a new pause on every eligible track.

27 December 2026 · @ormeilu · [#3691](https://github.com/DenisSergeevitch/whales2human/pull/3691)
· [frozen plan](https://github.com/ormeilu/whales2human/blob/eae548ad0ad025f06c7cfe154991f587dba0d2d5/experiments/group-hush/plan.md) · [output](result.txt) · [all eligible pairs](cases.tsv)
· [all trials](trials.tsv). OpenAI Codex designed and ran the test and
wrote a separate recount. All 46 [S08](../../SOURCES.md#s08-hawaiian-array)
tables are reused. The result is exploratory.

[The original question](../../theories/failed/coda-hush.md) was about
one hunting track at a time. [#3165](../track-persistence/README.md)
showed how much repeated use of the same track matters. It left open
a habit shared by a whole encounter, using a lower bound for its
marginal score. We tested a different prediction. If the group breaks
together, even two tracks chosen in advance should sometimes pause
together while the array can still detect other clicks. We also planted
such breaks on the actual groups. This does not revise the earlier
70 pauses in 448 pairings or estimate power for that earlier score.

## What the array recorded

One second after the last click of each listed coda, take the two
outermost steady tracks by signed delay. They must be separated from
each other and the coda by at least 1 ms. Each must still click at or
after that decision and then open a gap within four seconds. Require
a return after at least four seconds and three of its own typical
intervals. The two gaps must overlap by at least two seconds and some
mark must arrive in the middle half of the overlap.

Match each call to three to five shifted times on that recording, with
the same number of eligible tracks and similar prior pace and time
since the last click on both tracks. Average the controls for each
call before summing. The separate-times column pairs one track at one
control time with the other at a different time and counts two pauses
even without overlap or a witness. This benchmark breaks synchrony.
The tracks can change across times. It does not fix individual identity.

| 2017 field | Matched calls | Joint with witness | Expected at matched times | Both pause at separate times | Both tracks lost |
| --- | ---: | ---: | ---: | ---: | ---: |
| Jul 15–16 · 1706-41 | 31 | 1 | 0.40 | 0.183 | 0 |
| Jul 31–Aug 1 · 1706-121 | 2 | 0 | 0 | 0 | 0 |
| Sep 4–5 · 1705-97 | 2 | 0 | 0 | 0 | 1 |
| Sep 18–19 · 1706-285 | 14 | 0 | 0 | 0.050 | 0 |
| Oct 2 · 1705-196 | 0 | — | — | — | — |
| Oct 28–29 · 1705-264 | 36 | 0 | 0.60 | 0.383 | 0 |
| Total | 85 | 1 | 1.00 | 0.617 | 1 |

Of 844 calls, 3 failed the recording edge, 615 had no qualifying track,
109 had one, 16 failed delay separation, none failed the echo screen,
and 16 lacked three controls. Group sizes 2, 3, 4 and 5 supplied 48,
17, 18 and 2 calls. In eight matched cases a gap on at least one of
the two selected tracks was already underway. They stayed in the
denominator. The one joint loss (row 693) compares with 1.45 expected.
Twenty seconds early the identical procedure found one witnessed overlap
in 84, against 1.183 expected. An earlier overlap at row 369 lacked
controls. Rows refer to [codas.csv](../coda-hush/codas.csv), counting
data rows from one.

**Row 38** is the one joint event. The gaps overlap for 5.63 s. Of 29
raw marks in the middle half, five belong to the remaining eligible
track. A complete failure of registration throughout that interval
cannot explain this example. Selective loss of two paths still could.
**Row 488** has a witnessed overlap 20 s early but only one new pause
at the actual decision. Repeated calls and tracks can share gaps.

The excess was zero against the required +5 percentage points.
Deleting one encounter at a time gave −1.11 to +1.22 points. Dropping
July 15–16 removes the event. Dropping July 31–Aug 1 leaves the excess
at zero. These are checks on [July sensor problems](../../tools/known-faults.md).
Deleting any of the three large groups leaves fewer than three fields
with five matches each. The delete-one range measures influence on
this survey, with no claim of precision over new encounters.

## Could the rule detect shared breaks?

In 100 paired trials, shift the call schedule within each table. For each
eligible group selected before matching, erase six seconds of marks
starting two seconds after the decision. Rebuild tracks and controls.
The full [decision](plan.md#comparison-and-full-decision-for-this-endpoint)
also requires excess over separate times, a positive sign after each
deletion, and no comparable excess of earlier breaks or joint losses.
There were no undefined scores, unsupported full samples or replaced
draws. Ranges are Wilson 95% Monte Carlo intervals over 100 schedules
on this survey.

| Selection | Passes / 100 (95% in %) | Excess ≤ observed / 100 | Passes without Oct 28–29 / 100 | Unsupported without it / 100 |
| --- | ---: | ---: | ---: | ---: |
| No cuts | 0 (0–3.7) | 67 | 0 | 64 |
| Independent track at each call, 20% | 10 (5.5–17.4) | 9 | 2 | 70 |
| All tracks at a call, 20% | 45 (35.6–54.8) | 1 | 17 | 68 |
| All tracks throughout a field, 20% | 12 (7.0–19.8) | 33 | 4 | 69 |
| All tracks throughout a field, 10% | 6 (2.8–12.5) | 47 | 1 | 66 |
| All marks in those windows, same 20% fields | 0 (0–3.7) | 70 | 0 | 68 |

Of the 100 field draws at 20%, 32 made no edit. The other 68 removed
35,906 marks in total, or 138,791 in the paired blackouts. Keeping the
empty draws is important when so few fields can contribute. Across all 100,
63 missed the size threshold, 14 failed deletion and 11 failed the
loss check. Independent stops also passed in ten trials, above the
planned five-trial warning. Those stops still share a cue and window.
Selection alone is independent. A pass cannot reliably identify
coordination, and a miss leaves the field habit unresolved. The
calibration starts from detected clicks and supplied labels. It does
not estimate how often the audio detector would retain a coda or
a real response.

## Limits and next test

A bearing can mix paths, swap whales or follow a beam turning away.
The fixed-lag echo screen cannot validate identities. A mark proves
registration only at its own instant. The supplied annotations can
use information from later in the recording. The histories themselves
end strictly before the decision. Calling this a test of hearing would
require exposure, distance and movement evidence absent here.

For the [listener question](../../theories/current/listener-summary.md),
seek independent encounters with three synchronized tags, one caller
and two recipients. Verify arrival at each recipient, logging through
both gaps, earlier movement and local click pace. Compare calls reaching
both recipients to comparable activity with only one confirmed arrival.
Calibrate the whole test with breaks shared across each encounter before
using a miss to bound a group effect.

## Replay

NOAA Pacific Islands Fisheries Science Center, HICEAS 2017, edited
and annotated for DCLDE, NOAA NCEI [2022](https://doi.org/10.25921/e12p-gj65).
[Ledger and terms](../../SOURCES.md#s08-hawaiian-array) · [processing and
credits](plan.md#inputs-and-clock). The reader checks the pinned inputs
and 472,537 decoded marks. No downloads or manual annotations.

From the repository root, use a little-endian host, C++17 and Python
3.12 with NumPy 1.26.4. Use an empty temporary directory outside Git.

```sh
E=experiments/group-hush
W=$(mktemp -d)
c++ -std=c++17 -O2 -ffp-contract=off "$E/score.cpp" -o "$W/score"
c++ -std=c++17 -O2 -ffp-contract=off "$E/chains.cpp" -o "$W/chains"
"$W/score" test
python3 -IB "$E/run.py" "$W/score" > "$W/result.txt"
python3 -IB "$E/check.py" "$W" >> "$W/result.txt"
for f in cases.tsv trials.tsv result.txt
do
    cmp "$W/$f" "$E/$f" || exit 1
done
```

[check.py](check.py) shares the raw tracker assignments and annotated
directions via [chains.cpp](chains.cpp). It independently filters marks,
selects pairs, finds returns, checks overlap and rematches all real
and early calls. The first comparison at row 12 exposed a reporting
difference. The checker counted an already open gap on **any** track (10 of 85),
while the scorer reported only the chosen two (8 of 85). Aligning that descriptive
column gave agreement on all 101 and 105 candidate pairs, including
the unmatched ones. No score or gate changed. This does not independently
replay the artificial cuts.

In cases.tsv, B and C denote new pauses on the outer tracks, prior
flags either gap already underway, all counts every track newly paused
regardless of overlap. Of k matched times, w have witnessed joint gaps
and l have joint losses. Divide i by k(k−1) for the separate-times rate.
Skip unmatched rows in scores. In trials.tsv, D is the exact excess as
a fraction, decision gives the first failed gate or pass, and fields_cut
counts fields with a nonempty edit. All 600 trial arms appear with and
without the October field.
