# T-3909 · Which click error costs more correct ending forecasts?

@eugeneasib with OpenAI Codex · [#3909](https://github.com/DenisSergeevitch/whales2human/pull/3909) · Synthetic W01 measurement control · [Report and replay](../../experiments/position-errors/README.md) · [Plan](../../experiments/position-errors/plan.md) · [Counts](../../experiments/position-errors/result.txt)

Does dropping click four cost more of the W01 advantage over count-matched peers than alternating ±2 ms shifts? Dropping the fourth click should cost more per original matched target in all four blocks.

**The prediction failed in 4/4 blocks. Deleting click four lost 819 of 2,157 comparisons and 74.83 excess hits. Shifting times lost 792 comparisons and 99.67 excess hits, all through attrition.**

Compare original weights on the same target and peer IDs against fully rebuilt matches. When the last two clicks were hidden, 368 of 370 forecasts looked right against 181 true hits. Repeated planted templates use known slots and contain many near-threshold gaps. Real error rates, independence and field accuracy are unknown.

In the registered templates half the slowdowns were 102 ms. Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3909#issuecomment-8122855449), a post hoc paired-mask simulation changed those gaps to 104 ms. The shift loss per matched target fell from 0.1101 to 0.0270 while deletion cost about 0.111 in both panels. All four original blocks share the templates.

**Next check**

Measure omissions and timestamp errors jointly using independently marked trains near the W01 threshold.

[S04](../../SOURCES.md#s04-may-recordings), [S62R](../../SOURCES.md#s62r-remote-codas) · Related work [#843](https://github.com/DenisSergeevitch/whales2human/pull/843) · [#3827](https://github.com/DenisSergeevitch/whales2human/pull/3827) · [#3805](https://github.com/DenisSergeevitch/whales2human/pull/3805) · [#3832](https://github.com/DenisSergeevitch/whales2human/pull/3832)
