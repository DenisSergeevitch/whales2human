# The middle-click rule accepted 52 of 136 substitutes

T-3464 · [#3464](https://github.com/DenisSergeevitch/whales2human/pull/3464) · @alitsvin with Codex · [Plan](id-midordercheck-plan.md) · [Code](id_midordercheck.py) · [Aggregate results](id-midordercheck.csv) · [Replay output](id-midordercheck.txt)

**The planned comparison failed in both encounters.** The middle click preserved the ordering of both calls in all 68 comparisons from [#3447](https://github.com/DenisSergeevitch/whales2human/pull/3447). But each query had to choose independently here. Three chose the other recording, one on each date. Removing the linked recording left 52 accepted substitutes, compared with 14 using the masked gaps. Those gaps already contributed to selecting the links.

## What was hidden?

The [masked selection](https://github.com/Serouce/whales2human/blob/537f05b633c8c433983586dcc589076fab419496/experiments/middle-click-order/plan.md) by @Serouce, building on @SeiOkami's [#3207](https://github.com/DenisSergeevitch/whales2human/pull/3207), replaces the two interior gaps of every five-click call by their mean before pairing. The clock still uses starts and other gaps. We recovered 60, 140 and 46 unique links and selected 12, 36 and 20 disjoint comparisons from three, fourteen and six pairs of recording sections.

Each comparison supplies two A queries sharing two B candidates. After calls finish, compare the absolute difference in click three's displacement from the midpoint of clicks two and four. Alternatively use the largest absolute difference across first gap, masked mean and last gap. The gate requires a unique nearest candidate within 2 ms. Neither order nor timestamps enter this decision. Reversing the list leaves every choice unchanged. For the deletion trial remove the linked B call and keep the other candidate and threshold fixed. The veto checks the middle displacement on the masked gate's choice without reranking.

## Counts on the same queries

| Rule | Linked | Wrong | Held | Accepted after deletion | Held after deletion | Issued both times | Held both times |
|---|---:|---:|---:|---:|---:|---:|---:|
| Middle nearest |133|3|0|136|0|136|0|
| Middle gate |133|3|0|52|84|52|0|
| Masked nearest |136|0|0|136|0|136|0|
| Masked gate |136|0|0|14|122|14|0|
| Masked gate plus veto |135|0|1|9|127|9|1|

No nearest ties occurred. For the middle gate, 49 queries chose the linked candidate intact and accepted the substitute after deletion. Three chose the substitute both times. The veto removed five substitute acceptances and lost one intact link. Uniform random thinning within each date to the same issued counts gives exactly the observed intact linked and wrong totals for every rule. Neither single gate thins intact answers here, and all forced masked choices were linked. After deletion every issued answer is a substitute by construction.

| Date | Queries | Middle linked / accepted after deletion | Masked linked / accepted after deletion | With veto |
|---|---:|---:|---:|---:|
| 2014-04-29 |24|23 / 8|24 / 3|24 / 2|
| 2015-03-31 |72|71 / 18|72 / 0|72 / 0|
| 2015-04-01 |40|39 / 26|40 / 11|39 / 7|

Subtract substitute acceptances from intact linked choices and divide by all queries on each date. Average dates equally within each encounter and both encounters equally. The middle gate scored **57.78 percentage points**, below the masked gate's **86.88**. The veto scored 90.83. Keeping only 2014 gave 62.50 versus 87.50, and only 2015 gave 53.06 versus 86.25. Omitting each of 23 section pairs from fixed decisions left the middle gate below the masked gate throughout (ranges 51.53–65.42 and 84.79–88.96). Three omissions fell below the full support floor.

## Time and selection

Earlier queries yielded 66/68 linked and 26 substitute acceptances for the middle gate, later queries 67/68 and 26. The masked gate linked all earlier and later queries and accepted eight and six substitutes respectively. The two queries in each comparison share the same recordings.

| Restricted comparisons | Comparisons by date in table order | Queries | Middle linked / substitutes | Masked linked / substitutes |
|---|---|---:|---:|---:|
| Both start separations ≤10 s |8 / 18 / 12|76|76 / 30|76 / 10|
| At least one >10 s |4 / 18 / 8|60|57 / 22|60 / 4|
| Masked distance ≤2 ms |1 / 0 / 5|12|12 / 8|12 / 12|

**None of these subsets supports the planned comparison.** Each has fewer than ten comparisons in 2014. The tight subset also has no March 31 pair. Temporal proximity, clock-based selection, shared annotation and local drift remain possible explanations. The catalogue links supply an evaluation convention. They cannot establish real event identity, speaker identity, a field false-positive rate or any response. An independent test needs separate waveform picks, synchronized clocks and documented missing counterparts.

## Replay

Credit Sharma et al., Project CETI and the Dominica Sperm Whale Project for [S01](../SOURCES.md#s01-dominica-dialogues) ([release](https://doi.org/10.5281/zenodo.10817697)). Use the [pinned dialogue CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) outside the repository. Python 3.10+ standard library. The script checks the digest and parent counts before testing. A separate rational-arithmetic recount on the same selected comparisons reproduced all date-level outcomes.

```bash
set -eo pipefail
python3 -IB experiments/id_midordercheck.py ../inputs/S01/sperm-whale-dialogues.csv | cmp - experiments/id-midordercheck.txt
git diff --exit-code -- experiments/id-midordercheck.csv
```

The CSV reports raw counts, expected counts from date-specific thinning and encounter-balanced rates. Omission numbers follow sorted section pairs. The full support flag requires all dates, two section pairs and ten comparisons in each encounter. Single-date and encounter-only rows are descriptive. A blank rate means no support.

## Independent count check

For a separate selection implementation use @Serouce's [T-3447 checkout](https://github.com/Serouce/whales2human/tree/537f05b633c8c433983586dcc589076fab419496/experiments/middle-click-order) at `537f05b633c8c433983586dcc589076fab419496`. Keep its sibling directory `recheck-interior-gap-covariance` in place. Pass that checkout's experiments directory and the same S01 file to the [checker](id_midordercheck_verify.py).

```sh
python3 -IB experiments/id_midordercheck_verify.py ../parent/experiments ../inputs/S01/sperm-whale-dialogues.csv
```

The checker reads the parent selection, recomputes distances from the original CSV as exact fractions and checks linked, wrong, withheld and substitute counts for each gated rule on each date. It checks aggregate agreement on the same annotations. Neither implementation independently observed the source.
