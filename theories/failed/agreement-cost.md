# Requiring both audio votes costs 242 picture-positive selections to remove 31 control selections

T-5968 · [#5968](https://github.com/DenisSergeevitch/whales2human/pull/5968) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/778f654a8b62e37f160f81b176b1e3e8ff55c327/experiments/agreement-cost/plan.md) · [Analysis](../../experiments/agreement-cost/analysis.py) · [Output](../../experiments/agreement-cost/result.txt) · Related [#4066](https://github.com/DenisSergeevitch/whales2human/pull/4066)

## What does requiring two audio votes cost on picture-positive rows and their own comparison windows?

**Among 777 paired trials, two audio votes select 260 candidates and 10 controls. Astra alone selects 502 and 41. Joint voting needs a control cost of at least 242/31 to tie or lead.**

[#4066](https://github.com/DenisSergeevitch/whales2human/pull/4066)

The [buzz list](../../tools/whale-buzzes.md) gives two audio judgments on windows placed around a candidate and on comparison windows elsewhere along the same track. Requiring both may save review time. How much candidate yield does that sacrifice?

Of 1,848 comparison records, 805 belong to the audio test. Twenty-eight were used during setup, leaving 777 unique candidate and control pairs on 91 recording dates. Only a vote at the target time counts. A vote elsewhere in the clip earns nothing.

| Audio rule | Candidate | Control | Difference at equal cost | Candidate alone / control alone in a pair |
| --- | ---: | ---: | ---: | ---: |
| Both | 260 | 10 | 250 | 255 / 5 |
| Astra | 502 | 41 | 461 | 478 / 17 |
| Gemini | 312 | 115 | 197 | 267 / 70 |
| Either | 554 | 146 | 408 | 454 / 46 |

Joint voting loses the equal-cost comparison. It does sometimes select the comparison window without the candidate, including once on 18 December 2018. Each candidate earns one. Each control costs c. The binding comparison for joint voting is 260 − 10c ≥ 502 − 41c, requiring c ≥ 7.81 approximately. Omitting 6 July 2020 raises the threshold to 114/13 (8.77), the smallest price protecting the choice in every deletion.

Real controls can contain other activity. Conversely the candidate labels come from a picture screen. These counts determine a tradeoff within this review list, without establishing which windows contain a hunt.

## Scope and next test

The picture-defined candidates and same-track windows are proxies. Astra also read pictures, so the highest utility is not evidence of superior accuracy. Repeat the decision analysis on blinded, independently labeled targets and controls with costs chosen by the reviewing team.

These are exploratory checks on reused tables. All dates are spent, and repeated recordings and annotations can share the same animals. Nothing here establishes caller identity, a listener response, or a biological replication. No change to the progress bar.

## Reproduce the counts

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (University of New Hampshire and JASCO, NOAA NCEI) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) (J. Miksis-Olds, UNH, JASCO and NOAA NCEI, ONR N00014-20-1-2312, N00014-23-12767 and N00014-24-12740) via @lemonleks, paired audio votes in #4066 buzzes and controls. The source ledger gives credits, archive links and terms. Only derived summaries are used. No audio or underlying tables are redistributed.

From the repository root, run the following with Python 3.11 or later, standard library only.

```sh
python3 -I experiments/agreement-cost/analysis.py | diff -u experiments/agreement-cost/result.txt -
```

Expect no differences. The [plan](../../experiments/agreement-cost/plan.md) pins inputs and rules. The [program](../../experiments/agreement-cost/analysis.py) checks file digests before counting. The score comparison was rechecked at every crossing and between crossings. Across 91 date omissions the robust threshold is 114/13. See the [complete output](../../experiments/agreement-cost/result.txt).
