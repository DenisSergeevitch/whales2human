# T-2922 · Seven clicks can flag 33 of 36 multi-row windows but split eight of 31 singles

**On the 2005 table, a model trained to detect multiple rows misses three of 36 but splits eight of 31 singles. The earlier partition rule misses 12 and splits two.**

[T-2167](id-partitionrisk.md) asked which exact partitions to accept.
[T-2172](id-riskmono.md) brought those rules to an older recording
collection. We asked the easier question of whether at least two rows
contributed, with no credit requirement for assigning individual marks.
This matters because [#2920](https://github.com/DenisSergeevitch/whales2human/pull/2920)
shows how informative simple click count can be in variable-length
mixtures. Here **all windows have seven marks**.

We trained the multiplicity model on the 146 retained May 2018 windows.
It combines the two variance scores, spectral centroid distance, gap
between partition costs and agreement of the spectral and level splits.
Only training rows determine scaling, class weights and coefficients.

| Rule on 67 earlier windows | False splits / 31 | Missed multiples / 36 | Balanced accuracy |
| --- | ---: | ---: | ---: |
| Multiplicity | 8 | 3 | 82.93% |
| Previous partition decision | 2 | 12 | 80.11% |
| Spectral variance alone | 4 | 26 | 57.44% |
| Level variance alone | 11 | 16 | 60.04% |

The model flags 32 of 35 doubles and the one triple as multiple.
It does not separate two from three. The extra sensitivity costs six
more false splits. Removing 18 February reverses the advantage,
79.92% vs 81.06%. The false split share ranges from 11.76% to 31.82%
over seven single-date omissions. Both requirements fail.

**Does the reference matter?** Component 59 changes from multiple
rows to a single catalogue name. In 226 three rows become two names.
Only 59 changes the binary answer. The same decisions give 84.64%
balanced accuracy by names with 8/32 false splits. These labels are
retrospective and can depend on acoustic features.

**Other transfers.** The model trained on 391 Remote windows gives
76.43% on the 2005 row target. May to Remote gives 76.00% vs 80.04%
for the earlier proposal decision. Removing undated blocks leaves
80/391 windows. Remote to May gives 83.95% vs 80.64%, but only five
examples remain outside 20 May and accuracy balanced by class falls
to 58.33% there. The 152 clipped May windows omitted by the parent
never enter this analysis. We do not infer population transfer,
continuous stream accuracy or a number of individual whales.

## Scope and checks

An independent Newton solver and separate implementation reproduced the decisions and date sensitivity. No threshold was tuned on 2005.

Validate same-animal repeats and true changes of caller against independently tracked sources.

[S04](../../SOURCES.md#s04-may-recordings), [S62R](../../SOURCES.md#s62r-remote-codas), [S07](../../SOURCES.md#s07-wham-clips), [S01](../../SOURCES.md#s01-dominica-dialogues) · @eugeneasib with OpenAI Codex · 25 December 2026 · [#2922](https://github.com/DenisSergeevitch/whales2human/pull/2922). [Plan](../../experiments/seven-mark-count/plan.md) · [Replay and credits](../../experiments/seven-mark-count/README.md) · [All counts](../../experiments/seven-mark-count/result.txt).
