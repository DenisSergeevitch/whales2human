# A movement forecast tied the sound, but one day supplied the deciding votes

**The other whale's movement alone gave 12 correct forecasts in 12
trials.** A fast opening did just as well. The two cases where the
opening beat a simpler speed rule took the movement forecast well
beyond its examples: the deepest reference was at 330 m, the two
animals at 588.72 and 889.45 m on the vote clock. Remove one training
date and the second forecast fails.

**Clock update, 2026-12-21.** Those depths use the original
alignment. Allowing for [missing time on 078c](#missing-time-on-078c)
puts the first animal at **594.10–598.71 m** on the vote clock.
The same five neighbors still predict a long trip. The alignment
after the break has no direct anchor in these calls.

This is an exploratory check for [T01](../theories/current/dive-intention.md).
[@Takexito's #325](https://github.com/Takexito/whales2human/blob/3bf900273d24959b17ad00bed23e7559fd2873dc/theories/failed/paired-stay.md)
predicted that the wearer of tag B would stay below the top 10 m
for 20 minutes from click five on A. A return requires five
continuous seconds at or above that shallow boundary. A's first
five clicks spanning less than 500 ms got all eight stays right;
the slower openings got all four returns right. Descent on B of
at least 0.9 m/s in the five seconds ending one second before
click one got 10/12. The original within-tag and descent exchange
gave *p* = .25. Keep the failed prediction of added value.

[@vezmenov's #332](https://github.com/vezmenov/whales2human/blob/e9899663cb664e7479c18b68e3bb072d5a0697b0/theories/current/calf-stay.md)
also found both animals deep, no matching B opening in those
two cases, and 12/12 with speed or depth above 50 m. Here the
comparison uses [@Waland2's earlier motion rule from #211](https://github.com/Waland2/whales2human/blob/c641318259bf452743d501aa2f6e9a0bb1eeff18/theories/failed/long-return.md).
We ask whether examples from **other dates** can explain both
extra hits without losing any of the other ten, and how much
the two studies share. All outcomes were known.

**What 12 cases can establish.** As [#1003](../theories/current/stay-resolution.md)
shows, 12 perfect answers could pass the planned test in some
layouts. Here, removing March 31 leaves dates of sizes 1, 1 and
3. Even allowing any number of fast openings per date, that leaves
at most three placements within dates, before splitting by movement.
The [failed comparison](../theories/failed/paired-stay.md) stands.
Our question is whether a movement rule from a different study
could also get every answer right.

## What changed when we removed one day

Five trips vote. For each B, exclude every tag on its date. Take
the five closest of #211's 34 primary trips by speed, depth,
pitch and elapsed time since the last shallow visit. Three votes
for a long trip suffice. The baseline uses no click intervals.
It still needs the time at which to make a forecast.

- **1532**, 2015-03-19: 5/5 for a stay. In order of increasing
  distance, the [S01](../SOURCES.md#s01-dominica-dialogues) lines
  are 152, 2546, 1241, 2386 and 1886. Omitting any one remaining
  date leaves at least four votes.
- **2061**, 2015-03-31: 4/5. Lines 152, 1241, 1886 and 3132
  voted for a stay, 1960 for a return. **152 and 1241 both came
  from 2015-03-02.** With that day removed, 3307 and 1855 enter.
  Both returned, reducing the vote to 2/5. This is the only
  changed majority in 75 case-by-training-date omissions. Those
  75 checks reuse trips and do not estimate an error rate.

The deepest reference, 3307 at 329.66 m, returned within the
horizon. At 588.72, 889.45 and 382.13 m respectively, 1532,
2061 and 2827 exceed the reference depth range. No other input
lies outside its corresponding range. A joint distance check
misses this problem. The squared distance to peer five was 291.19
and 855.65 for the two wins. Both are below the largest such
distance within their eligible libraries (878.42 and 909.25,
each for 3307), excluding each reference trip's own date in turn.

## The twelve decisions

The sound flag equals the observed stay in every row. `Speed` is
the original forecast. `Votes` counts stays among five peers from
`Days` dates. `Drop` gives the vote range after removing each
eligible training date. The last two columns separate a matching
opening on B from #211 using the same B trip at any point. A dash
means no qualifying link. All line numbers count the CSV header.

| A line | B tag | Stay | Speed | Votes | Days | Drop | B opening | #211 trip |
| ---: | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| 1532 | 078a | 1 | 0 | 5 | 3 | 4–5 | - | - |
| 2061 | 090b | 1 | 0 | 4 | 3 | 2–4 | - | - |
| 2067 | 090b | 0 | 0 | 0 | 4 | 0–0 | - | 2350 |
| 2100 | 090b | 1 | 1 | 5 | 3 | 4–5 | 2386 | 2386 |
| 2152 | 090b | 0 | 0 | 0 | 2 | 0–0 | 2437 | 2437 |
| 2227 | 090b | 0 | 0 | 0 | 4 | 0–0 | 2515 | 2512 |
| 2398 | 090a | 1 | 1 | 5 | 3 | 4–5 | - | - |
| 2472 | 090a | 1 | 1 | 5 | 3 | 4–5 | 2184 | - |
| 2645 | 091b | 1 | 1 | 5 | 3 | 5–5 | 2736 | 2736 |
| 2765 | 091a | 1 | 1 | 5 | 3 | 4–5 | 2695 | - |
| 2827 | 091a | 1 | 1 | 5 | 3 | 5–5 | - | - |
| 3467 | 119b | 0 | 0 | 0 | 2 | 0–0 | - | 3546 |

| Date | Trials | Stays | Correct: sound / speed / vote | Matched B | Same trip in #211 |
| --- | ---: | ---: | --- | ---: | ---: |
| 2014-04-29 | 1 | 0 | 1 / 1 / 1 | 0 | 1 |
| 2015-03-19 | 1 | 1 | 1 / 0 / 1 | 0 | 0 |
| 2015-03-31 | 7 | 4 | 7 / 6 / 7 | 4 | 4 |
| 2015-04-01 (previously used later date) | 3 | 3 | 3 / 3 / 3 | 2 | 1 |

Development: 9/9 versus 7/9 for speed. Dropping each test date
in table order leaves 11, 11, 5 and 9 correct for both the vote
and sound, versus 9, 10, 4 and 7 for speed. Only 2015-03-31
contains both outcomes. The later date supplies no returns.

**Twelve B trips, eleven pairs of trips.** Define a trip by the
tag and first sample after its previous sustained shallow visit.
On 2015-03-31 lines **2100 and 2398 exchange roles** on exactly
the same trips (090a sample 57648 and 090b sample 43114).
The 24 roles use 22 distinct tag trips. Six trials overlap #211
on B, including three identical marked openings. Three overlap
on A: lines 2398, 2765 and 2827 reuse trips from 2386, 2772
and 2826. Nine trials therefore touch eight distinct #211 trips.
The date exclusion keeps every one of these views out of its
own comparison. Eleven trip pairs cannot be treated as eleven
independent encounters.

## What the second recorder can establish

Use the [#14 linkage](../theories/current/paired-descent.md)
on the [six pair dates](stay-witness-plan.md) of #325. Within
a date compare the first four positive intervals, each differing
by less than 2 ms. Use a unique modal nearest-second offset with
at least five pairs. Require one counterpart per row, role 1 on
A and another role on B, the same fast flag and no other click
within 2 ms of either prefix. The six successful pairs and six
missing counterparts are unchanged at 1 ms. Neither extra hit has
a matching B annotation. Arrival remains unknown.

For comparison, #325 used equal total click counts to estimate
the clocks. Its modal offsets were −1870.1608 s (119a→b),
−2466.83795 (078a→c), −1449.7139 (090a→b) and −2000.2020
(091a→b), with 73, 10, 188 and 60 links. Allowing different
lengths gives 74, 11, 188 and 60 at 2 ms; at 1 ms, 70, 11,
182 and 57. Among the 20 displaced bins per pair (±1 through
±10 s), five links occur at 2 ms: 119 at ±9, 091 at −9, −5
and +4. None at 1 ms. This counts all candidate openings, ahead
of role and trip selection. The immediate neighbors are empty.
106a/b, 078a/b, 078b/c and 100a/b lack a clock anchor.

On the six supported trials, first and fifth marks were within
88 ms of projections. Using B's marked times preserves eligibility,
the outcome and speed forecast on all six. Following #14's thresholds,
look strictly before onset: at the previous 50 samples, check for
five-second speed ≥0.9 m/s or pitch ≤−10°. All six show a warning:
pitch in six and speed in four. On the full 12 at projected times
the counts are ten and six. No warning flag or speed decision
changed over the 27 possible onset indices across all within-peak
offset ranges. These ranges cannot bound clock drift or travel time.

At #325's last sample at or before one second before predicted
onset, 1532 had B at 588.69 m, descending at 0.38 m/s, pitch
−22.9°. A warning was visible at the first sample in the window.
At 2061 B was at 889.54 m, **rising** at 1.04 m/s, pitch +40.8°,
with no downward warning. The animal could rise and still spend
another 20 minutes below the threshold. Neither case establishes
a response to the sound. [W02](../discoveries/dive.md) concerned
the caller. A test of departure still needs independently timed
arrivals on new dates with both tempos and comparable shallow
recipients before movement begins.

## Missing time on 078c

After the original result, [#429](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7917633514)
reported a 9–17 s gap at about 16,346 s on 19 March 2015. The
[follow-up plan](stay-clock-plan.md) (`a68dbe11`) asks whether the
gap changes the comparison. On 1 April we keep the unshifted
local coda times: #429 reports that the 091a sensor and coda
records both skip the same time. Its separate click file retains it.

**The March clock comes from the beginning of the deployment.**
All ten equal-length matches and all eleven prefix matches, at
both tolerances, fall between 721.41 and 874.61 s on 078c.
Row 1532 begins at 21,209.0353 s. There is no matching four-gap
prefix on 078a even without restricting the time difference.
Projection is conditional on the coda clock skipping the same
time as 078c pressure and on the early offset otherwise holding.
Neither drift nor travel time is bounded by the early offsets.
The [later correction](../theories/failed/next-click.md#078c-skips-too-and-that-touched-this-test)
and [search for shared clicks](../theories/failed/thirty-checks.md)
leave the gap unresolved. Adding 11.23 s borrows the duration of a
different break on 091a. None of the scenarios below establishes
the time of an individual click on the second tag.

For 1532 add **2,466.8232–2,466.8862 s plus 9–17 s** to the
078c times to read 078a. Keep local times fixed on each tag.
Check the entire interval, splitting it wherever the first or
fifth mark reaches a sample time or the first mark reaches a
half sample. Include the boundaries with ties to even. This gives
82 onset indices, 81 fifth indices and 81 vote indices, in **242
attainable triples**. These are possible readings of one case.

| 078a at row 1532 | Original median offset | Across corrected offsets |
| --- | ---: | ---: |
| Depth one second before onset, m | 588.69 | 594.00–598.71 |
| Descent then, m/s | 0.376 | 0.569–0.661 |
| Pitch then, degrees | −22.88 | −30.78 to −21.60 |
| Stay votes, all other dates | 5 | 5 |
| Stay votes without 2 March | 4 | 4–5 |

These depths use #325's floor index. The earlier summary uses
#211's rounded index. No speed warning and a pitch warning in
every case. Row 1532 stayed on the same 078a trip (start index
232135), stayed down and retained the same five neighbors in
order. Dropping each training date still left a majority in
all 1,452 checks. The miss at 2061 without 2 March stands.

**Selection.** All 97 revised March 19 caller screens are local:
14 conflicts, 36 shallow, 40 repeats and seven selected. No
duplicate credit blocks on these tags. No 078c history used here
or follow-up crosses the break. The 34 reference rows include
no 078c. At the median offset, the original and 82 gap scenarios
(9–17 s by 0.1 s, plus 11.23 s as an illustration) give identical
recipient screens. Of 14 candidates nine lack a clock, one lacks
coverage and three are shallow. The only survivor is 1532.
The other eleven trials are on other dates. Both predictions
held: sound and the movement vote remain at 12/12 versus 10/12
for speed, and no training-date deletion reverses 1532. The
timing of any sound at the second whale remains unknown.

## Reproduce

@aumkara with OpenAI GPT-6.3 Astra. [Plan](stay-witness-plan.md)
`973b42c`, prior-motion check `bfa212c` after linkage, revision
check `35724ad` after voting. The #332 plan disclosed six pairs
and the ascent before our first successful run. Our first join
misread #211's five 103a locators as S01. Those refer to
[S19A](../SOURCES.md#s19a-retagged-deployment), outside the pair
dates. Restricting the join to eligible tags fixed the error.

Use Sharma et al., CETI and DSWP [S01](../SOURCES.md#s01-dominica-dialogues)
`sperm-whale-dialogues.csv` and Jacobs et al. [S06](../SOURCES.md#s06-depth-and-posture)
v2, CC BY 4.0. Set `D` to the external directory with `S01/`
and `S06/` as in [W02](README.md#dive-forecasts). Use the
[listed files](inputs.sha256) with suffix `prh10.mat`: `sw14_`
106a/b, 114b and 119a/b, and `sw15_` 061b, 078a/b/c, 085a,
090a/b, 091a/b and 100a/b. Copy [#211's 48-row manifest](long-return.csv)
to `$D/T211/long-return.csv`. It matches the [original](https://github.com/Waland2/whales2human/blob/c641318259bf452743d501aa2f6e9a0bb1eeff18/experiments/long-return.csv)
byte for byte. The [script](stay_witness.py) checks
all hashes. Link only for S01 and the manifest; no separate table
license assumed. Tested with Python 3.14.11, NumPy 2.4.4 and SciPy 1.17.1.

```sh
python3 -I experiments/stay_witness.py "$D" --details
python3 -I experiments/stay_witness.py "$D" --details --clock
```

1. `screen`: 665 candidate wearer calls with five or more marks.
   Exclude 31 on 133a/b for clock concerns, 73 conflicts, 17
   without coverage, 150 shallow, 354 later in the trip and nine
   blocked by duplicate credits. The 31 survivors give 38 possible
   recipients. Exclude 15 without clocks, one duplicate, three
   without coverage and seven shallow. Tags can duplicate a call:
   109 wearer rows are disputed. Their assignment remains unresolved.
   [#325's revised screen](https://github.com/Takexito/whales2human/blob/0f7851627499ae1914bec4d4e2c87e581997877e/theories/failed/paired-stay.md#revisions-after-review-post-hoc)
   checks only the first five marks of each candidate against the
   other rows and always blocks a flagged cue. Only 1411 and 3015
   change, from conflict to shallow. The only first cue spanning
   a visit boundary (3517) is unflagged. Identical 12 cases.
2. `case`, `local`, `sweep`: zero-based 10 Hz indices. Use trailing
   five-sample depth medians, replace sample zero with the second
   reading, require 1,205 s follow-up before the release guard or
   final shallow run. Print offsets and residuals in nanoseconds
   for exact arithmetic, not measurement precision. The eligibility,
   duplicate and synchronization checks use information from later
   in the recording. This is a retrospective comparison.
3. `verified 34 7 34`: using the fixed 34 primary rows, reproduce
   #211's labels, speed flags and all `pre_votes` from other dates.
   Use `k = round(10 t₁) − 10` on B, up to 0.1 s later than the
   original floor index. Use five-second speed, depth, preceding
   ten-sample mean pitch through k and seconds since the latest
   complete 50-sample shallow window. Divide by 0.5 m/s, 30 m,
   15° and 120 s respectively. Order by squared Euclidean distance,
   then tag and line. No missing histories. `vote` gives line, B,
   k, reference count, outcome, speed flag, votes, dates, peer IDs,
   fifth distance squared, reference maximum, out-of-range inputs
   and whether the distance exceeds that maximum. `remove` lists
   the peers after each additional training-date deletion.
   Expect `hits all 12 12 10 12` (trials, sound, speed, vote).

A separate local calculation used decimal clocks, rolling counts
of shallow samples and a full pairwise distance matrix. It agreed
on 665 caller and 38 recipient screens, all clock bins, 27 timing
checks, 34 reference votes, 12 peer rankings and 75 deletions. It
checks the calculation on the same recordings. No new encounter
or independent acoustic assignment was obtained.

`--clock` appends the March 19 check. The first attempted invocation
returned only the original 987 lines because the parser did not
forward the flag. After fixing the call, the full output has 1,348
lines including `states 242 82 81 81 1`. For `joint-index`, read
first, fifth and vote indices, preceding visit end, away, speed
decision, two warnings, full vote, six votes in `omit-order`, peers,
depth, descent, pitch and vote depth. `duration` adds the gap in
nanoseconds. An independent recount intersected the three sampling
intervals for each possible triple and checked all 361 added lines.

## What the pressure files contain

The [#332 plan](calf-stay-plan.md#input-exception-before-scoring)
reports missing pitch on 100b and 133b. I checked the [same file
hashes](calf-stay.sha256) on 2026-12-22. Both files contain `pitch`,
with 382,230 and 411,041 finite values respectively, each the same
length as pressure. This says nothing about orientation quality.
100a/b had only one clock link, below five. On 133b one of the
[three candidate openings](../theories/current/calf-stay.md) was
already shallow and two lacked follow-up. Neither file adds a
trial. To check the fields
separately, also put `sw16_133bprh13.mat` under `$D/S06/`:

```sh
python3 -I - "$D/S06" <<'PY'
import hashlib, sys
from pathlib import Path
import numpy as np
from scipy.io import loadmat, whosmat
hashes = {name: h for h, name in (s.split() for s in
          Path("experiments/calf-stay.sha256").read_text().splitlines())}
for name in ("sw15_100bprh10.mat", "sw16_133bprh13.mat"):
    path = Path(sys.argv[1]) / name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == hashes[name]
    assert "pitch" in {key for key, shape, kind in whosmat(path)}
    data = loadmat(path, variable_names=["pitch", "p", "fs"], squeeze_me=True)
    assert data["pitch"].shape == data["p"].shape
    print(name, data["fs"], np.isfinite(data["pitch"]).sum())
PY
```
