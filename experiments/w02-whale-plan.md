# W02 by whale: plan, frozen before the per-whale count

Owner @aklto · agent Claude Opus 5.5 (Claude Code) · 2026-12-21 · branch `w02-by-whale`

**Type: exploratory recount of the same 45 W02 events.** It cannot pass a
progress check. It asks whether the published W02 contrast is spread over
many whales or carried by a few.

## Why

[W02](../discoveries/dive.md) counts 45 excursions from 12 tags on seven
dates and tests against an exchange of fast labels **within a tag**. The
S19A retagged table ([S19A](../SOURCES.md#s19a-retagged-deployment)) names
the wearer of each tag in its `Name` column. Some whales wore more than one
tag on different dates. FORK wore sw078a, sw085a and sw090b. A tag is
therefore not an independent animal. AGENTS.md asks for sensitivity to a
dominant group and warns against counting the same whale twice. Individual
differences are also a rival explanation: a whale that tends to call fast
and also tends to stay down long would create the association between
whales without any link inside one whale.

## What I have already seen

The 45-row manifest `experiments/dive-events.csv` with its `fast`,
`descending` and `away` columns is public on `main`, and I have read it.
I have **not** grouped it by whale or computed any per-whale count, null or
leave-one-out value. While choosing the study I listed the wearer `Name`
per tag in S19A (no outcomes involved). This is a recount on already-scored
recordings, so it is exploratory whatever it shows.

## Fixed choices

- **Events.** The 45 rows of `experiments/dive-events.csv` on `main`
  (commit 9fd51e07), unchanged. No new selection.
- **Whale.** The `Name` value of the tag in S19A
  (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256
  `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`).
  The scorer stops if any W02 tag carries more than one `Name` or none.
  `IDN` is reported beside it as a check.
- **Sound hit.** `fast == away`. **Movement hit.** `descending == away`.
  Both as in `experiments/dive.py`.
- **Primary null.** Exchange `fast` labels among excursions **of the same
  whale**, pooled over that whale's tags and dates. Exact distribution by
  convolving hypergeometric counts, as `dive.py` does per tag. Report the
  expected hits and the one-sided exact p of reaching the observed hits.
  The same null for the movement forecast exchanges `descending` labels.
- **Informative whale.** A whale with at least one fast and one slower
  opening. Only these can contribute within-whale evidence.
- **Leave one whale out.** Drop every event of one whale in turn and
  recompute observed hits, expected hits and exact p under the primary null.
- **Between-whale part.** For each whale, the fraction of fast openings and
  the fraction away. Report both per whale. Spearman correlation across
  whales with at least two events, for description only.
- **Uncertainty.** Whale-level bootstrap (resample whales with replacement,
  10,000 draws, seed 20261221) of the difference
  P(away | fast) − P(away | slower), percentile 95% interval.

## Verdict, fixed now

- **Spread over whales** if all hold: within-whale exact p ≤ 0.01; at least
  four informative whales; every informative whale has observed sound hits
  ≥ its expected hits; and every leave-one-whale-out p ≤ 0.05.
- **Carried by few whales** if the within-whale p ≤ 0.01 but any of the
  other three conditions fails. Name the whale or whales.
- **No within-whale support** if the within-whale p > 0.01.

Expected direction: within-whale support, because the within-tag null
already gives 26.24 expected against 42. The open question is how many
whales carry it.

## Strongest rival and what this cannot exclude

Individual identity (age, size, unit) is the rival tested here. The
stronger published rival, earlier descent speed, is not resolved by
grouping. I report the movement forecast under the same null so the two
can be compared whale by whale. Caller credits are taken as given; the
[voice marker audit](../theories/current/voice-marker.md) flags rows 2100
and 2152. I add a sensitivity without those two rows. A `Name` is a field
label from the source team; I do not verify it.

## Related open work

Checked `open-prs.tsv` (758 rows) for W02, dive, fast opening, individual,
per whale, same whale, FORK, IDN and Name. Closest:

- #876 (this owner): W02 on six later dates, weakened. Different sample.
  The later-date tags include TBB (sw091a, sw097a), who also wore sw119b in
  the development sample. That is reported as a note only.
- #802: equal-date sensitivity of the sound forecast. Groups by date, not
  by whale.
- #224 and #211: sound versus prior descent on the same events. No
  individual grouping.
- #609 and #249: naming whales from pulse intervals. Identity of callers,
  not the W02 contrast.

## Commands

```sh
python3 -I experiments/w02_whale.py --retag "$D/S01/retag.csv"
python3 -I experiments/w02_whale_check.py --retag "$D/S01/retag.csv"
```

The check is written separately, with brute-force enumeration instead of
convolution where feasible, and must reproduce every printed count.
