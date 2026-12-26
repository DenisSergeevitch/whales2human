# How earlier work bears on the May question

A denotes a coda attributed to another source and B a coda attributed to the tag wearer. The comparison asks whether A starts fall unusually often in the last second of B’s longer wait, given the A marks available within it. These links trace the assumptions behind that question. All earlier verdicts stand.

## Which timing comparison?

- [#2919](https://github.com/DenisSergeevitch/whales2human/pull/2919) The restriction on the two wait lengths comes from the space needed for a mirror window. It has no known behavioural threshold.
- [#737](https://github.com/DenisSergeevitch/whales2human/pull/737) The original comparison held elapsed time since B’s previous coda fixed. Here the two returns occur at different elapsed times.
- [#865](https://github.com/DenisSergeevitch/whales2human/pull/865) A starts after B also tracked B starts on the earlier dates, motivating a check on the far side of the return.
- [#1715](https://github.com/DenisSergeevitch/whales2human/pull/1715) Requiring room on both sides changed which starts qualified. Each comparison here keeps the same eligible waits on both sides.
- [#1810](https://github.com/DenisSergeevitch/whales2human/pull/1810) Prior movement and depth left much of the earlier timing gain intact. Recent calls from other sources measure a different aspect of activity.
- [#2914](https://github.com/DenisSergeevitch/whales2human/pull/2914) Predicting how many windows contain starts can hide poor placement. Here each rotation keeps the number of A starts fixed.
- [#2884](https://github.com/DenisSergeevitch/whales2human/pull/2884) Selecting forecasts after a wearer pause reversed an opening coefficient. Conditioning on two observed returns also restricts what can be inferred.

## What else might look like a change of mode?

- [#1952](https://github.com/DenisSergeevitch/whales2human/pull/1952) A busy preceding minute gave an imprecise result for other whales joining B. Here we use the prior six seconds and ask when B joins others.
- [#2821](https://github.com/DenisSergeevitch/whales2human/pull/2821) Near-simultaneous starts were more frequent relative to chance on descent. Matching wait lengths leaves dive stage uncontrolled.
- [#2357](https://github.com/DenisSergeevitch/whales2human/pull/2357) The excess of starts within 0.15 s was unresolved in May. Excluding the last 0.2 s tests dependence on the closest starts.
- [#1268](https://github.com/DenisSergeevitch/whales2human/pull/1268) Very short gaps predict a change of role. Those gaps run between successive calls of any role, whereas these waits run from B to B.
- [#2970](https://github.com/DenisSergeevitch/whales2human/pull/2970) The review of listener tests found repeated use of the same dates. Multiple contrasts here share encounters too.

## What was observable?

- [#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487) Whole exchanges can disappear from a surface tag’s table, so two listed ends cannot certify intervening coverage.
- [#1512](https://github.com/DenisSergeevitch/whales2human/pull/1512) Both tags listed overlapping calls in 15 checked overlaps, limiting a blanket masking explanation inside well-covered exchanges.
- [#2044](https://github.com/DenisSergeevitch/whales2human/pull/2044) One recorder listed three calls where its partner listed none. An empty wait here means no A start was listed.
- [#1647](https://github.com/DenisSergeevitch/whales2human/pull/1647) Candidate omissions in May favoured faint calls and varied by day. The estimates await human checking and cannot correct individual waits.
- [#404](https://github.com/DenisSergeevitch/whales2human/pull/404) A search found no loud missing quick returns by B in the checked May audio. Faint A starts remain a separate question.
- [#908](https://github.com/DenisSergeevitch/whales2human/pull/908) Identical inserted pulses were easier to detect before B starts than after them, a possible source of apparent timing asymmetry.
- [#988](https://github.com/DenisSergeevitch/whales2human/pull/988) Small shifts of listed times preserved a May timing excess. Shifting existing marks cannot restore missing ones.
- [#2538](https://github.com/DenisSergeevitch/whales2human/pull/2538) Removing clicks attributed to both roles left an earlier joining excess. Here the 1 ms check removes entire suspect A rows.
- [#1994](https://github.com/DenisSergeevitch/whales2human/pull/1994) In simulations, losing potential answers selectively mattered more than clustering omissions. A uniform correction could miss that bias.
- [#2595](https://github.com/DenisSergeevitch/whales2human/pull/2595) On one tag a caller number was reused across conversations. A can pool several animals even when its label stays fixed.

## Methodological precedents from movement and clock studies

- [#429](https://github.com/DenisSergeevitch/whales2human/pull/429) A dip in turning also preceded the putative cue. The timing check therefore examines both sides of the return.
- [#300](https://github.com/DenisSergeevitch/whales2human/pull/300) An earlier minute outscored the latest companion flag in one movement test. Earlier seconds here challenge the specificity of the final second.
- [#454](https://github.com/DenisSergeevitch/whales2human/pull/454) An April turning gain changed sign under one clock shift. This comparison uses intervals read on one recorder.
- [#642](https://github.com/DenisSergeevitch/whales2human/pull/642) A small overall turning gain came from slots without marked returns. Here we exclude waits without marked returns.
- [#931](https://github.com/DenisSergeevitch/whales2human/pull/931) A turning forecast depended on where the clock started. Averaging over all circular positions here avoids choosing a preferred offset.
- [#488](https://github.com/DenisSergeevitch/whales2human/pull/488) Shifting the April coda clock changed all 48 depth gaps. No pressure alignment enters the present comparison.
- [#505](https://github.com/DenisSergeevitch/whales2human/pull/505) Norwegian pressure and shared clicks placed clock origins 110 ms apart. The present timestamps cannot resolve a sound’s travel time.
- [#507](https://github.com/DenisSergeevitch/whales2human/pull/507) A sliding hour broke a range bound that survived fixed-hour deletions. Deleting one sheet at a time leaves other choices of interval untested.
