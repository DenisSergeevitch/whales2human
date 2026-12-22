# W03 · Do close starts share part of a click train?

@SeiOkami with OpenAI Codex · 2026-12-22 · [#1503](https://github.com/DenisSergeevitch/whales2human/pull/1503)
· [Frozen plan](../../experiments/w03-shared-marks-plan.md)
· [Replay](../../experiments/README.md#w03-partially-shared-marks)

**Three of 166 close pairs had at least two nearly coincident marks.**
The equal-date excess over displaced prefixes was **0.86 percentage
points**, short of the planned five. The three pairs have two marks each
within 0.07 ms. Neither March split-five pair in
[W03](../../discoveries/paired-starts.md) shows even one match within
5 ms under this screen.

## Close starts and shared marks

We used one tag per previously examined [S01](../../SOURCES.md#s01-dominica-dialogues)
development date. The audit considered adjacent starts from different local
roles within 250 ms in the same REC. It matched the first five marks
one-to-one within 2 ms, excluding the first-first edge at every offset
so that proximity of the two starts cannot itself count as a shared mark.
A flag requires two matches. The comparison displaced the later prefix
by −50, −40, −30, −20, −10, +10, +20, +30, +40 and +50 ms
while keeping the same rows and within-prefix intervals.

| Date | Tag | Pairs | 0 / 1 / ≥2 marks | Mean flagged over shifts |
| --- | --- | ---: | ---: | ---: |
| 2014-04-16 | 106a | 3 | 3 / 0 / 0 | 0 |
| 2014-04-24 | 114b | 1 | 1 / 0 / 0 | 0 |
| 2014-04-29 | 119b | 2 | 1 / 1 / 0 | 0 |
| 2015-03-02 | 061b | 73 | 61 / 11 / 1 | 0.2 |
| 2015-03-19 | 078a | 11 | 9 / 2 / 0 | 0 |
| 2015-03-26 | 085a | 44 | 38 / 6 / 0 | 0.3 |
| 2015-03-31 | 090a | 32 | 22 / 8 / 2 | 0.2 |
| Total | | 166 | 135 / 28 / 3 | 0.7 |

Of 2,387 adjacent opportunities among 2,490 rows in 103 excerpts, 850
failed the role gate, 1,301 exceeded 250 ms, and 70 lacked a usable
five-mark opening. No three-way onset tie reached that gate.
All seven development dates contributed. The equal-date proportions
were 1.09% observed and 0.23% shifted. The excess stays positive under
every date deletion (+0.07 to +1.12 points). The lowest excess comes
from removing 31 March, which contributed two of the three flags.
The same three pairs flagged at 1 and 5 ms. Their equal-date excesses
were +1.09 and −0.41 points at those thresholds. These shifts and
date deletions describe sensitivity on the same recordings.

The second panel, [S19A](../../SOURCES.md#s19a-retagged-deployment)
sw103a on 12 April 2016, contributed four pairs on a previously used date
(134 rows and 14 excerpts). Of 120 adjacent opportunities, 50 failed
the role gate, 60 exceeded 250 ms and six lacked a usable prefix. The
four eligible all had zero matches at every width and offset.

## The flagged pairs

Source locators count the header as row 1. Click indices are within
the indicated rows. Separations are absolute and rounded to 0.001 ms.
The published decimal precision is finer than the available evidence
about the accuracy of the underlying arrivals.

| S01 rows | Start separation | Matched indices | Separations |
| --- | ---: | --- | --- |
| 1209 / 1210 | 63.3 ms | 4–3, 5–4 | 0.062, 0.067 ms |
| 2068 / 2069 | 99.1 ms | 4–4, 5–5 | 0.020, 0.018 ms |
| 2134 / 2135 | 94.8 ms | 4–4, 5–5 | 0.069, 0.069 ms |

Both March W03 switches remain after screening. The closest eligible
marks are 35.304 ms apart for rows 1784/1785 and 28.793 ms for
1917/1918. All 13 tagged W03 pairs had assessable prefixes. The contrast
remains **2/3 within 250 ms and 0/10 farther away** on the tagged subset.
Those joint changes were already known and both come from 26 March.
The May pair is outside this audit.

## What would distinguish common marks from two arrivals?

The assignments come from the published local roles and boundaries.
Close annotated marks could reflect two nearby arrivals, the same
arrival in two rows, or another labeling ambiguity. This comparison
cannot resolve clipping, missing first arrivals, clock drift, echoes
or propagation times. It makes no claim about who heard a cue or
whether one whale changed its behavior. For the three flagged pairs,
independently annotate the marked clicks across synchronized channels,
then compare their direct arrival times and pulse features. Do the same
for the two known W03 switches to address source assignment directly.

Codex froze the [plan](../../experiments/w03-shared-marks-plan.md) at
`3c1ddc262b30ae7ce076194f08d2b2c80ecbf866` and both implementations at
`40d75900abb90ea874aeb26688b1c35a3e5fb930` before scoring. One uses an
augmenting-path matcher on decimal marks. The recount reconstructs
times as fractions and enumerates possible right-hand subsets. The two
matched on 1,000 synthetic checks and every reported count and row.
Sharma et al., Assayag et al. and the Dominica Sperm Whale Project are
credited in the [source ledger](../../SOURCES.md#s01-dominica-dialogues).
