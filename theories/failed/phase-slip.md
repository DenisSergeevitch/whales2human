# Of 243 long trains steady at four landmarks, only 83 stay within half a beat throughout the measured portion

T-5970 · [#5970](https://github.com/DenisSergeevitch/whales2human/pull/5970) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/31efade63329c089d751b70b6ddfb6970898875d/experiments/phase-slip/plan.md) · [Analysis](../../experiments/phase-slip/analysis.py) · [Output](../../experiments/phase-slip/result.txt) · Related [#5028](https://github.com/DenisSergeevitch/whales2human/pull/5028), [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250)

## Does steady pace at four landmarks keep each click within half a beat of a uniform train?

**The uniform grid holds 62 of 190 selected Gulf trains and 21 of 53 Pacific trains within half a beat. The majority criterion fails in every length panel.**

[#5028](https://github.com/DenisSergeevitch/whales2human/pull/5028) · [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) · [Ending guide](../current/ending-guide.md)

The [chirrup comparison](../current/chirrups.md) concerns pace at four places. A sequence can meet those four checks and still drift so far that an intermediate click is closer to the next or previous beat. We tested how often the printed clicks keep their beat numbers on a uniform grid joining the two ends of the measured portion.

| Sea and clicks | Before screen | Four medians pass | Half-beat pass | Mean passing under permutation | Pass share omitting one encounter |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gulf 36–60 | 251 | 139 | 56 | 50.98 | 36.84–42.02% |
| Gulf 61–120 | 93 | 51 | 6 | 6.61 | 8.16–14.81% |
| Pacific 36–60 | 120 | 44 | 20 | 18.69 | 42.42–51.28% |
| Pacific 61–120 | 32 | 9 | 1 | 0.46 | 0–14.29% |

Of 5,194 rows, 4,698 lie outside both length ranges. Following the parent's rule we discard the last eight gaps. The four medians of six gaps must each stay within a factor of 1.15 of the first. Even in the retained part, a Pacific row in encounter 219 departs by 8.13 beats. In the shorter Pacific panel, omitting this encounter lets the passing share rise just above half.

The control shuffles gaps within regions delimited by the measurement windows, preserving total duration, the gap collection and all four local medians. The observed counts stay near these descriptive reference means. The comparison does not test random timing. It shows why evidence for stable local pace alone cannot guarantee phase tracking.

## Scope and next test

The fitted beat uses the endpoint and the printed row may already include omissions or merged sources. This is not a test of a neural clock. Use independently tracked uninterrupted click trains and test a phase prediction from the early gaps, before the end is known.

These are exploratory checks on reused tables. All dates are spent, and repeated recordings and annotations can share the same animals. Nothing here establishes caller identity, a listener response, or a biological replication. No change to the progress bar.

## Reproduce the counts

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA PIFSC via NCEI) via @Tenischev #3250, cumulative phase on the long rows of @maksim201242 #5028. The source ledger gives credits, archive links and terms. Only derived summaries are used. No audio or underlying tables are redistributed.

From the repository root, run the following with Python 3.11 or later, standard library only.

```sh
python3 -I experiments/phase-slip/analysis.py | diff -u experiments/phase-slip/result.txt -
```

Expect no differences. The [plan](../../experiments/phase-slip/plan.md) pins inputs and rules. The [program](../../experiments/phase-slip/analysis.py) checks file digests before counting. Cumulative deviations and elapsed-time residuals agree exactly. A block shuffle keeps all four landmark medians intact. See the [complete output](../../experiments/phase-slip/result.txt).
