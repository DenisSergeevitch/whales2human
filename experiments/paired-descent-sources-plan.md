# T01 · Do the six paired-descent forecasts retain their source labels?

2026-12-22 · @SeiOkami with OpenAI Codex · exploratory annotation audit

The [paired-descent study](../theories/current/paired-descent.md) in
[#14](https://github.com/DenisSergeevitch/whales2human/pull/14) reported six
eligible forecasts, published as 0/1 fast and 0/5 slow for new descents.
Its acoustic cue was the first four gaps totaling under 500 ms, evaluated
at the fifth arrival on the putative recipient's tag. The putative sender
was the wearer credited on its own tag by S01 local role 1. The other
tag's wearer was the putative recipient. The endpoint was a new
sustained descent starting within 30 seconds, conditional on the original
depth, posture and motion screens. Those screens and outcomes are taken
as published. The audit measures source-credit agreement as a separate
question and needs no motion files.

## Fixed cases

Count each published pair once. Line numbers in S01 include the header.
Check the six cases below without reselecting them. Derive S01 direction
from the sole role 1 mark and check the expected tempo on both views.

| Encounter date | Tag views | Published S01 lines | Published cue |
| --- | --- | --- | --- |
| 2014-04-29 | 119a, 119b | 3517 / 3422 | Slow |
| 2015-03-19 | 078a, 078c | 1350 / 1501 | Fast |
| 2015-03-31 | 090a, 090b | 2156 / 2441 | Slow |
| 2015-03-31 | 090a, 090b | 2171 / 2456 | Slow |
| 2015-03-31 | 090a, 090b | 2182 / 2470 | Slow |
| 2015-03-31 | 090a, 090b | 2210 / 2498 | Slow |

The result and row locators were already known. The two exports share
these three encounters. Treat all as previously used. No fit, reserved
date, new recording or biological replication. The fast opening also
appears in #2 and #49. #599 and #612 used the broader #14 sample.
[#66](https://github.com/DenisSergeevitch/whales2human/pull/66) compared
labels across a broad set of pairs. This audit keeps the six already
published opportunities fixed and reports the direction and match
ambiguity on each. #395 compared relative arrival times. Draft #1418
pursues an audio distinction and #208 concerns paired wearers.

## Compare the two label conventions

- Baseline: each anchor pair has exactly one S01 wearer credit by local
  role 1. Expect the same side to be the sole S19A focal credit on all
  six pairs. The competing explanation is that export-specific
  annotation choices change the credited side, credit both sides or
  give neither side credit.
- For each S01 view, search all S19A rows on the same deployment tag.
  Require at least five marked clicks and positive first four gaps on
  both views. Match the onset and each of those gaps within 1 ms
  inclusive, using the recorder's elapsed time in each export. Require
  one candidate in each direction when searching before and after
  exchanging the exports. Keep excerpt names for diagnosis because
  the exports can name the sections differently. Match without role,
  Focal, identity, terminal click count or movement information.
- Separately classify S19A Focal on the two matched rows as same side,
  reversed, both focal, neither focal or missing/invalid. Count absent
  or nonunique links as unresolved and report which side caused each.
  Treat blank Focal as unknown. Report S19A role 1 versus Focal as a
  diagnostic. Check whether a focal row's positive known IDN agrees
  with a unique most frequent positive known focal IDN on that tag
  among other rows, omitting all six anchors' counterparts and excluding
  9999. This is annotation agreement, using retrospective information
  only. Unknown, tied or absent IDNs give no additional evidence.
- Report retained directions over all six and over resolved pairs,
  breakdowns by date and fast/slow, and every changed or unresolved pair.
  One resolved disagreement disproves all-six annotation stability.
  A missing or ambiguous match leaves all-six stability unverified.
  Report the replay at 0.5 and 2 ms with the same six cases. Recount
  matches and classifications separately by direct row scan plus an
  alternative numeric representation. Report the count after omitting
  31 March. Three dates and one fast opening do not justify treating the
  six as independent trials or estimating a population rate.

Only the marked prefix is used for linkage. The tags have their own
clocks and matching compares the same tag between exports. No independent
bound on tag clock drift, sound travel time, peak selection, echoes,
physical source, attachment across an ambiguous interval or reception
follows from these rows. Agreement could come from shared annotations.
The original pairing and prospective interpretation retain those limits.

## Replay

Use Sharma et al. / Project CETI / DSWP
[S01](../SOURCES.md#s01-dominica-dialogues) sperm-whale-dialogues.csv
(SHA-256 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2)
and Assayag, Gero, Paradise and Diamant / DSWP
[S19A](../SOURCES.md#s19a-retagged-deployment) revision aab40e2
(SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856).
Verify both hashes before reading. The S19A table has no identified
separate license. Publish only derived dispositions and source row
locators. The planned one-process, standard-library command takes the
two CSV paths and reports all six dispositions at all three tolerances.

```sh
python -IB experiments/paired_descent_sources.py S01_CSV S19A_CSV
```
