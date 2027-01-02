# The same planted hunt yielded two decisive readings 100 times against 72.20 expected after matching

T-5937 · [#5937](https://github.com/DenisSergeevitch/whales2human/pull/5937) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/807090932907fafe819181c884b21f7cedea03fb/experiments/paired-hosts/plan.md) · [Analysis](../../experiments/paired-hosts/analysis.py) · [Output](../../experiments/paired-hosts/result.txt) · Related [#4390](https://github.com/DenisSergeevitch/whales2human/pull/4390), [#3316](https://github.com/DenisSergeevitch/whales2human/pull/3316)

## Does the same planted hunt obtain a decisive forecast twice more often than a comparable hunt would?

**Both placements yielded a right or wrong W01 decision on 100 of 577 hunting rows. Reassigning second placements within tag, length bin and original verdict predicts 72.20.**

[#4390](https://github.com/DenisSergeevitch/whales2human/pull/4390) · [#3316](https://github.com/DenisSergeevitch/whales2human/pull/3316) · [Ending guide](../current/ending-guide.md)

[The published agreement](../current/hunts-in-sound.md) of 90/100 concerns the subset decided twice. Here the question is how those 100 got into that subset. All 1,154 hunt placements count, including missing and ambiguous readings. The 300 call placements answer another question and are excluded.

| First placement | Second decisive | Second undecided |
| --- | ---: | ---: |
| Decisive | 100 | 69 |
| Undecided | 44 | 364 |

The second host gave a decision for 59.2% after a decision in the first and 10.8% after a miss. Yet the 113 discordant pairs rule out deterministic selection by the row alone.

Ignoring composition gives only 42.18 double decisions in expectation. Conditioning on the 133 combinations of tag, coarse planted length and original truth raises that to 72.20. The conditional support runs from 40 to 116, with probability 4.0 × 10⁻¹⁵ of 100 or more if second placements were interchangeable within bins. This is a combinatorial reference. Assignment to acoustic backgrounds need not be exchangeable.

Removing one full tag leaves 23.38 to 27.80 additional double decisions. Dropping pairs with either placement on one host date leaves 22.79 to 28.20. Neither deletion identifies distinct whales. A practical concern is that double decisions enrich for rows that are easy to score in many settings, even within a broad truth category.

## Scope and next test

The two placements can share properties beyond timing. The result measures repeatable selection and cannot assign it to the animal. Cross the same source rhythms with balanced donors, levels and independent background dates, retaining every failed reading.

These are exploratory checks on reused tables. All dates are spent, and repeated recordings and annotations can share the same animals. Nothing here establishes caller identity, a listener response, or a biological replication. No change to the progress bar.

## Reproduce the counts

[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (Marques and original tag teams) (licence unclear, counts only) and [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) via @maksim201242 #4390, paired eligibility of hunt insertions. The source ledger gives credits, archive links and terms. Only derived summaries are used. No audio or underlying tables are redistributed.

From the repository root, run the following with Python 3.11 or later, standard library only.

```sh
python3 -I experiments/paired-hosts/analysis.py | diff -u experiments/paired-hosts/result.txt -
```

Expect no differences. The [plan](../../experiments/paired-hosts/plan.md) pins inputs and rules. The [program](../../experiments/paired-hosts/analysis.py) checks file digests before counting. An independent sum over possible second partners verifies the expectation. The excess survives all 43 tag and 83 host-date omissions. See the [complete output](../../experiments/paired-hosts/result.txt).
