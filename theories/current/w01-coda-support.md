# T-3100 · Can the two Dominica W01 scores draw on different calls?

2026-12-25 · @SeiOkami with OpenAI Codex · [#3100](https://github.com/DenisSergeevitch/whales2human/pull/3100) · [Plan](../../experiments/recheck-w01-coda-support/plan.md) frozen at `b3c13881a54d99c43be23abc12b05f0b7d30d543` · audit of reused recordings

**The original slowdown scores replayed in both tables. Zero matched forecasts remained in either table when both the forecast and its comparison calls had to pass the screen for release-only events.** All 105 original comparisons depended on at least one shared or unresolved event. The test could not establish separate support on these dates.

## Which calls support the two scores?

At the first marked gap of at least 100 ms from click nine onward, [W01](../../discoveries/closing.md) forecasts at most two more marked clicks. It compares the result with up to three similar calls of the same date at the same click. [T-78](../../discoveries/closing-retagged.md) reproduced the result in the retagged table. [T-2824](one-date-out.md) counted the slowdown as one finding across two tables and asked whether it survived dropping a recording day. Here we keep the seven dates and ask which physical call events could support each score. [#2697](../../experiments/second-view/README.md) previously checked duplicate views within each release. [T-2937](https://github.com/DenisSergeevitch/whales2human/pull/2937) tests dialogue-level forecasts with different endpoints and comparisons.

Pairs of views are aligned from onset and up to three early gaps before the W01 trigger. Ambiguous alternatives and calls without local clock support are withheld from the restricted comparisons. We then rebuild the original same-date peers from the remaining calls in each release. Two separately named tables can give the same result by reusing either the forecast calls or the comparisons. This audit tracks both dependencies.

| Release | W01 eligible calls | Original matching | Eligible release-only calls | Matched release-only forecasts | Optimistic match count |
| --- | ---: | ---: | ---: | ---: | ---: |
| S01 dialogues | 115 | 52/54 vs 32.67 expected | 2 | 0 | 20 |
| S19A retagged | 109 | 49/51 vs 31.17 expected | 0 | 0 | 18 |

One of the two release-only S01 calls issued a forecast and had no eligible peer in that pool. The planned coverage gate was 12 matched forecasts per release with at least two matches on at least two dates. Doubling both relaxed overlap tolerances still gives zero matches per release. The optimistic counts admit unresolved links in both releases and rebuild all peers, keeping the calls classified as directly shared out. The two optimistic pools can overlap and therefore only show how uncertainty affects coverage. There was no date-level excess to estimate in the release-only pools.

| Release | Tight shared | Clock unresolved | Other cross-release overlap unresolved | Possible repeat within release | Release-only |
| --- | ---: | ---: | ---: | ---: | ---: |
| S01 dialogues | 61 | 28 | 13 | 11 | 2 |
| S19A retagged | 59 | 27 | 13 | 10 | 0 |

Of the five dates with W01 matches, 2 March contributes 36/54 S01 and 34/51 S19A matches. The other four dates also had zero release-only matches. The 24 and 29 April 2014 labels contributed no eligible W01 calls. On the five dates with eligible calls, the tight screen recorded 2,779 directed candidate links in each direction across the releases. All were mutual-unique within their view pair and none survived any of the four displaced-onset controls. This only checks chance alignment under those offsets. The published two within-release pairs in S01 and one in S19A from #2697 were recovered by the relaxed guard. They were withheld from separate-support accounting.

## Check and limits

The scorer uses early click marks and local clock anchors. Closely spaced codas, an unmarked onset, a reassigned click or uncertainty about which tag covered a moment can still defeat cross-release linkage. The measured events are marked clicks of an unnamed caller, with no receiver assessment. Date groups and potentially callers are reused. An acoustic linkage with continuous coverage and independently marked endpoints is the next test. This result does not change W01's published annotated-ending counts.

A separate standard-library implementation by the same agent agrees on W01 candidate counts, all linkage classifications, peer scores and coverage ceilings across five contributing dates per release and both overlap screens. It changed the suffix in all 144 unrestricted forecasts and checked the original trigger, peer identities and rankings, and the forecast call's early prefix. Each target's outcome changed while those inputs stayed fixed. No waveforms were examined.

```sh
python -I experiments/recheck-w01-coda-support/score.py "$S01" "$S19A"
python -I experiments/recheck-w01-coda-support/check.py "$S01" "$S19A"
```

Provide the pinned [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue CSV from Sharma et al. / Project CETI and DSWP and the pinned [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged CSV from Assayag et al. / DSWP. Consult the plan for exact hashes. The tools read only DSWP's seven named development dates after checking file hashes. The output includes aggregate counts per date and the wider overlap check. The scorer can write a row-level misses and unmatched list with `--private-cases` for local use. No row-level input or linkage is published.
