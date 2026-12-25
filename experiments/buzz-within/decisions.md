# T-547 · Decision record

- [Plan](https://github.com/Waland2/whales2human/commit/2f43266ce77bdea6755e3129bac186da3a7b8049)
  followed by [draft #547](https://github.com/DenisSergeevitch/whales2human/pull/547).
  For the exact audit reuse the merged T-368 reader and forward eligibility.
  In each cell rotate by a uniform offset including zero, restarting the
  generator for each group. Count ties. Apply the half criterion to the
  original denominator. Use one run per B and start index, even across
  several A tags.
- Before development, fix the absolute depth gap as the difference between
  B's current and A's cue-start depth in magnitude. Include A's completed
  cue-minute strokes in context. Weight training centering and scaling as
  in the likelihood. Leave one whole group out for development scores.
  Fit the older control separately at a 90 s guard and compare gains on
  common keys. A synthetic test recovered zero within-run products for
  two constant runs with a perfect pooled association. Replacing later
  sensor values left the selected example's features unchanged.

## Development and freeze

[Implementation](https://github.com/Waland2/whales2human/commit/09108b7371f5012dce9b5e5dfe68c2687c94350b)
on S148M. Each test group excluded from its own fits. Loss is in nats.
The 199 forecasts share 1,607 B minutes, weighted once each for loss.

| Group | Pairs for audit | Total / within contribution (points) | Forecasts | B alone | Context | With cue |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 | 4467 | +1.143 / +1.191 | 2875 | .381827 | .390707 | .389311 |
| 182 | 559 | −.745 / +.411 | 408 | .492541 | .488887 | .485207 |
| 186 | 536 | −.601 / +1.499 | 425 | .411920 | .409351 | .408876 |

The update beat context on all three but lost to B alone on 199.
The older cue gave the greater gain on common rows on 186. Keep the
rule, comparisons, thresholds and script unchanged for 2019. Two
interpretation checks before opening S160W, with no added pass criteria:

1. Compare the surviving fraction with the fraction of the denominator
   retained. Subdivision can remove usable variation even at a constant
   risk difference.
2. Check the slope of the saving at zero update on 241 and over the
   four groups equally. A nonpositive slope would rule out any positive
   multiple of the same update under log loss. A positive slope would
   leave smaller adjustments possible.

## First 2019 score and follow-up

[Freeze](https://github.com/Waland2/whales2human/commit/7babedf0fad87efe4504cb945afad1df58a5b39c)
before obtaining S160W. **Inconclusive on controls.** On 241 the within
component was +4.730 of +9.211 points, rotation tail .003, but −.363
points in five-minute blocks. Loss .540578 (B), .553358 (context),
.545818 (cue). Across four groups .474051, .480553, .478967. Two gains
over context and four losses to B. No retuning or new confirmation.

Post hoc questions prompted by these scores, on these same rows:

- Is the half criterion fragile? Recompute both terms omitting one B
  run at a time on 241. Can the block result come from the chosen
  boundary or a change of sample? Show all five origins and compare on
  exactly the rows mixed inside the original five-minute blocks.
- Did a poor choice of update strength cause the losses to B? Bound
  the best possible log loss for any nonnegative coefficient on X−q
  with context fixed, allowing hindsight separately per group. Also
  give the fixed update directly to B's model as a sensitivity check.
  Neither variant replaces the planned forecast.

The independent recount matched 11,795 pairs and 6,582 + 6,571
forecasts. On 241, 11 of 83 run deletions lost the half criterion.
All four hindsight minima still lost to B alone. But adding the fixed
residual directly to B improved mean loss (.474051 to .472404), with
gains on 241 and 259. To challenge that post hoc observation, keep B's
predictions fixed and average the log loss over all cyclic rotations
of the **whole** residual within B run, direction and five-minute
block. Keep identity and singleton blocks. Show all five offsets and
the same comparison for whole runs. This is a timing diagnostic with
future information, never a usable forecast or a new pass criterion.

Mean B-plus-residual loss .472404 vs .475060 rotating within runs and
.474535–.475832 inside five-minute blocks. These rotations move both
X and q. As a final attribution check hold q fixed and move only X
in the same blocks. This deliberately breaks links between X and its
own history. Also split the planned 2019 scores by whether both tags
are still in their first uninterrupted baseline, as in T-368. This
screens possible exposure carryover. No further fitting.
With q fixed, moving X gave .476493 within runs and .473655–.474985
within blocks. The planned forecast still lost to B on all four
initial subsets. On 241 the losses were .435159 vs .428375 initially
and .580343 vs .575584 later. On 244a/245a they were .442128 vs
.430677 initially and .486883 vs .479502 later. The other two pairs
contributed only initial rows. The first baseline is evaluated at A's
cue minute and B's target minute. A contiguous mask is an imperfect
proxy for exposure history.

Final denominator audit (descriptive, after scoring). Separate the
two depth bands on 241 to check whether shallow stretches contributed
any of the excess. Zero of 661 shallow target minutes had a start.
All 546 starts and both numerators came from the deeper band.
