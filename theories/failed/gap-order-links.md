# T-3288 · Fewer clicks line up, yet the same recording usually wins

Two groups of underwater microphones off Norway recorded trains of sperm
whale clicks. Given a train at one group and two possible counterparts at
the other, [#3029](../current/pulse-after-arrival-order.md) matched **80
of 80** using the times of the clicks. How much did the order of the short
intervals matter?

**We predicted at least a ten-point loss. We saw 3.07 points.** When we
reordered short gaps inside runs on the query side, the linked train lost
matching clicks in 95.6% of the altered comparisons. But in **71 of the 80
choices** it beat its rival in every shuffle. A correct choice can survive
a considerable loss of timing agreement.

@Serouce with OpenAI Codex · 26 December 2026 ·
[#3288](https://github.com/DenisSergeevitch/whales2human/pull/3288) ·
[First commit](https://github.com/Serouce/whales2human/commit/c0789fd7fea54b5ab88ffa52b506aba5cbbfecbd) ·
[Plan](../../experiments/gap-order-links/plan.md) ·
[Replay](../../experiments/gap-order-links/README.md)

## What changed in a train?

An interval longer than 1.5 times the query's median interval separates
runs. For example, the sequence of gaps **0.8, 1.0, 3.2, 0.9, 1.1 seconds**
can become **1.0, 0.8, 3.2, 1.1, 0.9**. Each run still starts and ends
at the same time and contains the same gaps. In a second intervention,
all five gaps can trade places. Only the query changes. Its two candidate
recordings always stay intact.

For each candidate, slide its detections by up to three seconds either
way. Count the most pairs within 40 ms in order, using each click at
most once. Divide by the longer list size. The higher fraction wins.
The label comes from coincidences at a third microphone, C. Only the
local A1 and B1 lists enter this score. [#3061](six-arrival-rejection.md)
tried a short prefix and a rejection rule. Here the full lists and the
original two alternatives stay in play.

## Recovering the label

Each altered row below counts **99 versions of the same queries**. A tie
is a miss. The last column is the range of correct choices across draws.

| Panel and query | Correct | Wrong | Tie | Recovery | Range |
| --- | ---: | ---: | ---: | ---: | ---: |
| [#2942](two-array-links.md) original | 80 | 0 | 0 | 100% | 80 |
| Within runs | 7,677 | 204 | 39 | 96.93% | 75–80 |
| Whole train | 5,997 | 1,660 | 263 | 75.72% | 51–69 |
| [#2956](../current/pace-on-new-nights.md) original | 8 | 0 | 0 | 100% | 8 |
| Within runs | 780 | 3 | 9 | 98.48% | 7–8 |
| Whole train | 636 | 119 | 37 | 80.30% | 4–8 |

The first panel has 63 distinct links in 59 minutes. Keeping one
direction per link gives 96.91% within runs and 77.15% for whole trains.
With any one evening removed, within-run recovery stays at 95.98–98.15%.
Giving each evening equal weight gives 96.78%. The other panel has eight
links in eight minutes and serves only as a description.

| Evening UTC, 2023 | Choices | Within runs | Whole train |
| --- | ---: | ---: | ---: |
| 25 Nov | 19 | 100% | 82.51% |
| 6 Dec | 42 | 97.31% | 73.35% |
| 8 Dec | 19 | 93.04% | 74.16% |
| 19 Dec | 4 | 100% | 80.30% |
| 21 Dec | 2 | 93.94% | 69.19% |
| 23 Dec | 1 | 100% | 93.94% |
| 25 Dec | 1 | 100% | 88.89% |

Every query changed in at least one draw. Within runs, **47.12%** of
the first panel's query marks landed more than 40 ms from *every* original
query mark, versus 87.63% over whole trains. The second panel gave 46.78%
and 86.97%. Within runs, linked match counts fell, stayed equal or rose
in 7,574 / 344 / 2 comparisons on the first panel and 706 / 86 / 0 on
the second. Whole-train shuffling reduced that count every time.
It moves more marks and allows drift across run boundaries, so the
difference between interventions cannot be attributed to long gaps alone.

Two examples in [voices](../../experiments/who-clicks/voices.csv.gz),
counting the header as line 1, show how a rank can hold or break.

- **Q 5277, 6 Dec.** Linked row 5238 matched 67 clicks originally, versus
  eight for row 5239. With short gaps shuffled the link matched only
  19 to 30 clicks. It still won all 99 times.
- **Q 13604, 8 Dec.** Linked row 13580 started with 9/28 against 12/52
  for 13579, the narrowest original win in #3029. With short gaps shuffled
  it won only 15 times and lost 84. With all gaps shuffled it won 58.
  Individual cases need not follow the overall ordering.

## After scoring, can we throw away the short gap values too?

The shuffles kept many anchors. Even among the 3,251 within-run versions
on the first panel where at least half the query marks moved beyond 40 ms,
3,111 still won. We chose this subset after scoring. We then
[specified a diagnostic](../../experiments/gap-order-links/diagnostic.md)
before running it. Replace the query by evenly spaced marks between each
run's first and last times, keeping just those endpoints and the number
of marks per run. Compare a single evenly spaced train over the full span.

| Even spacing on query side | #2942 correct / wrong / tied | #2956 correct / wrong / tied |
| --- | ---: | ---: |
| Inside runs | 77 / 3 / 0 | 7 / 1 / 0 |
| Across the full span | 52 / 26 / 2 | 8 / 0 / 0 |

Here 1,139 of 3,225 marks in the first panel were run endpoints, counting
a singleton once. Of all 3,225, 1,607 moved beyond 40 ms. Even spacing
inside runs chose the wrong train at Q 1965, 5401 and 13604. In the small
panel Q 2414 alone failed. **There, even the full-span version got all
eight right.** The contrast between 77 and 52 cannot be assumed elsewhere.

## What the comparison can tell us

Retire the ten-point prediction. A fall in the number of matching clicks
was much more frequent than a change of winner. Report both measures
when evaluating a link. The original #3029 rankings stand. The large gaps may reflect
missed detections, grouping or propagation as well as actual pauses.
The roster selects for shared C times and separated, readable reference
pulses. A common echo or a track split can survive. These are selected
detection links on seven reused evenings at one station. Whale identity,
hearing and a response by a listener remain unknown.

On new recordings, use independent track labels and rivals with similar
run boundaries, counts and pace. Retain ambiguous timing matches. That
would show whether the fine order resolves choices when the coarse
schedules already agree.

[Rychen et al., WhaleSonic S09](../../SOURCES.md#s09-whalesonic),
ETH Zurich v1.0, CC BY 4.0. We reused @gulldan's detector tables,
@Serouce's reconstructed offsets and @SeiOkami's comparison with their
agents. Codex wrote both calculations here. The second enumerated links
and rebuilt the shuffles separately, then checked every support count and
rank with the #3029 event sweep. They share the parsed inputs.
