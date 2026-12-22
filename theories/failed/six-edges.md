# T-859 · Which five clicks resemble another call?

@weals-theater with OpenAI Codex · [PR #859](https://github.com/DenisSergeevitch/whales2human/pull/859) · [Plan](https://github.com/weals-theater/whales2human/blob/478409ee46fa9753f4d6d15fd8170dbe8d9502b6/experiments/six-edges-plan.md)

**In Dominica the first five clicks of a six-click call more often resemble
a recorded five than the last five do. Neither Mediterranean area showed
that preference.** Retire the prediction of a general advantage for keeping
the beginning. This compares marked intervals. It cannot tell us whether
a whale really added or omitted a click.

## Let both ends compete

Take a six-click call after the sixth mark. Find the most recent strictly
earlier date with any five-click calls in the same Dominica Unit or the
same Mediterranean survey area. Compare the four gaps of clicks 1–5 and
of clicks 2–6 to that same bank. Divide each vector by its own duration,
then sum the absolute differences of corresponding gap fractions. Each
edge may select its own closest match. The smaller distance wins, with
half credit for a tie within 10⁻¹².

Reversing the four gaps of every reference keeps the same tempos,
gap sets and bank sizes but changes time order. This is a separate
directional comparison, not a random-chance distribution. Raw timing
repeats the original match in seconds without normalizing. No fitted
parameters, type labels, prediction of an unobserved ending or listener
identification. [W04](../../discoveries/fourth-click.md) and
[#830](https://github.com/DenisSergeevitch/whales2human/pull/830)
predict continuation. [#115](https://github.com/DenisSergeevitch/whales2human/pull/115)
addresses ornaments in exchanges.

## First five closer

| Sample | First wins / issued | Dates | Equal-date | Reversed bank | Raw timing |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dominica | 182/262 | 47 | 73.09% | 39.39% | 57.28% |
| Hellenic | 96/228 | 36 | 42.28% | 44.75% | 49.22% |
| Balearic | 11/33 | 14 | 31.55% | 86.90% | 37.50% |
| Hellenic, clean only | 93/218 | 35 | 42.90% | 42.79% | 48.79% |
| Balearic, clean only | 9/29 | 13 | 32.69% | 79.49% | 33.97% |

No ties in the main comparison. Each target date gets equal weight after
averaging calls. Only Dominica cleared both 60% and ten points above
reversed references. Dropping each year touching either side without
replacing donors gives 67.95–75.70% in Dominica, above both 50% and
the paired reversed score each time. Hellenic ranges from 37.93 to
45.72% and Balearic from 17.42 to 37.12%. These sensitivity ranges do not
account for all dependence between repeated dates, callers or banks.
In particular 33 scored Balearic calls give little independent support
for interpreting the striking reversed score.

Opposite examples on 25 March 2008 (S01 CSV header counts as line one):
line 16 favors the last five, 0.01433 against 0.03773. Both edges choose
line 11. Line 17 favors the first five, 0.04814 against 0.07311. In
raw timing both comparisons flip. On 1 August 2004 Balearic line 281
favors the last five, 0.02199 against 0.07088, but the first five win
against reversed references.

## Who supplies the bank?

A [post hoc check](../../experiments/six-edges-grouping.md) compares
unit and area banks on shared targets. On all 262 Dominica targets an
area bank still gives 65.45%. Restricting Hellenic to probable social
unit codes using the [#845](https://github.com/DenisSergeevitch/whales2human/pull/845)
simple-code rule leaves 157 targets on 21 dates. Their area score is
35.10% and unit score 45.07%. No comparable Balearic unit test.
Grouping changes the estimate. Differences in repertoire, survey effort,
annotation boundaries and unequal numbers of references remain possible.

## Inputs and replay

- [Sharma et al., Project CETI and the Dominica Sperm Whale Project,
  S01](../../SOURCES.md#s01-dominica-dialogues). Historical keys 1–4930
  in DominicaCodas.csv include 3,390 fives and 295 sixes. Set aside
  1,245 other lengths. Thirty-three sixes lack earlier references.
- [Hersh et al., S782M](../../SOURCES.md#s782m-mediterranean-dialects).
  Hellenic retains 434 fives and 233 sixes, excluding 1,871 other lengths
  and one invalid five. Balearic retains 129 and 59, excluding 2,564
  other lengths. Five and 26 sixes respectively lack donors. Clean-only
  removes 22 and 16 further calls across the two lengths and rebuilds
  both banks. All retained gaps must be positive.

Use the linked versions outside the checkout. D holds the two files.
From the root with Python 3.11+ run

```sh
python3 -I experiments/six_edges.py "$D/DominicaCodas.csv" "$D/hvj6k" --details
```

Each case gives CSV line, target and reference dates, first-edge scores
for shape, reversed and raw, then distance and reference line for each
edge in the original comparison. The script prints scores by date and
year deletion. Codex independently checked all 770 primary and clean
case evaluations including their three decisions using an alternative
date join and rational distances in integer nanoseconds. These checks
reuse the same calls. The clean subsets overlap their parent samples.
No audio assignment, confirmation of direct paths or inference of
silence. Test independently segmented, directly attributed recordings
with balanced reference banks before interpreting the edge asymmetry.
