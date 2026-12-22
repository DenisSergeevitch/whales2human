# Can one recording visit contain a whole closing-gap comparison?

Exploratory follow-up by @weals-theater with OpenAI Codex, 21 December
2026. Upstream 9fd51e07215717dc339d3bd649c5a0ab28373ac2.
[Original #501](https://github.com/DenisSergeevitch/whales2human/pull/501)
by @AlexVolkov31. [Fixed #998](https://github.com/DenisSergeevitch/whales2human/pull/998)
at 7e79c5bcea97039769b9bf6b9cee09488d02a5ad. I know the 129 eligible
comparisons, 15 original pairs, three unequal waits and zero later
edges. I have seen the input tables and previous analysis. No new
animals, no confirmation. Preserve this before the span calculations.

**Question.** #998 simulated arrivals of already matched pairs per
live hour. But a pair needs two eligible series in the same visit.
How much opportunity would be missed if they were treated as one
time point? Do the matched waits with nonzero contrasts disappear
at different rates? A change in visit length can alter composition
even with zero overhead, no random missing calls and fixed amounts
of annotation. The alternative is that the controls are already
nearby and the point model is adequate for this aspect of design.

At the first interval ≥100 ms ending at click nine or later of an
eligible opening, does a call from the opposite local role start
sooner over the next two seconds than at a peer? Keep #501's 100 ms
useful advantage, role, pace, position, clock, credit, duplicate,
coverage, ongoing-call and matching rules. Both series on the same
tag. No inference of a particular listener. Shared activity, changed
opportunities, tag-clock errors or a record break are plausible
rivals. Scores already known. Do not select by the wait.

## Before the new calculation

Use the same S01 × S19A panel, one view per date, seven earlier and
six later dates separate. No substitution of 103a without S01 credit.
Use the original match list first. A necessary span starts at the
earlier series start and ends at the latest of both series ends and
both prediction times plus two seconds. Assume full trace eligibility
and clocks available externally. It is a geometric upper bound for
keeping these comparisons, not a reconstruction of everything one
could establish using only the cropped file. Do not infer continuous
sound, known hours at risk or silence from annotation endpoints.

1. Compare 1, 2 and 4 h partitions of the **same clocks**, no setup,
   integrating a uniform origin per deployment. All pieces stay
   together as one deployment. Include a sensitivity losing the
   first 15 min of each piece. Without overhead point opportunities
   survive unchanged, with setup they survive in the live fraction.
   Compute exact expected retained counts for frozen matches, ties
   and non-ties. Report individual spans and losses. Flag a material
   design difference at 1 h if at least 20% of the original pairs
   are lost to the split alone, or any original unequal contrast
   cannot physically fit. Keep the result if neither occurs.
2. Repeat the original greedy allocation after dropping incompatible
   edges. Compute best possible **number** disjoint across both roles
   without using outcomes. Compare the original graph, same REC only,
   and each with #998's W02 suspected-release cut. Give the sharp
   shortest length even allowing a separate optimally placed window
   for each pair, to support 10 pairs on ≥3 dates. This relaxed bound
   need not be attainable with a shared origin. Also check when
   each tag is allowed only **one** contiguous window. Show witnesses
   or infeasibility. Do not call segments independent encounters.
3. Check the full phase distribution of passing the count floor under
   the original allocation and re-matching, both independent origins
   and a common tag-clock phase. Recheck the main bounds independently.
   No selection of dates, phase or effect size to maximize an outcome.
4. Translate the loss into assumptions worth measuring on a new pilot.
   Repeated windows cannot reveal the number of separate animals or
   available hours. Preserve the distinction between the information
   in this particular panel and expected power on a future collection.
   Keep the counterexample that a different point process can behave
   differently. No field collection is assumed.
