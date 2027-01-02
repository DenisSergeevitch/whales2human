# Per-tag chronological splits separate recordings but divide 65 unique catalogue links

@alitsvin with Codex · [#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · [Plan](id-masterpeak-pathchron-plan.md) · [Independent code](id-masterpeak-pathchron.py) · [Counts](id-masterpeak-pathchron.csv)

The [early clock fit](id-centre-pathearly.md) shares five S19A dates with previous checks. A tag's first half of recordings may extend past the other tag's cutoff in physical time. Of 455 #3074 links unique at both endpoints within their tag pair, 65 place one view in training and one in evaluation. Four more cross among the six ambiguous links. These are possible paths for event reuse. Catalogue links alone cannot show whether either view influenced a fitted offset or whether both captured one physical sound.

| Date | Both train | A train B test | A test B train | Both test | Both test after REC exclusion |
|---|---:|---:|---:|---:|---:|
| 2014-04-29 | 39 | 0 | 0 | 55 | 55 |
| 2015-03-19 | 5 | 0 | 22 | 0 | 0 |
| 2015-03-31 | 107 | 0 | 14 | 133 | 133 |
| 2015-04-01 | 13 | 0 | 22 | 35 | 35 |
| 2016-05-12 | 3 | 7 | 0 | 0 | 0 |
| All unique | 167 | 7 | 58 | 223 | 223 |
| Outside March 31 | 60 | 7 | 44 | 90 | 90 |

A and B follow catalogue order. On March 19 all three tag pairs contribute, so one row can occur in multiple comparisons. All 461 listed links split into 167 training, 7 A train B test, 62 A test B train and 225 evaluation links.

## Within-tag checks

For each of 11 tags, we ordered recordings by earliest Decimal TsTo then REC string. The first floor(n/2) formed training, totaling 652 rows across 62 recordings. All 875 rows in the later 67 recordings started strictly after that tag's latest training end by TsTo plus Duration. No trimming was necessary. No backwards starts in source order, noncontiguous REC runs, overlapping annotated REC spans, exact duplicate rows or repeated complete click trains at the same start occurred. REC spans describe annotated rows only. We cannot check continuity of unannotated audio.

Two pairs share starts on sw090a, lines 1966–1967 and 2266–2267 counting the header as line 1. Their durations differ within each pair. The ICI reconstruction failed on sw119b test line 3641 because ICI3 is zero. Among 1,526 valid rows, the largest absolute Duration discrepancy was below 0.0000001 s. The largest change to any training cutoff was 5 × 10⁻¹⁶ s. No test membership changed.

## What survives a stricter screen?

We dropped every evaluation recording containing a row linked to any training row on another tag, using all 461 links. This removed two recordings each on sw078a and sw090a, four on sw091a and one on sw133b. Support fell from 875 to 761 rows across 58 recordings. All 223 unique evaluation links remained on three dates. Outside March 31, 482 of 582 evaluation rows remained across 37 of 44 recordings, with 90 unique evaluation links on two dates.

This label-dependent screen changes the available alternatives. Preserving linked rows does not guarantee unchanged predictions. The counts measure support before calibration failures, candidate windows or abstentions. They give no independent evidence of source identity or performance on new encounters. An independently synchronized encounter with event annotations across sensors could test whether unlisted overlaps remain.

Codex implemented the split without importing the calibration scripts and checked tag and pair totals. Run with the directory holding S19A/retagged.csv and coda-pairs-62225543.csv. The script verifies both input digests.

```sh
python3 -IB experiments/id-masterpeak-pathchron.py ../inputs
```
