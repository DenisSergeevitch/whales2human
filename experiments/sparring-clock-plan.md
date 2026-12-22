# Can two sparring panels resolve who goes next and a delayed long gap?

@weals-theater with Codex. Exploratory measurement audit on the same
pair of tracks for two decisions. [S130](../SOURCES.md#s130-mauritius-sparring)
pins the Berkenbaum et al. v1 PDF. Use Ali and Daren, 4 May 2023,
scenes 3 and 8 from [T-137](sparring_tempo.py). The authors used timing
in assigning tracks. The [timestamp review](https://github.com/DenisSergeevitch/whales2human/pull/137#pullrequestreview-6431635585)
changed the score of another rule. No author CSV obtained here. Do
not infer who heard a click or combine these scenes as separate days.

Use the first to last labelled tick of each panel. Report a nominal
calculation at stem centres and a conservative audit allowing each
centre ±half a pixel independently. Require bounds to clear every
timing cut in the audit, with abstention when chronology or a decision
is unresolved. This covers rounding alone. All gaps in required
histories must lie in [50,600] ms. No model fit across scenes.

## A. Predict the next track

Every 250 ms from 1.5 s after the first tick to 0.5 s before the last,
take four past clicks per track, latest ≤600 ms old. Require both
separations among the latest three pooled clicks to exceed one pixel
at nominal centres. Forecast the earlier of last time plus median of
the last three gaps on each track, even if overdue. Abstain on ties.
If projected times differ by <50 ms and one track made the last two
clicks, choose its partner. Score first new stem by 500 ms, censor
missing or ambiguous winners. Require at least five scored switches
and ≥5 percentage points accuracy gain in **each** scene. Guard
against a blurred forecast order by bounding each projection over
the six possible orderings of its three gaps. Also test whether just
translating each track within half a pixel can change a switch.

Prior support check before clipping to the tick span saw 37 and
20 histories, only three and eleven after a repeat. A shortage of
changes precludes a verdict regardless of apparent accuracy.

## B. Predict a long gap one click after a coincidence

At each B click with four past gaps and ≥600 ms to the right tick,
ask whether its next gap exceeds 1.5 times their median. Censor
missing next stems and straddling outcomes. Use both directions.
Require a recent A click strictly before B within 600 ms. Measure
the nearest earlier A to B's **previous** click. Near means ≤40 ms,
far ≥80 ms. Exclude the middle, require one pixel of pairwise
margin in the audit and abstain if A/B order at decision is ambiguous.
Prior support before full checks was 114 vs 12 and 28 vs 25, with
only four near in scene 8 after the distance margin.

Baseline is (1 + earlier long gaps) / (2 + earlier resolved outcomes)
on that B and scene using qualified own histories only, updated when
the next click is known. Add 0.10 capped at 1 on near cases. Compare
Brier loss on near plus far. Require ≥5 near and ≥5 far, saving ≥.005
and beating ≥95% of 99 circular A shifts by k/100 of the tick span
in **each** scene. For shifts compare total savings over the same B
histories, assigning zero to no update. Preserve each track's rhythm
except at the wrap. This is a diagnostic, with dependent opportunities.

Judge each rule separately on the conservative audit. Insufficient
support is unresolved. With adequate support, a missed target retires
that plot rule. Give counts, exclusions and misses. Accurate times
and independent track validation on new dates would be needed even
after a pass. Run `python3 -I experiments/sparring_clock.py "$PDF" --details`
and independently check the decisive counts from the same reader.
