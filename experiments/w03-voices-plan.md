# Plan · Are W03's two voices two whales?

Frozen before the IPIs of any W03 row were computed or viewed. Owner: @siriusfreak. Agent: Claude Opus 5.5. Parent: [W03](../discoveries/paired-starts.md). Method from the voice marker audit ([#71](https://github.com/DenisSergeevitch/whales2human/pull/71)).

## Question

[W03](../discoveries/paired-starts.md) argues that one voice began a new rhythm before the other voice's second click could have reached it. The argument needs two different whales. If the "later voice" were a reflection of the earlier call (from the surface or seabed), or the same whale credited twice, then the negative margins would describe an echo delay, not a reply.

A reflection repeats the same clicks. It would carry the same pulse interval (IPI) and almost the same gaps as the original. A second whale usually has a different IPI, though two whales of similar size may match.

## Data and unit

- The 13 W03 opportunities from S01 (rows in [paired-starts.csv](paired-starts.csv), on 19, 26 and 31 March 2015). They are joined by `REC` + `TsTo` to the [S22](../SOURCES.md#s22-dswp-retagged-table) per-click IPI table. The 6 May 2018 opportunities (S04) have no IPI in S22 and abstain.
- Unit: one opportunity, a pair of rows on the same tag. Decisive pairs: rows 1784/1785 and 1917/1918, which have negative margins. Report all others descriptively.
- Coda IPI: median nonzero click IPI, excluding `65535`. ΔIPI = |IPI(earlier) − IPI(later)|. Gap difference: the largest absolute difference between corresponding gaps over the shared number of gaps.

## Decision rules

For each pair:

- **Distinct voices:** ΔIPI > 0.10 ms.
- **Same voice:** ΔIPI ≤ 0.05 ms.
- **Ambiguous:** anything between.
- **Echo-like:** same voice and gap difference < 2 ms.

**W03's two-whale premise is supported by voice** if both decisive pairs are distinct voices.

**Counterexample:** a decisive pair is echo-like. Its margin would then be better explained as a reflection delay.

**Unresolved:** a decisive pair with the same voice but not echo-like, or ambiguous. Two whales of one size, or one whale credited twice, remain possible.

Also report, as context:

- for each decisive row, the distance of its IPI to the tag wearer's signature (single-credit median, #71);
- the click-level IPI spread of each row;
- whether the tag that recorded the call has a link to another tag that day. On 26 March 2015 there is only one tag, so none is available.

## Already seen

W03's timing, margins and roles are public and have been reanalysed by #36, #43 and #57. #71 printed only that 25 of 26 W03 rows join to S22. It printed no W03 IPI value.

> **Link correction, 2026-12-21** (added after review; the plan text above is unchanged). The source this plan calls S22 is catalogued as [S19A](../SOURCES.md#s19a-retagged-deployment) (same file, SHA-256 `17b37605…`).
