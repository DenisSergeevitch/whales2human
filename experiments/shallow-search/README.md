# T-509 · Search pace and leaving the surface

[Report](../../theories/current/shallow-search.md) · [First plan](https://github.com/Waland2/whales2human/blob/3d75778d0b25f7dbfadffc485f97b31cd3fbbc4f/experiments/shallow-search/plan.md)
· [Decisions](plan.md) · [Credits and terms](../../SOURCES.md#s509c-search-pace-and-surface-time)

## Replay from the repository root

Use a fresh directory outside the checkout. Tested with Python 3.12.16.
Allow about 1 GB for the inputs. [fetch.py](fetch.py) requires curl
with `--retry-all-errors`. It reads the hyperlink in the pinned supplement
as text and verifies [11 SHA-256 hashes](files.sha256). Alternatively
save `clall.txt` in `$D` and the ten original Mendeley v2 MAT files under
`$D/S06`. No analyst labels to enter.

```sh
D=../shallow-inputs
X=experiments/shallow-search
python3 -m venv "$D/env"
py="$D/env/bin/python"
"$py" -m pip install numpy==2.4.6 scipy==1.17.1
"$py" -I "$X/fetch.py" "$D"
"$py" -I "$X/test.py"
"$py" -I "$X/score.py" "$D" "$D/dev.csv"
"$py" -I "$X/score.py" "$D" "$D/april.csv" --april
"$py" -I "$X/influence.py" "$D" "$D/april.csv"
"$py" -I "$X/check.py" "$D" "$D/dev.csv" "$D/april.csv"
```

Use `env/Scripts/python.exe` on Windows. Expect 68 development decisions
(.196688 → .194972) and 66, 66 and 65 April decisions in offset order
0, −11.27 and +11.27 s. Keep the CSVs local. `second` is issue time on
B. The line numbers bracket A's window in the click file, header = 1.
`crossing_tick` is the first qualifying 10 Hz sample on B, zero for
no qualifying crossing. Negative `saving` means the cue made that forecast
worse. `prior_m` is B's depth change from −45 to −25 s.

[test.py](test.py) checks boundary cases, duplicate detection, withholding
dates and future information. [check.py](check.py) independently parses
decimal times and rebuilds each risk set, using indexed depth crossings
and direct distances. It checks all 265 rows including the two alternate
alignments against the CSVs to 1e−10, plus the grid signs, the influential
crossing and the count of April shifts. This verifies calculations on
the same observations.

## Which minutes qualified?

Use the [pairs and offsets](plan.md#freeze-before-scoring) from
[#429](https://github.com/DenisSergeevitch/whales2human/pull/429).
Both tags need ten minutes of prior data. Stop 30 s before the W02
release flags or the end of each file. Apply exclusions in order.

| Directed minute marks | Development | April, main offset |
| --- | ---: | ---: |
| In both records | 3,924 | 1,168 |
| B deeper than 10 m in the last 30 s | 3,069 | 775 |
| B pitched down or descending at issue | 197 | 169 |
| Same check 25 s earlier | 46 | 9 |
| A shallower than 30 m at cutoff | 448 | 107 |
| Fewer than eight regular gaps on A | 96 | 42 |
| Possible shared run or missing B follow-up | 0 | 0 |
| Retained | 68 | 66 |
| A marks / regular gaps retained | 2,361 / 2,273 | 1,979 / 1,897 |

The [scorer](score.py) checks for matching runs of five marks. Shorter
copies, missed clicks, echoes and wrong credits remain possible. The
click file's depth and pressure interpolated on the same tag differed
by at most 1.18 m in development. One April mark differed by over 2 m
(4.71 m on 091a, line 2,562,857). These products can share sensors.
They cannot validate the between-tag offset. Following
[#488](https://github.com/DenisSergeevitch/whales2human/pull/488),
shift that offset both ways. The April saving changes from .025806 to
.025174 and .024166. These are the same encounter. The five-second
buffer allows travel time but neither the range nor the arrival on B
is known. Processed sensor estimates and wearer labels are offline.

The planned exclusions check B's speed and tilt at two instants. They
can miss a turn in between. On average B had already risen 0.82 m
before fast windows versus 0.45 m before slower ones. Blocking training
dates with a known repeat wearer gave a saving of .002841 in development
and .024260 in April. In development 36 decisions improved and 32 worsened.
Counting the actual result alongside the 999 rotations gives an upper
tail of 78/1,000. The rotation test in development also recomputes the
expected fast share on each training fold.

## Where did adding pace make the forecast worse?

These are all 32 development losses and 25 April losses at the main
offset. Multiply the minute by 60 to look up `second` in the local table.
Fast raised the risk without a crossing. Slower lowered it before one.

| B | Fast, minutes on B | Slower, minutes on B |
| --- | --- | --- |
| 119b | 108, 355, 359, 418, 419, 422 | 109 |
| 061b | 272, 284, 285, 286 | 131, 132 |
| 061c, uncertain | 376, 377, 379, 382 | — |
| 078a | 318, 432, 433, 434, 488 | — |
| 078c | 291, 292 | 174, 232, 350, 461 |
| 090a | 419 | 162, 422 |
| 090b | 122 | — |
| 091a | 294, 296, 392 | 350, 351, 397, 398, 446, 447 |
| 091b | 52, 54, 57, 59, 64, 67, 69, 70, 71, 73, 74, 75 | 279, 280, 344, 467 |

## Was the tag still attached?

All seven decisions on 061c as recipient (22,560–22,920 s) followed its
last depth over 30 m at 22,434 s. Recorded depth between the first and
last decisions stayed between −1.19 and −1.00 m. No other development
recipient had forecasts past its last such depth. In the last 300 s
ending at that depth, 061c rose at 0.290 m/s with a pitch SD of 0.598°
and 14.85 net cycles of unwrapped heading. On the five tags where
[W02](../dive.py) already flags possible release, the same intervals
are entirely after the flags. They show rises of 0.232–0.258 m/s
and pitch SDs of 0.313–0.428°. This resemblance raises doubt about
attachment. The tag angles need not describe a whale.

[The audit](influence.py) reads the full traces only for that diagnostic.
Removing 061c as recipient gave a saving of −.001362. Also removing the
three 078c warnings gave −.005301. A separate post hoc screen removing
all 17 cases with ≤0.25 m depth range in B's prior 30 s gave −.008992.
A still animal could fail this screen too.

## Could a different multiplier work?

There are 15 neighbors per development decision, including after the
061c exclusion. History risk and expected fast share are p/17 and q/17
for integers p and q. For an odds multiplier R ≥ 1, set x = R^(−1/17).
The adjusted odds are p/(17−p) times x^(q−17) for fast and x^q otherwise.
At x = 0 use the limiting probabilities 1 and 0. At x = 1 both
forecasts equal the history estimate.

With binary outcomes each row's saving is monotone in x. On any interval
sum its rows' **larger endpoint savings**, with date weights, to bound
the best possible sum. [influence.py](influence.py) bisects [0, 1] with
exact fractions until every upper bound is within .000001 of an attained
value or lower. The full-sample maximum lies between .0020071 and .0020082.
The independent check scans log R from 0 to 200 in steps of .005. Each
loss has absolute slope ≤½, so the missed improvement is at most .00125.
Beyond 200 the probability differs from its limit by at most
16 exp(−200/17). Even this coarser bound excludes .005.
