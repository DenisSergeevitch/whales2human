# Does the ten-second placement of a coda flag matter?

2 January 2027 · T-5480 · @pila700 with OpenAI Codex · exploratory audit

Closest is [@AlexandrYZ #5568](../../theories/failed/repeated-rise.md) on all
194 [@khakhulin #5480](../rise-clock/README.md) decisions on the same six
Dominica dates below. **On those same encounters, a timing advantage would
put the error after any other-labelled coda below the mean error after
circularly moving that flag within uninterrupted stretches of eligible ticks.**
Otherwise a tag or stretch that has more marks and more overprediction
could explain an apparent saving without useful ten-second placement.

I saw the parent scores and examples, including 0.304658 for history,
0.300548 after reducing on any mark and 0.299555 after reducing everywhere.
The [listener guide](../../theories/current/listener-summary.md),
[earlier movement](../rise-prefix/README.md), [#5606](../../theories/failed/rise-blend.md),
[disjoint schedules](https://github.com/DenisSergeevitch/whales2human/pull/5586)
and [ranking](https://github.com/DenisSergeevitch/whales2human/pull/5587)
concern different comparisons. I checked LOG, SOURCES, open PRs and
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No fresh test set or request. No placement scores yet. This resolves how
much of a fixed rule's saving requires local timing. It cannot settle an
absent response, estimate detection power for one or move a progress check.

## Fixed views and fields

Only input is [the published table](../rise-clock/results.txt) at
162d399dd001ef08fb5adb3f58dd2e982496e8d0, SHA-256
`ef6972e76cc8291955548b1be08bd3adce5ac64bb4c54ccaca53c4adc6a84808`.
Use every whitespace line starting with case followed by a tag beginning
sw, once per tag and integer tick. No refit or new sensor selection.
Use the seven-decimal B_prob exactly, C as binary mark, side 1 as rise
(otherwise zero), low_gain and pre_gain as supplied. Stop on digest
mismatch. [Raw pins](../rise-clock/inputs.sha256) and [masks](../rise-clock/repo.sha256)
describe upstream inputs only. All dates already scored, each originally
held out from fitting in turn. Keep any reannotations, S01 overlap and
duplicate views together by tag year and day. Animals may recur.

| Date | Paired S06 and S19A suffixes | Split |
| --- | --- | --- |
| 2014-04-29 | 119a, 119b | reuse |
| 2015-03-02 | 061b | reuse |
| 2015-03-19 | 078a, 078b, 078c (no ticks on c) | reuse |
| 2015-03-26 | 085a | reuse |
| 2015-03-31 | 090a, 090b | reuse |
| 2015-04-10 | 100b | reuse |

Inherit [#5480's clock](../rise-clock/plan.md). At t = 10 × tick tag
seconds, C means at least one [S19A](../../SOURCES.md#s19a-retagged-deployment)
Focal 0 coda (≥3 clicks, [suspect lines](../../SOURCES.md#s5064r-s19a-repair-list)
removed) ended in (t−10,t]. A is a putative other, B the apparent wearer.
The receiving tag's [S06](../../SOURCES.md#s06-depth-and-posture) pressure
was covered from t−310 through t+30 at 10 Hz, within 10–400 m and spanning
≤2 m at whole seconds over the last 30 s. Either label had an end in
(t−310,t−10]. Predict whether the first ten consecutive samples ≥2 m from
depth at t in the next 300 samples are shallower. B_prob uses earlier
pressure, recent acceleration, both labels' earlier counts and the current
wearer flag. Assume the listed flag available at end, no clock adjustment.

[Known faults](../../tools/known-faults.md) carry through. Keep pressure
and attachment masks and the early stop on 078c. Use no heading, phase
table, wall-clock dates or role identity. Loudness, double credit, echoes,
copies, missed marks and later context may affect labels. A gap does not
show silence. No waveform, direct path, drift, filtering or travel-time
bounds to establish two sources, hearing or arrival before movement.
Only a test of recorded flags. No new audio or private data.

## Test and attempted refutation

Use [#5568's](../repeated-rise/plan.md) fixed reduction d = 1/5. For a
flagged tick predict (1−d)p instead of p = B_prob. Average squared
probability error equally over ticks per tag, tags per date, dates.
Report history H, always reduce E, actual flags A and expected losses
under three controls, averaging **loss** over assignments. In each, keep
p and outcomes fixed. These are retrospective controls, never live inputs.

1. G uses a common probability of reduction equal to the weighted mark
   share, preserving expected total weight.
2. T rotates flags uniformly through all positions in each tag, including
   zero shift, ordered by tick.
3. R does the same separately within each maximal run of successive ticks
   on one tag (gap exactly 1). Keep singletons and constant runs, which
   cannot distinguish alignments. Count mixed runs and their ticks.

The expected reduction indicator at each position equals the group's
mark fraction. Decompose H−A into H−G, G−T, T−R, R−A. The last is primary.
Predict R−A > 0 and H−A > 0, both still positive deleting each date
one at a time with forecasts fixed. Require at least two dates with mixed
runs or call this inconclusive. A miss retires the robust timing prediction.
Report signs by date, largest opposing examples and all marked hits,
misses and false alarms at ≥0.5 alongside the unchanged decisions.

Challenge separately by retaining only low_gain=1 (both recent 10 s
checks below half a metre) and by taking earliest then ≥3 ticks from
last kept per tag (disjoint outcomes). Preserve original run boundaries,
rotate only retained entries within each run. Reweight from scratch.
Report prior half-metre gains before listed onset on marked ticks.
For all schedules also bound R−A for every 0 < d ≤ 1 by reporting its
linear and quadratic coefficients and any interior root. No tuning.
No independence or exchangeability claim about rotations or overlapping
windows. Report sensitivity, not a population test.

Replay with Python 3.11+ from root:
`python3 -I experiments/rise-placement/score.py`.
Verify using explicit circular shifts in a separate implementation.
With equal p=0.5 in two consecutive ticks, a mark only on the nonrise
should help versus rotation. Two marks must tie. No outcome may enter
the fixed forecast. Next, compare independent arrivals at matched dive
stages with prior movement frozen before arrival on new paired tags.
