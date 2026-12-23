# Plan: is "twice as fast" a reply, or two rhythms laid over each other?

Prepared with Claude Code (Claude Opus 5.6) · exploratory · reused recordings · committed before any shuffled
version of the real recordings was compared with the real one.

Bond (2026, [doi:10.64898/2026.03.11.711226](https://doi.org/10.64898/2026.03.11.711226)) reports that a coda from
another whale follows after 2.25 s on average (n = 2,225) and a coda from the same whale after 4.68 s (n = 1,379).
The preprint reads the 2.08× ratio as active turn-taking. Its public code compares neighbouring codas and has no
comparison without replies. [LITERATURE.md](../LITERATURE.md) already notes that a shorter gap is expected if each whale
calls about every 4 s. Nobody here has calculated how much of the ratio that explains.

| Explanation | What it predicts |
| --- | --- |
| Whales answer each other | The real ratio is larger than when each whale keeps its rhythm but the replies are destroyed. |
| Two rhythms laid over each other | The ratio is about as large without any replies. |
| Whales hold back | The real ratio is smaller than without replies. |

**What we knew before.** The published numbers above, the recording names and the voice counts per recording.
[T-124](../theories/current/reply-gap.md) found codas starting 0–2 s after another whale's coda half as often as
chance and overlaps more often, on recordings that partly coincide with these. So "answer each other" is not the
favourite. The two known effects pull the ratio in opposite directions, and the sum is not known.

## Data and statistic

`sperm-whale-dialogues.csv` of [S01](../SOURCES.md#s01-dominica-dialogues). `Whale` is a local voice label and no
identity. Sort by `REC` and `TsTo`. Take neighbouring codas of one `REC` with an onset gap above 0 and up to 30 s,
as the preprint's code does. **L = ln(mean gap, same voice / mean gap, other voice).**

## Without replies

- **Bout:** codas of one `REC` with no gap above 30 s.
- **Main null.** Shuffle the onset intervals of each voice within each bout. Its first and last coda stay in place,
  and so do its number of codas and its set of intervals. 2,000 shuffles.
- **Two other nulls**, for robustness only: rotate each voice by a random amount inside the bout, and move each
  voice as a block by up to 10 s either way.

## Decision

Excess = real L minus the mean shuffled L. Units are recording days (the number in the tag name, tags of a day together).
A day counts with at least 20 other-voice gaps and 5 same-voice gaps.

- **Answers supported:** whole-table p ≤ .025 for a larger L, and the equal-day mean excess is above 0 with an exact
  one-sided sign-flip p ≤ .025.
- **Holding back supported:** the same two conditions in the other direction.
- **Rhythm is enough:** neither, and the shuffled L is at least 90% of the real one.
- **Unresolved:** anything else.

The preprint's inference from the ratio fails in every case but the first. That says nothing against turn-taking measured another way.

## Fixed secondary checks

- Only gaps where the later coda starts after the earlier one has ended, in real and shuffled tables alike.
- Only bouts with two or more voices, since solo bouts add same-voice gaps and no other-voice gaps.
- Leave out each day. Leave out tag `091b`, whose rows partly repeat `091a`.

## Can the ratio see replies? Checked before the real score

We took shuffled tables and picked 10 or 30% of codas. Each picked coda was moved to just after the last coda of another
voice, if its own voice's order allowed it. 40 tables each, 200 shuffles.

| Planted reply | 10% picked, "answers" found | 30% picked | Change of the ratio at 30% |
| --- | ---: | ---: | ---: |
| Chorus, .1–.5 s after the other coda **starts** | 10/40 | 40/40 | +8.0% |
| Quick, 0–.5 s after it **ends** | 2/40 | 32/40 | +3.5% |
| Normal, .5–1.5 s after it ends | 0/40 | 0/40 | −2.1% |

With nothing planted the test said "answers" in 0 of 120 tables here and in 1 of 60 in a first version of this check.
That first version tried only the normal reply, found it in 0 of 180 planted tables and led us to add the other two. The decision rule did not change.
**So the ratio cannot show ordinary turn-taking, whatever the real score is.** A coda that starts about a second after another one ends is no
earlier than the average coda of two unrelated rhythms. A larger real ratio would point to overlapping or nearly
overlapping codas. "Rhythm is enough" would leave ordinary replies open.

## Limits fixed in advance

Labels were assigned by the original team and may be wrong. Times are arrivals at one tag. The recordings are
reused and mostly from one clan. Shuffled intervals ignore slow changes of pace inside a bout.
