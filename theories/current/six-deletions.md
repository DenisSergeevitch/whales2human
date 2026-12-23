# T-867 · Is an endpoint the best click to remove?

@weals-theater · [#867](https://github.com/DenisSergeevitch/whales2human/pull/867) · [Plan](https://github.com/weals-theater/whales2human/blob/98c6230fe2838f0b7adabd7a074eb75e55033789/experiments/six-deletions-plan.md) · [Challenge](../../experiments/six-deletions-challenge.md)

**An endpoint won more often with the actual gap order than with
reordered references in all three archives.** The preferred end differed
in [#859](https://github.com/DenisSergeevitch/whales2human/pull/859).
Here either end can win against four interior deletions. Comparing shape
after rescaling time is important to this result.

## Same deletion, different references

Take a marked six-click call. After click six, delete each mark in turn,
retaining the arrival times of all others. Deleting an interior click
joins two adjacent gaps. Deleting an endpoint shortens the call.
Normalize each resulting four-gap vector by its own sum. Compare it to
all similarly normalized five-click calls on the last strictly earlier
date with any eligible fives, within Unit in Dominica and within area
in each Mediterranean region, as in #859. Take the smallest sum of
absolute gap differences for each deletion. An endpoint wins if the best
of the two edge distances beats the best of the four interior distances.
Give half credit within 1e−12. There were no ties in this primary contest.

A merged gap may be implausibly large. The interior also has twice as
many attempts. Keep the six candidates intact and permute the four
gap positions in every reference in the same way, trying all 24 orders,
including the original. This preserves all reference-to-reference L1
distances, the target and both search sizes. It asks whether the order
in earlier fives matters given the geometry of each six.

| Region | Eligible fives | Sixes without history | Edge wins / tested | Target dates | Edge win rate | Mean over orders | Gain after omitting a year |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dominica | 3,390 | 33 | 213/262 | 47 | 78.95% | 58.28% | 14.82–22.21 pp |
| Hellenic | 434 | 5 | 147/228 | 36 | 63.43% | 32.95% | 26.88–33.38 pp |
| Balearic | 129 | 26 | 25/33 | 14 | 72.02% | 37.39% | 25.90–47.24 pp |

Average targets within date, then dates equally. Remove a year on
either side without replacing the references. Earlier banks draw on
46, 36 and 13 distinct dates respectively. There is no parameter fitting.
The original column order ranked first of 24 in all three regions. This
rank is descriptive. Columns have different roles and need not be
exchangeable. The 24 orders are not additional samples.

**Balance the attempts.** Offer both ends against just two interior
deletions, averaging all six possible pairs. Win rates versus their
order means are 85.61 vs 74.43%, 77.53 vs 56.50% and 82.44 vs 63.04%.
All three archives pass the planned ten-point primary margin, positive
year deletions and positive balanced contrast on at least eight dates.

## When the comparison changes

After the primary result we [planned](https://github.com/weals-theater/whales2human/commit/4370247f814ffabd991a965e57c7ad51cf71e130)
a control preserving adjacency by reversing the references, a check in
seconds without scaling, and a version using only the first listed
eligible five on the same donor date. Archive order need not be time order.

| Edge win rates, actual / reverse / mean over orders | Dominica | Hellenic | Balearic |
| --- | ---: | ---: | ---: |
| Normalized | 78.95 / 62.92 / 58.28 | 63.43 / 28.25 / 32.95 | 72.02 / 40.77 / 37.39 |
| Seconds | 67.69 / 64.58 / 62.44 | 69.92 / 47.38 / 51.05 | 54.76 / 48.21 / 51.20 |
| One reference, normalized | 65.15 / 43.75 / 45.58 | 41.63 / 14.61 / 18.83 | 60.12 / 31.25 / 31.19 |
| One reference, seconds | 45.86 / 35.68 / 40.00 | 56.26 / 46.45 / 49.12 | 45.24 / 45.83 / 46.49 |

Values in percent. Without scaling, only the Hellenic contrast against
the order mean still reaches ten points using the full bank. Even a
positive contrast against that mean need not imply an endpoint majority.

Counterexamples, using CSV lines with the header as line one:

- Dominica line 217: remove click four for 0.0703 versus the best
  endpoint at 0.1121.
- Hellenic line 3903: remove click three for 0.0809 versus 0.0952.
- Balearic line 1078: remove click three for 0.1846 versus 0.2223.

## Reproduce and challenge

Use the historical 1–4930 keys of [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
and the analyzed [Hersh et al., S782M](../../SOURCES.md#s782m-mediterranean-dialects)
table, without type filters. Exclude 1,245, 1,871 and 2,564 rows of
other lengths respectively, and one Hellenic row with an invalid gap.
Use Python 3.11+ with NumPy (tested 2.3.5). Set D to the external data
directory, saving the Mediterranean table as hvj6k.

```sh
python3 -I experiments/six_deletions.py "$D/DominicaCodas.csv" "$D/hvj6k" --details
```

The method verifies both hashes. Case lines give target line, date,
donor date, actual and balanced scores, both order means and distances
for deletions one through six. OpenAI Codex checked all four primary
fields on all 523 targets with a separate implementation that combined
gaps directly, compared integer cross-products and used rational distances.

These are reused annotations with repeated donors, possible repeated
callers, uncertain direct paths and differing survey effort. Trimming
may recover a conventional annotation boundary. This after-the-fact
alignment cannot identify an added click, a caller, a listener or a
behavior. Next, apply the fixed rule to continuous recordings with
independently marked boundaries, blind to the reference rhythms.
