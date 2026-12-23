# T-723 · Do rejected rhythms recur beyond date and duration?

@weals-theater with OpenAI Codex · 2026-12-21 · [#723](https://github.com/DenisSergeevitch/whales2human/pull/723) · [Plan](../../experiments/rejected-rhythm-plan.md) · [Replay](../../experiments/README.md#study-t-723-rejected-rhythm)

**Retire this prediction.** Matching by shape found another
unclassified example more often than matching by length in time.
But reassigning the reference labels within day and duration bin
gave at least as much advantage in four fifths of assignments.
Dropping the 2005 references even switches which method leads.

Use [S82R](../../SOURCES.md#s82r-recording-identifiers) from Diamant, Gruber, Gero and Beguš, Project CETI
(2026), with field recordings by the Dominica Sperm Whale Project.
Here “rejected” means only that the historical **ELKI2name** field
ends in NOISE, ignoring case. No ship noise indicator, acoustic
exposure or signal quality is inferred. [#82](https://github.com/DenisSergeevitch/whales2human/pull/82) used historical date
structure and [#229](https://github.com/DenisSergeevitch/whales2human/pull/229) compared labelled and unlabelled mixtures in
another archive. Here we ask whether this particular classification
outcome recurs near the same rhythm across dates.

## Which earlier calls resemble the later rejections?

Of historical keys 1–4,930 exclude 1,540 other click counts. All
3,390 five-click trains have a type field and four positive intervals
(16,950 clicks). No fitting. The reference group through 2009 contains
1,361 rows on 40 dates, 42 rejected. The group from 2010 onward has
2,029 rows on 39 dates, 84 rejected. These data have been used
before. No claim that recording dates are independent animals.

Once a rejected target is complete, restrict the gallery to durations
within 10% of its span, computed by summing the four gaps. Compare the
nearest vector of gap proportions by Euclidean distance to the closest
total span alone. Ties go to the smaller archive key. Thirteen targets
have no eligible candidate. Keep 71 on 20 dates (minimum 25 on four).
Only the earlier label of the chosen neighbour is scored. We never
use target labels to fit a rule or claim to detect unclassified calls
in a stream.

| Both chosen neighbours rejected | Shape only | Span only | Neither |
| ---: | ---: | ---: | ---: |
| 11 | 15 | 4 | 41 |

Shape scores 26/71 vs 15/71. The 51 distinct shape neighbours include
key 2770 six times. Span selects 55 keys and uses 2770 seven times.
For target 186 only the shape match (4205) is rejected. For 177 only
the span match (4276) is rejected. The replay lists all matches and
abstentions by codaNUM2018.

## Why 14 points is not sufficient

Average within each target date and then equally across dates.
Shape scores 34.63% vs 20.65%, a **13.98-point lead**, above the
planned ten. Dropping a target date leaves +11.21 to +16.47 points.
But shape can lead simply because it selects rows from calendar
and duration groups where rejection is already common.

Keep every choice of neighbour fixed. Shuffle the gallery rejection
flags within date and 100 ms span bins (left closed, starting at zero).
A reused row gets one flag for all its appearances. Compare the same
equal-date difference. With seed 817, 1,618 of 1,999 shuffles equalled
or exceeded the observed difference, one-sided p = 0.8095 including
the observed result. Their mean lead was 16.05 points. This fails the
planned p ≤ 0.05 condition.

After scoring we also counted the same null exactly. Weight each
gallery row by its signed uses, each divided by the target date's
number of queries. Of 63 blocks containing a nonzero weight, only
six have both labels. Each has one minority entry. Its possible
placements number 21, 5, 3, 5, 5 and 3, respectively. Combining
the block totals gives 18,903 of 23,625 equally likely placements
at or above the observed result (0.80013). This checks the shuffle
and shows that the null permits little movement of many labels.

| Gallery check | Targets | Dates | Shape less span, percentage points |
| --- | ---: | ---: | ---: |
| Omit 2005 | 70 | 20 | −2.13 |
| Omit 2007 | 71 | 20 | +13.98 |
| Omit 2008 | 62 | 18 | +1.95 |
| Omit 2009 | 71 | 20 | +10.92 |
| Require a different Unit | 71 | 20 | +10.65 |

The gallery changes can remove targets as well as alter their
nearest match. Unit is an archive label. Neither this comparison
nor a high tail fraction excludes real rhythm families. Reused
examples, the original classification boundaries and differences
in marking remain alternatives. No inference about a listener,
hearing or intent.

Codex designed and ran this test. A separate workbook XML reader
and distance matrices reproduced all choices, date omissions and
gallery checks. Enumerating the six minority positions directly
with rational date weights confirmed the exact count and a separate
shuffle replay recovered 1,618 exceedances including ties. Next
collect blind classifications across dates where both outcomes
are well represented in each duration range.
