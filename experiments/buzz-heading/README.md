# T-3943 · Replay the next-heading forecast

[@dshvedov · #3943](https://github.com/DenisSergeevitch/whales2human/pull/3943)
· [Result](../../theories/failed/buzz-heading.md)
· [Original plan](https://github.com/dshvedov/whales2human/blob/08cde8a7d1afbb402b49ac0fac9950a7112466f8/experiments/buzz-heading/plan.md)
· [Plot procedure](plot.md) · [Checks after scoring](audit.md)

## Run from the repository root

Use an empty directory outside the checkout for the two files and
the local case table. Python 3.12.3, NumPy 2.5.5 and PyMuPDF 2.3
were used. The program checks each file against the SHA-256 digest
in the plan before reading its measurements. It reads fixed primitive vectors
directly from the compressed archive and vector paths from two
panels. No R objects are executed or manual clicks needed.

```sh
DATA=$(mktemp -d)
curl -fL 'https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1' -o "$DATA/experiment_clean.RData"
curl -fL 'https://www.ffi.no/en/documents/FFI%2021_00688%20Appendix%20B%20%281%29-copy.pdf' -o "$DATA/appendix-b.pdf"
python3 -m venv "$DATA/env"
"$DATA/env/bin/python" -m pip install numpy==2.5.5 PyMuPDF==2.3
export OPENBLAS_NUM_THREADS=1
"$DATA/env/bin/python" -I experiments/buzz-heading/score.py "$DATA" --rows "$DATA/cases.csv"
"$DATA/env/bin/python" -I experiments/buzz-heading/checks.py "$DATA"
```

[score.py](score.py) prints the counts, losses and checks below.
Expect `retire the fixed forecast` before the extra checks.
Omit `--rows` on rerun or choose a new file. The 231 issued forecasts
include the one lost target. Each row gives the ordered tags, t in
Unix milliseconds, class, answer and six predictions in degrees,
coverage status, angle gate, one-based event rows in S2648R, age of
the latest selected end, prior motion and loss saved. Wrap to
[−180°,180°) when subtracting angles. Keep this table private.

[checks.py](checks.py) changes every unfinished and later row, removes
later buzz ends and inserts a buzz starting at t. All 12,227 main
and 538 plot decisions, including abstentions, stay the same. Changing
the answers in one group leaves that group's forecasts unchanged.
A complex least-squares fit with extra penalty rows checks both
regressions. This command also reproduces [@abarsegov’s direct
step from B’s last heading](audit.md#rechecking-the-strongest-baseline)
on the main groups. Expect `T-3943 checks passed`.

## What was observed

* [S2648R v1](https://github.com/DenisSergeevitch/whales2human/blob/e3b365dfd31a627fd7980f45ad21795a03481ebf/SOURCES.md#s2648r-norwegian-sound-intervals),
  Alec Burslem, Patrick Miller and Saana Isojunno, OSF, 2025,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Credit Teloni and the 2005 field and click team and the 2017
  and 2019 3S field and acoustic teams for the observations. Credit
  the depositors for the tables. [read_tags.py](read_tags.py)
  follows [#2648](https://github.com/DenisSergeevitch/whales2human/pull/2648)
  and [#3375](https://github.com/DenisSergeevitch/whales2human/pull/3375)
  for the XDR layout and deployment key. From 37,301 minutes and
  53,567 events we use 13,484 minutes for 14 deployment IDs and
  4,209 BUZZ marks across 15 IDs. Use all focal repeats, including ends
  of buzzes with a preceding buzz. A listed end gives no exact last
  click and an audit flag cannot rule out a missed signal.
* [S95T](../../SOURCES.md#s95t-norway-deployment-clocks) Table 1 and
  [S101T](../../SOURCES.md#s101t-paired-tag-times) Tables 3.7–8
  identify the 2005 and 2017 deployments. Use the
  [archive clocks](https://github.com/DenisSergeevitch/whales2human/blob/e3b365dfd31a627fd7980f45ad21795a03481ebf/tools/known-faults.csv) throughout.
  All scored 2017 minutes fall inside the reported wearing intervals.
  The same device number, 303, recurs on 182a and 186a.
  The three compass series in 2005 lack a sighting check.
* [S164F](../../SOURCES.md#s164f-double-deployments) Tables 3.4 and 3.8
  give the 2019 experiment and attachment times. The 241 pair were
  different animals, diving together, both tagged before the plotted
  interval. On 255, b shares an animal with a. We pair b with c,
  separately tagged with identity uncertain. The 259a tag was off
  before exposure. All its scored times precede its reported release
  at 15:30. See [field ambiguities and refits](audit.md#checking-the-wearing-intervals).
* [S300F](../../SOURCES.md#s300f-norwegian-depth-plots), Kvadsheim
  et al., FFI 2021, section 2.5 and Appendix B. Use the grey heading
  trace. The centred turning angle includes future motion. The legend
  allows sounds from neighbours. Field reports and plots are linked
  only. No separate redistribution right assumed. Report digests
  matched the ledger.

The [plan](plan.md#what-goes-together) lists dates and overlapping
exports. [#401](https://github.com/DenisSergeevitch/whales2human/pull/401)
describes the separation problem. A 15 s margin could be shorter
than the travel time. We cannot inspect competing acoustic paths,
verify direct arrivals or exclude a shared source. Both the annotations
and sensor calibration can use later observations. This is a retrospective
forecast using completed rows, with no claim of real-time detection.

## Which minutes qualified

[forecast.py](forecast.py) assigns the first applicable reason. It
checks the group's completed session and sonar rows in tag order,
then the A grid and B and A histories. Simultaneous evidence of the
same event means both start and end within 1 s on B by t.

| Flow | Main | 241 |
| --- | ---: | ---: |
| B minute ends considered | 12,227 | 538 |
| Out of Baseline / sonar | 4,113 / 1,829 | 0 / 0 |
| No timely A row | 2,421 | 2 |
| Short B / A history | 19 / 5 | 6 / 0 |
| Too shallow B / A | 1,414 / 641 | 372 / 14 |
| Too steep B / A | 783 / 329 | 49 / 27 |
| Both / neither A windows marked | 243 / 223 | 8 / 34 |
| Possible shared marks | 2 | 0 |
| Issued recent / older | 116 / 89 | 13 / 13 |
| Missing follow-up recent / older | 0 / 1 | 0 / 0 |
| **Graded** | **204** | **26** |

All other exclusion counts were zero. The lost older issue was
186a → 186b, 6 July 2017 at 04:11:58.2 UTC, at the end of Baseline.
Both shared-mark vetoes were on 259a → 259b. In the main sample
the last selected ends were 28–125 s old for recent and 211–304 s
for older, rounded to the nearest second.

## Which minute matters

Group means of 1 − cos(error), then equal weight across groups.
Positive gain means lower loss than Context. Straight holds B's
heading, Own uses B's history alone. Always takes the step for
either window when the angle allows it.

| Forecast | Loss | Mean absolute error |
| --- | ---: | ---: |
| Straight | .327760 | 39.11° |
| Own | .350135 | 41.00° |
| Context | .364931 | 42.64° |
| Recent | .371323 | 43.68° |
| Older | .360058 | 42.12° |
| Always | .366450 | 43.16° |

The main sample contains 248 uses of 215 distinct event rows. A
single end can supply both a recent and an older forecast. Of 87
actual recent updates, 37 improved the forecast. Of 65 older ones,
32 improved it. Pooled gains per update were −.01054 and −.00225,
or −.01460 and +.01529 retaining the original group weights and
dividing by the weight updated. These denominators explain why
Older improves the group mean while losing on pooled updates.

| A → B | Recent / all | Distinct ends / reused in both | Context | Recent | Older |
| --- | ---: | ---: | ---: | ---: | ---: |
| 182a → b | 11 / 23 | 24 / 6 | .30972 | .33877 | .31280 |
| 182b → a | 13 / 21 | 16 / 5 | .51425 | .51943 | .52993 |
| 186a → b | 6 / 14 | 14 / 9 | .19100 | .19258 | .18868 |
| 186b → a | 4 / 6 | 11 / 0 | .01758 | .04089 | .01758 |
| 199a → b | 11 / 17 | 16 / 4 | .30896 | .31775 | .30679 |
| 199b → c | 4 / 7 | 7 / 0 | .52764 | .56620 | .48916 |
| 199c → a | 1 / 2 | 3 / 0 | .08402 | .13631 | .08402 |
| 244a → 245a | 14 / 21 | 25 / 3 | .24111 | .25208 | .22515 |
| 245a → 244a | 9 / 22 | 21 / 2 | .28885 | .28469 | .27611 |
| 255b → c | 5 / 8 | 9 / 0 | .43902 | .43317 | .41020 |
| 255c → b | 1 / 1 | 1 / 0 | 1.93018 | 1.97979 | 1.93018 |
| 259a → b | 19 / 32 | 37 / 1 | .30342 | .31846 | .32056 |
| 259b → a | 18 / 30 | 31 / 3 | .54950 | .51055 | .56225 |
| Separate 241a → b | 6 / 13 | 8 / 5 | .32134 | .31771 | .32160 |
| Separate 241b → a | 7 / 13 | 10 / 3 | .29875 | .28372 | .29711 |

For 22 pairs across five groups the same single end filled the
positive window twice, 180 s apart. The recent step helped more
in 9, tied in 5 and helped less in 8. Mean gains by group were
−.01640 now and −.00362 later. On 241 the corresponding eight
pairs gave +.01816 and +.01907. Reusing the same mark cannot
supply an independent encounter.

Local rotations kept the fitted forecasts, pitch, depth, timing
and step geometry fixed. Among 65 runs, 38 had multiple rows.
The 33 with mixed labels covered 163 positions, including 119
inside the gate and 62 actual recent updates. Median rotated gain
was −.004085 against −.006392 observed. The count 789/999 includes
ties. These runs need not be exchangeable.

## Stress tests

First three rows keep the original fits. Later rows rebuild and
refit. No threshold was tuned. See the [audit](audit.md) for
earlier turns, group influence and the ceiling calculation.

| Change | Recent / all | Context | Recent | Gain |
| --- | ---: | ---: | ---: | ---: |
| Target pitch within 60° | 100 / 185 | .34890 | .35470 | −1.66% |
| Only one A end in five minutes | 25 / 40 | .33789 | .34510 | −2.13% |
| No completed B buzz overlapping a selected buzz | 90 / 161 | .29298 | .30435 | −3.88% |
| Move A −15 s | 120 / 205 | .35435 | .35734 | −0.84% |
| Move A +15 s | 115 / 208 | .39639 | .40059 | −1.06% |
| Adjust north on 182 | 116 / 204 | .36494 | .37133 | −1.75% |
| Move 259a −150 s | 119 / 210 | .34458 | .35351 | −2.59% |
| Move 259a +150 s | 113 / 199 | .35883 | .36800 | −2.55% |
| Elapsed time as in [#3404](https://github.com/DenisSergeevitch/whales2human/pull/3404) | 115 / 202 | .36921 | .37424 | −1.36% |

For the overlap check, count positive time overlap with B ends
known by t. There were 41 distinct B marks contributing 47 overlaps
across 26 recent and 17 older cases. For the 87 actual recent adjustments, 41 last turns
were already toward the forecast step. On the two full B minutes
before the selected A buzzes, 32 turned that way.

With A moved −15 s, 21 keys disappeared, 22 entered and 6 surviving
keys changed class. With +15 s those counts were 46, 50 and 13.
Using the first native datetime minus sfromtot plus event sfromtot
in place of GMTtime moved starts by at most 41 ms. Two grades on
259b → a disappeared. Movement while a mark was in progress and
clock errors remain possible.

## The separate plot check

On 241a all 269 full minutes matched. Absolute heading errors had
median 0.66° and 90th percentile 1.96°. Median absolute pitch and
depth errors were 0.19° and 0.010 m. Neither page missed a trace.
The plot gate passed. No native heading or audit field exists for
241b in this frame. We use the published panel as coverage.

Moving just the b vertices by −3 and +3 s gave 26 and 24 grades
and gains of 2.74% and 2.78%. Drawing both headings gave 3.01%
on 26 grades. Only the cosine loss improved over Context on the
original reading. Mean absolute error rose from 37.86° to 38.00°.
Straight missed by 36.30°.

## Verification

Codex wrote the plan and replay. A second agent read the native
vectors separately and used complex least squares. All 204 main
keys, classes and six predictions agreed within 1e−9 degrees.
The same comparison passed for both A shifts, both 259a shifts,
the 182 correction, elapsed time and the no-2005 fit. A third
agent reconstructed all 538 plot minutes independently. The 26
selected keys, classes and targets agreed, also the 26 and 24
in the clock checks. These are independent calculations on the
same observations. The checks script repeats the regression and
timing tests. Manual work was reading the field reports, choosing
the plot axes and matching the panels to deployments.
