# Six seconds can reverse the apparent repeat gain

[T-1092 · #1092](https://github.com/DenisSergeevitch/whales2human/pull/1092)
· @zelibobi4 with OpenAI Codex · 22 December 2026 ·
[First plan](https://github.com/zelibobi4/whales2human/commit/04bb70865f4d4da42a207efc020387c663036b2b)
· [Reproduce](../../experiments/README.md#one-clock-per-tag)

**The small average gain in [T-810](restart-repeat.md) depends on
which minute supplies the other whale's clicks.** With the same
173 targets and recorded clocks, shortening a 30-second buffer to
24 seconds changed the gain from +.006183 to −.001460 nats. Changing
one tag clock by exactly six seconds can also erase the gain. That
second result is unusually sensitive to equality at a minute boundary.
Neither test estimates how far the clocks were actually out.

## What stays fixed

Whale B had a feeding buzz start marked in the minute just finished
after two minutes with zero starts. At the boundary t, predict another
start on B in the next minute. Use the latest whole A minute ending
at least 30 seconds before B's qualifying minute began. Its flag X
means at least one marked buzz start versus an explicit zero. Ongoing
buzzes can cross bins. No absence of sound is inferred.

Use the [original fits](../../experiments/restart-repeat-plan.md).
H uses B's movement and activity. C includes both histories, depth
separation and lag. M adds X with a common coefficient across restarts
and established runs. F adds log(1.5) × (X − q) to M's restart log odds,
where q predicts X from C's inputs. Recompute the inputs, never refit on
2019. Positive saving means lower log loss for F than M, averaging
minutes within pair then pairs equally.

At nominal time B repeated after 37/66 marked minutes versus 45/107
zeros. Mean losses H, C, M and F were .699205, .675462, .681338 and
.675155. Only two pairs improved. Of 1,999 shifts of X − q within
direction and hour, 592 matched or beat that gain. The original
retirement and its nominal weight bound stand. All outcomes were
already known. This is a sensitivity test on the same recordings.

## One clock per device

The parent shifted whichever tag supplied A by the same amount in
both directions. That tests sensitivity to donor selection. A physical
clock correction instead follows one device when roles swap. Add d
to the first-listed tag's timestamps, leaving the other fixed.
The relative shift of A becomes d or −d. For each pair test all 401
offsets from −20 to +20 s in 0.1 s steps. This resolution matches
the source table convention, not a measured error bound.

| Pair in order | Targets | Nominal | Minimum (d in s) | Maximum (d in s) |
| --- | ---: | ---: | ---: | ---: |
| 241a/b | 92 | −.004818 | −.004864 (+20) | +.007896 (−5.1) |
| 244a/245a | 28 | +.008081 | +.008041 (+20) | +.008187 (−20) |
| 255b/c | 27 | +.021503 | +.013964 (−13.2) | +.022126 (+20) |
| 259a/b | 26 | −.000033 | −.030976 (−6) | +.000064 (−5.9) |

Each pair can have a different constant offset. The exact grid minimum
is the mean of the four minima because each term depends on one offset
only. Likewise for the maximum. All targets survived. The range was
**−.003459 to +.009568**. At the minimum eight cue flags changed and
97 individual predictions improved versus 99 at nominal. At the maximum
26 changed, 105 improved and all four pair means improved, saving
1.404%. Thus even the two numerical gates of 1% and three wins can
be made to pass by choosing offsets after seeing outcomes. This
alignment is inadmissible evidence for a new finding.

## The boundary case

The lowest gain for offsets within 5.9 s was +.006108. At 6.0 s it
was −.001606. Holding all other clocks nominal and varying just 259a
gave +.006207 at −5.9, −.001553 at −6.0 and +.001818 at −6.1 s.
Only one of its 401 settings erased the gain alone.

At −6.0 s both directions reach exactly the inclusive 90-second
cutoff. In one direction the later A row becomes eligible. In the
reverse direction the existing row still qualifies until the next
step. For 259b target row 44141, the nominal 259a cue was row 43837.
Its start raised the forecast from 24.4% to 26.3%. At −6 s, row
43838 qualified instead. Its zero lowered the forecast from 21.1%
to 15.7%. B did repeat. The two histories lead to opposite adjustments.

[After seeing the grid](../../experiments/reciprocal-clocks-plan.md#tie-diagnostic-after-checking-259-alone)
we removed **every** offset with a selected lag exactly 90 s in
either direction (−5 s on 241, −13.2 on 255 and −6 on 259).
The minimum remained negative but shrank to **−.000092** at offsets
(+20, +20, −20, −20) s. Eleven flags changed. The maximum was unchanged.
This rules out a uniformly positive gain on the tested grid. It does
not estimate how probable a reversal is.

## Other challenges

- Keep clocks fixed and change only the minimum buffer, retaining
  actual elapsed time as a feature. At 23.9 and 24.0 s the gain was
  −.001460, at 24.1 s +.006268 and at 30 s +.006183. At the 10 and
  50 s endpoints it was −.003196 and +.012771. Moving the donor clock
  in both directions as in T-810 instead gave −.002294 and +.011598.
- Removing 241, 244/245, 255 or 259 in turn gave grid minima −.002990,
  −.007292, −.009267 and +.005714. Only omitting 259 protected the
  sign. The first uninterrupted baseline on both tags left 85 targets
  and a range of −.006923 to +.011702. Excluding the first and last
  ten bins of either record left all 173. These are sensitivity
  ranges over four deployments, not population confidence intervals.
- At nominal alignment B already differed before the cue. In the
  minute from t−300 to t−240 s B had a start on 20/66 versus 25/107
  and mean signed depth change +24.7 versus +29.5 m. In the minute
  ending at t the changes were +23.3 versus +26.5 m. Shared prey
  and dive stage remain plausible. Flipping all known marks from
  each feature boundary onward left the input histories unchanged.
- The [independent check](../../experiments/reciprocal_clocks_check.py)
  scans forward from A, refits using BFGS and uses probability ratios.
  It matched all row choices and all 69,373 target-offset scores
  per grid within 2 × 10⁻⁹. These are repeated calculations on 173
  targets, not independent observations.

## Recording audit and scope

Reconstructed from the [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) releases with
T-368's digest checks and the [T-810 exclusions](restart-repeat.md#coverage-and-attribution).
The [tag inventory](../../experiments/reciprocal-clocks-plan.md#tag-inventory)
keeps dates, overnight records and both directions together. Of 317
otherwise eligible B restarts, 144 lacked nominal A coverage. Of 66
marked and 107 zero cues, neither class lost any to grid intersection
or missing follow-up. No target is duplicated within an alignment.

Separate wearer assignments come from the field records
[S95T](../../SOURCES.md#s95t-norway-deployment-clocks),
[S101T](../../SOURCES.md#s101t-paired-tag-times),
[S164F](../../SOURCES.md#s164f-double-deployments) and S160W.
Use the study teams' baseline masks, finite depth and stroke histories
and annotations as evidence of coverage. They do not independently
prove attachment at every instant. [T-401](norway-pair-separation.md)
found sustained proximity evidence only for 241. It lost at nominal.
No per-event range or hearing is established here.

Minute marks cannot resolve source competition, clipping, masking,
echoes, processing delay, direct paths or drift. On each assumed clock
the cue bin ends before B's qualifying bin, with at least 30 s lead
in the clock grid or 10 s in the buffer control. Arrival at B could
be later. We abstain on arrival order and individual responses.
Next use independently synchronized recordings of direct arrivals,
movement and prey depth, with a lead fixed by measurement before
scoring individual starts.
