# T-523 · Does an unusually long buzz predict a longer pursuit on the other tag?

**Inconclusive.** Only one of three Norwegian deployments had the required
three long and three ordinary cues. On that date the extra second made
two of three adjusted forecasts worse. All three were for the same wearer.

[Plan 2b0a97ec](../../experiments/buzz-surprise.md) and
[scorer](../../experiments/buzz_surprise.py) preceded scoring.
@Oyshoboy with Codex. Exploratory reuse of [T-123](duration.md).
A short buzz by absolute standards can be unusually long for its caller.
Here A exceeds or equals 150% of its preceding three-buzz median.
We predict one extra second for B relative to the change expected from
similar histories on the other two deployments. This differs from pulling
B toward A's raw duration. [T-246](../current/buzz-ends.md) instead
examined buzzes already underway together.

## Results

Mean absolute error in seconds. Each row holds out the entire deployment
including overnight continuation and every tag. Gain is history minus cue.

| Deployment start | Long / scored | Cue | History | Own median | Rotated | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005-07-18 | 3/21 | 3.500 | 3.452 | 3.624 | 3.484 | −.048 |
| 2017-07-01 | 1/10 | 3.630 | 3.530 | 3.780 | 3.482 | −.100 |
| 2017-07-05 | 1/6 | 19.317 | 19.483 | 19.617 | 19.517 | +.167 |

Mean deployment gain +.006 s. Dropping the largest test group gives
+.033 s, dropping July 1 gives +.060 s and dropping July 5 gives
−.074 s (fixed folds). Three clusters give little precision. No pooled
trial inference. Only July 5 cleared the .05 s margin over all three
comparators, with just one long cue. The frozen minimum was two supported
dates, so even the loss in 2005 cannot retire the general prediction.

All five changes below are absolute errors before and after adding one
second. The other 32 forecasts stayed fixed. There were 37 distinct A
and 37 distinct B marks, nine in both roles. History windows overlap.

| A → B within deployment | History → cue (s) |
| --- | --- |
| 199b_36 → 199a_64 | 1.7 → 2.7 |
| 199b_57 → 199a_102 | 3.0 → 4.0 |
| 199c_166 → 199a_84 | 3.8 → 2.8 |
| 182a_44 → 182b_35 | 2.7 → 3.7 |
| 186b_142 → 186a_97 | 21.0 → 20.0 |

For 182b_35, B lasted 10.7 s against 13.4 predicted before adding
the second. Even the large July 5 miss of 35.1 s at 186a_112 had
an ordinary cue, so it affected both errors equally.

## Denominators and timing

Sequential exclusions from [Isojunno and Miller's S101B](../../SOURCES.md#s101b-buzz-tables)
audited btab. Late means ending beyond shared coverage. History requires
three earlier starts inside it. Spacing requires positive gaps ≤900 s,
the final gap ≥10 s. All surviving B histories had prior motion.
The last four exclusions apply only to testing.

| Day | Starts | Late | History | Spacing | B pool | No intervening start | Competing | Lead outside 30–300 s | Missing A history or spacing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 | 586 | 23 | 93 | 95 | 375 | 285 | 2 | 56 | 11 |
| 182 | 230 | 63 | 7 | 78 | 82 | 60 | 0 | 5 | 7 |
| 186 | 466 | 29 | 40 | 118 | 279 | 238 | 0 | 29 | 6 |

At B's marked onset use only prior features, conditioning evaluation on
complete follow-up. No inference of silence or prediction that B starts.
The [plan](../../experiments/buzz-surprise.md) specifies the 15-neighbor
model. Log gaps are in seconds, ties break by row ID. Rotate flags
through scored events per directed pair, averaging all other positions
for each target. One singleton stays fixed. This offline control preserves
cue frequency and cyclic order but can move cues across prey conditions.

Use [T-246 clocks](../../experiments/buzz_ends.py) from
[S95T](../../SOURCES.md#s95t-norway-deployment-clocks),
[S101T](../../SOURCES.md#s101t-paired-tag-times) and
[S148M](../../SOURCES.md#s148m-norwegian-minute-records).
Recording offsets from printed attachment times are −7200 s throughout
199 and −282, 0, 0, +5 s for 182a/b and 186a/b. Millisecond rounding
does not establish synchronization. Moving each donor stream alone
±5 s kept long counts and gain signs on every date. Separately allowing
60 s for retrospective endpoint recognition and travel gave cue versus
history of 5.688 vs 5.688 (2/8 long), 3.186 vs 3.043 (1/7) and
18.480 vs 18.680 (1/5). No supported dates remained.

We rely on author wearer assignments. The latest other start must
follow B's last end. Tied latest starts and additional still active
competitors are excluded. Neither annotations nor lead buffers verify
direct paths, exclude echoes or establish reception. B could already
be pursuing prey. Previous depth and velocity only approximate current
state, and common prey or experimental exposure could drive both.
Use untouched synchronized pairs with measured arrivals, continuous
pre-onset motion and depth, blinded endpoints and more long cues across
recipients before testing again.

[Replay](../../experiments/README.md#buzz-surprise). Codex separately
read the source with decimal times, sliding four-row windows and a scan
of intervening marks, rebuilding neighbor ranks and errors. Exact decimal
comparison first exposed sub-millisecond source representation differences.
All 37 assignments, flags, forecasts and adjusted errors agreed at five
decimal places. This checks arithmetic on the same data. No retuning.
