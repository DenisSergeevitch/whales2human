# Can one second change T-1286?

@storozhukkk with OpenAI Codex · 26 December 2026 · Exploratory replay

This records the [sensitivity check already reported on #3375](https://github.com/DenisSergeevitch/whales2human/pull/3375#issuecomment-8095452420).
I saw the outcomes before writing this protocol. Only the [original
forecast](plan.md) and its decision rule predate those scores.

[The chart repair](../buzz-marks/README.md) changed the decision on
four reused pairs. [#3375](https://github.com/DenisSergeevitch/whales2human/pull/3375)
locates the corresponding starts. A changed minute need not change
the decision. Test whether a constant offset per recorder can overturn
it, then try moving individual starts across minute edges. Stop after
the stated checks. No new listener test or inference from silence.

## What stays fixed

Use the [original split, eligibility, features, fit and scores](plan.md#recording-split-and-clock).
Fit only on [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
199a/b (18–19 July 2005), 182a/b and 186a/b (1–2 and 5–6 July 2017).
Keep both directions and all overnight views together. Evaluate only
the original 2019 [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
pairs 241a/b (29–30 August), 244a/245a (1–3 September), 255b/c
(12–13 September) and 259a/b (16–17 September). No new encounters.
The charts, minute flags and event archive can share annotations.

Use Burslem, Miller and Isojunno's [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
`experiment_clean.RData` v1. Count every BUZZ start with finite
GMTtime on the same deployment as in #3375. Round UTC seconds to
milliseconds, nearest with ties to even. A minute starting at t contains
starts in [t, t + 60 s). Keep unknown flags unknown, the original
baseline mask and the original movement variables. A zero means no start
was listed in that minute. Neither attachment nor acoustic reception is verified.

For both directions use five completed minutes (target −6 through −2),
a hidden minute and the target. Forecast when both histories end.
F adjusts context C by the other tag's latest unexpected start using
the original factor 1.5. H uses own history. Score the side only when
one tag has a start. Weight pairs equally. Keep the [original hurdles](plan.md#what-would-defeat-it)
including support, ≥0.002 nats saved against both H and C, beating C
on ≥3 pairs, joint loss, omissions, all 81 alignments and 999 rotations
(seed 241). Compare the direct runs with [a second fit](check.py).

## Three timing questions

1. **Events relative to the minute grid.** Shift every start on one
   tag by the same integer number of milliseconds from −1,000 through
   +1,000. Rebuild presence on both sides of each edge. A flag can
   change only when a start reaches a boundary. Include the lower
   endpoint and every crossing. Collapse identical flags on all used
   histories and targets, including those under the original −15, 0
   and +15 s right-clock controls. Combine tag choices independently.
   Check all decision criteria across the resulting pair combinations.
2. **Clocks relative to one another.** Move the right tag's grid and
   events together by −2 through +2 s in 0.1 s steps per pair, the
   relative range for two clocks each off by at most one second.
   Rematch and recompute the lag feature and controls.
3. **Individual timestamps.** In the nominal alignment each start
   within reach of an edge can stay or cross by moving ±1 s. Move it
   once across all affected windows. Enumerate the possible side gains
   per pair, grouping starts that can affect the same window. Look for
   the fewest moves to lose a winning pair and replay that example
   through the full decision rule. Do not interpret configuration
   counts as error probabilities or claim a minimum for other criteria.

Neither a common clock error nor a per-event error rate has been
measured here. A side gain can also come from downweighting the
wearer's own history. Distinguishing those explanations needs a
specified recipient and an absolute forecast on new encounters with
verified arrivals, including minutes when both or neither tag starts.
