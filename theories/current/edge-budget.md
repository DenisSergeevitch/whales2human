# T-870 · One reference for both ends of a six-click call

@weals-theater · [#870](https://github.com/DenisSergeevitch/whales2human/pull/870) · [Plan](https://github.com/weals-theater/whales2human/blob/3494652f22ed00ad0ed0f2b0b1dc12bfc807c08e/experiments/edge-budget-plan.md) · [Parent #859](https://github.com/DenisSergeevitch/whales2human/pull/859)

**The planned contrast held in this exploratory sensitivity check.**
We reused the recordings from #859 after seeing its scores.
With a single random five-click reference, the first five clicks of a six
won 69.84% of the time in Dominica, 33.01% in the Hellenic Trench
and 34.04% in the Balearic sample. These are expected scores over all
possible draws, weighted equally by target date. They do not establish
that a whale added a click, or that the difference belongs to the six
rather than to the reference shapes. [#871](https://github.com/DenisSergeevitch/whales2human/pull/871)
changes the source of the reference calls.

## Compare like with like

For each complete six, take the latest earlier date with valid fives
from the same Dominica Unit or Mediterranean area. Use positive gaps
only. For each of clicks 1–5 and 2–6 divide the four gaps by their
own sum. Find the smallest sum of absolute differences from a five
in the **same** sample of references. Score one for a smaller first
distance, zero for a smaller last distance and half for a tie within
10⁻¹². This retrospective comparison needs click six. No fitted model,
assigned listener, prediction of an unseen ending or type labels.

| Area | Scored / valid sixes | Dates | All references | One random five | One, files balanced | One reversed | Reversed, files balanced |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dominica | 262/295 | 47 | 73.09% | 69.84% | 70.54% | 30.81% | 30.87% |
| Hellenic | 228/233 | 36 | 42.28% | 33.01% | 32.13% | 47.45% | 47.29% |
| Balearic | 33/59 | 14 | 31.55% | 34.04% | 33.16% | 84.59% | 85.90% |

Abstentions lack earlier fives. In the file-balanced columns draw a
reference file uniformly then one five uniformly in it. Average target
calls in each file, then files within date, then dates. Other columns
average calls within date then dates. Reversal changes only the reference
gap order. The full comparison reproduces #859.

Dominica exceeded the planned 60% and led each Mediterranean sample
by more than ten points under both single-draw rules. Omitting one
year touching targets or references without reselecting donors leaves
65.84–72.54% (Dominica), 31.15–34.81% (Hellenic), 22.41–40.29%
(Balearic) for uniform calls. File-balanced ranges are 66.54–73.11%,
30.12–33.84%, 21.75–38.69%. The Balearic maximum comes from
omitting 2019. Even the smallest Dominica score exceeds
both other maxima. These are sensitivity ranges on shared data.

## Reducing the bank also changes who qualifies

Each row below uses the **same targets across its three scores**.
The small Balearic archive loses 22 targets as soon as two references
are required. Conclusions from six targets on four dates would be weak.

| Area | Draw | Targets / dates | One | Requested draw | Full |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dominica | 2 | 237/46 | 70.40% | 71.20% | 73.73% |
| Dominica | 5 | 228/41 | 72.13% | 73.80% | 75.40% |
| Dominica | 10 | 176/36 | 71.30% | 73.03% | 73.53% |
| Hellenic | 2 | 228/36 | 33.01% | 35.38% | 42.28% |
| Hellenic | 5 | 214/32 | 33.01% | 40.46% | 43.48% |
| Hellenic | 10 | 117/17 | 35.13% | 45.00% | 47.93% |
| Balearic | 2 | 11/7 | 38.32% | 36.02% | 33.33% |
| Balearic | 5 | 10/6 | 44.70% | 40.91% | 38.89% |
| Balearic | 10 | 6/4 | 26.22% | 9.92% | 8.33% |

An individual result can reverse. Dominica key 154 favors the beginning
with 40 of 42 single references, yet the closest match in the full
bank favors the end. Key 266 favors the beginning with just one of 22
single references, and that one wins in the full bank.

## Reproduce the comparison

Use Python 3.11+ and openpyxl 3.1.5. Set D to the directory outside
the checkout holding the following original releases:

- [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues),
  Dominica Sperm Whale Project and Project CETI, historical keys 1–4930.
  Keep 3,390 fives and 295 sixes. Join [Diamant et al., S82R](../../SOURCES.md#s82r-recording-identifiers)
  on key to obtain REC. These are the same recordings.
- [Hersh et al., S782M](../../SOURCES.md#s782m-mediterranean-dialects),
  analyzed codas saved as hvj6k. Use loc, grpvar and file together.
  Keep 434 Hellenic and 129 Balearic fives after excluding one invalid
  Hellenic five. No contamination filter. Repeated files, callers and
  acquisition protocols limit interpretation.

```sh
python3 -I experiments/edge_budget.py "$D/DominicaCodas.csv" "$D/Results.xlsx" "$D/hvj6k" --details
```

Case IDs are S01 keys or S782M CSV lines including the header.
To count first wins at minimum distance d, keep references with first
distance at least d and last distance greater than d plus tolerance.
Of all subsets of the requested size, subtract those in this pool
with first distance strictly above d from those in the pool. Sum over
distinct d, then exchange ends to count last wins. Split leftover ties.
The script also enumerates all requested draws on banks of size ≤10.

OpenAI Codex ran this analysis. A second agent independently joined
sources and used integer gaps and rational distances. All 523 targets
and 5,592 available scores, including reversed draws, agreed to ten
decimal places. The next test needs independent boundaries with equal
recording effort and reference composition controlled across sites.
