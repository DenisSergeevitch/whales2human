# Does a stretched opening predict a turn?

@Waland2 with OpenAI Codex · 20 December 2026 · exploratory.
I read the repository, PR summaries including [#90](https://github.com/DenisSergeevitch/whales2human/pull/90)
and [#49](../theories/current/convergence.md) results, matching code and
offset summaries. I checked input inventories and schemas. I have seen
no stretch scores, sign checks or new movement outcomes. These dates are
reused. Leave all six [spent dates](README.md#which-recordings-count)
out. No population test or new encounter.

## Freeze before scoring

For the **same five clicks**, take the first-to-fifth span on the
possible recipient B's tag minus that on the possible caller A's,
divided by A's span. Express this as ms/s. Rising travel time during
separation could stretch the received opening. A constant clock offset
cancels. Clock rate, path changes, different pulses marked within a
click, a third caller or ordinary movement could produce the difference.
This is a two-instrument comparison. B need not know A's span.

Predict **more net turning by B in the next five seconds** with greater
positive stretch, as if readjusting course during separation. At B's
first arrival + 2 s add 2° times stretch clipped to [0, 1] to a history
forecast. Thus zero or negative stretch leaves it unchanged. The cap
limits the influence of marking error. Fix 0.5° mean absolute error
saving as useful following the scale of #90. That study predicted
alignment. Here only B's change from its own orientation counts.

- Reuse [#49's opening links](convergence.py) on seven development
  dates ([S01](../SOURCES.md#s01-dominica-dialogues)). Four gaps ≥15 ms,
  total ≤2 s, differences ≤1 ms each, unique modal nearest-second
  offset with ≥5 links. Report displaced offsets. The recording pairing
  is retrospective. Drop shared rows, conflicting fast flags, competing
  marks within 2 ms and potential copies per #49. Require exactly one
  role 1 and the other >1, each supported by one agreeing
  [S19A](../SOURCES.md#s19a-retagged-deployment) focal flag at matching
  tag, start and four gaps. These are fallible labels on the same data.
  Take earliest eligible then space by ≥6 s on both tags in either
  direction. No silence assumed.
- Use [S06 v2](../SOURCES.md#s06-depth-and-posture), the six linked
  10 Hz traces 119a/b, 078a/c, 090a/b with [launch hashes](inputs.sha256)
  and #49 trims. Floor local indices. Use trailing one-second mean
  unit vectors from pitch and heading, renormalized, and median depths
  floored at zero. Require finite coverage −205 to +6 s about each
  local decision including stress windows. Measure angles in degrees.
  Use A history only through its first arrival and B history through
  decision. Assume the same emitted prefix reached B by then. No
  absolute clock alignment, source identity or reception guaranteed.
- Predict B's unsigned angular change by the median of the seven
  nearest earlier examples on those tags at lags 10, 15, …, 180 s.
  Minimize summed absolute differences for each whale's preceding two
  5 s turns (scale 5°), pitch (10°), depth (5 m), last 5 s depth
  change (2 m) and annotated starts in the prior 10 s (3), plus
  between-axis angle (20°). Prefer shorter lags on ties. No future
  histories or cross-date training. Compare B alone, repeating its
  last turn and adding 2° to all.

## What would defeat it?

Average absolute errors within date then dates equally. Report changed,
better, worse, tied, missing and excluded counts, every miss by row,
date deletions and biggest counterexamples. Require ≥30 forecasts,
≥10 positive stretches and both signs on ≥2 dates. Less is inconclusive.
With support, retire the fixed rule here for nonpositive saving or loss
on two dates. A candidate must save ≥0.5°, beat all alternatives, survive
each date omission and exceed 95% of 9,999 circular cue shifts within
date, direction and fixed 300 s B-clock block (include zero, NumPy
default_rng seed 841, plus-one upper tail ≤.05, ≥10 movable forecasts).
Small or fragile gains are inconclusive. Show an optimistic bound by
choosing the best nonnegative multiplier of the clipped cue on these
very outcomes. Never transfer it as a fitted rule.

Recheck with no other annotated clicks during the openings, B's last
5 s turn ≤5°, B motion shifted ±0.2 s and the same prediction 10 s
earlier as a pre-call placebo. A nonpositive subset or an equally
good placebo precludes promotion. Test measurement consistency before
interpreting separation. Compare stretch signs of disjoint gaps 1
and 4, and the full cue against change in first-arrival offset between
the nearest preceding and following clean same-direction links each
within 30 s (before spacing, omit zeros). These are retrospective
diagnostics only. Require >50% agreement in both and ≥10 comparisons
each to consider a physical interpretation. Independently rebuild
the selection, predictions and key counts from the source rows.

Replay with external inputs in the [#49 layout](README.md#vertical-gap).

```sh
python3 -I experiments/stretch.py "$D" --details
```

Implementation choices before scoring · [T-212](https://github.com/DenisSergeevitch/whales2human/pull/212).
Count starts in [end−10 s, end) on each tag, with A's end at onset
and B's at decision. Derive pitch from the smoothed axis. The B clock
perturbations shift sensors only. Use B time for 30 s brackets, and
decision time for 300 s blocks. Score both sign checks before spacing
on the acoustically screened links. “Isolated” applies #49's stricter
test through the full two seconds. The existing reader verifies all
12 tag files but only the six linked traces enter motion calculations.

## After the first scores

[Frozen run](https://github.com/Waland2/whales2human/commit/2ff4d0408e2a0c7329695e878a2064a9bd549b76)
on 58 calls. History 6.400920°, adjusted 6.361162°, shifted tail .5052.
Inconclusive by plan. A common multiplier chosen in hindsight saves
at most 0.156121°. The 0.5° target now looks too large given these
small adjustments. Keep the margin and show three post hoc limits.

1. Average the absolute adjustments for the best possible gain with
   **any** outcomes. Drop each forecast in turn to check leverage.
2. Let each positive stretch have any nonnegative correction that
   does not decrease with stretch. Leave other cases alone. Minimize
   the same absolute loss on these outcomes as an upper bound. Also
   apply the original fixed correction to the stronger last-turn
   comparison. Neither calculation changes the rule.
3. Check how many signs survive moving each of the four endpoints
   by up to one sample at [S01's 120 kHz](../SOURCES.md#s01-dominica-dialogues).
   Keep membership fixed. Audit caller support using the
   [#90 pulse rule](https://github.com/KarimovDev/whales2human/blob/e8a561010713ce82a4bc7895291bb21c83cc9108/experiments/alignment-checks.md)
   on our exact S19A joins. Use all other eligible S01 openings
   with matching focal credits on each tag as references. I have
   seen #90's limited support on overlapping cases. These are
   measurement checks on the same records.

The independent calculation matched the forecasts but first gave
.4974 for the shift tail, versus .5052. It drew offsets in tag-number
order instead of calendar order. Recheck after aligning draw order
and enumerate the full rotation distribution as a seed-free diagnostic
with the same groups and tie tolerance. Keep the original test.
