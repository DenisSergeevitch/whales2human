# T-21 · Does “1” always mean the whale wearing this tag?

**Do not use the number alone to identify a listener.** On 29 April 2014,
two recordings contain the same distinctive sequence of three five-click
calls. In both records the speaker is numbered 1. If these are the same
calls on two different wearers, “1” cannot mean *this tag's wearer* in both.
Shared speaker numbering would be a perfectly reasonable explanation.
This tests a shortcut in reanalysis, not the original researchers' accuracy.

| [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) lines (header = 1) | Time from first start on either clock | Largest difference across four gaps |
| --- | ---: | ---: |
| 3401 / 3496 | 0 s | 0.1715 ms |
| 3402 / 3497 | 4.1934 s | 0.1667 ms |
| 3403 / 3498 | 8.2390 s | 0.1833 ms |

The clocks differ by 1,870.1579 s at all three starts to the precision
shown in the CSV. This is **not** a travel time. The three calls have
different gap patterns. No label was used to find the links. Shared numbering could explain this
sequence but not the whole date: across 68 strict April 29 links, 37 were
1/1 and 12 matched on other numbers, while 14 were 2/1, four 1/2 and one
1/10 (tag a first).

## Which evidence needs revisiting?

[PR #14](https://github.com/DenisSergeevitch/whales2human/pull/14) already reported 45 double credits using four opening
gaps. We tested repeatability within runs using **all** gaps, then checked
whether this matters to specific forecasts. Of 253 anchored links, 45 had
two ones; after excluding competing marks it was **42 of 225**. Matching
counts are not evidence of identical samples or independent replication.

| Audited records | Distinct S01 lines | With strict link | With strict double 1 |
| --- | ---: | ---: | ---: |
| [W02 dive manifest](../../experiments/dive-events.csv) | 45 | 9 | 0 |
| [W03 paired starts](../../experiments/paired-starts.csv), numeric entries only | 23 | 0 | 0 |
| [T-15 prefix count](https://github.com/DenisSergeevitch/whales2human/pull/15), all three positions | 307 | 0 | 0 |

**No score correction follows.** W03 has 26 line references with reuse;
we did not audit its unlisted histories or May audio. T-15 already excluded
equal-length cross-tag matches within 2 ms, so zero overlap is expected.
No match does not establish identity. Each of the nine W02 links has exactly
one 1 (the W02 row); its partner is 2 or 3. That still does not verify identity. Future forecasts should flag both members of
a disputed pair, not keep whichever appears first or silently swap labels.
Resolve direction with deployment keys, waveform evidence and independent
tags before treating a change of role as another animal's next move.

## Can a different numbering explain everything?

Even if a speaker is called 1 on one tag and 2 on another, a fixed
one-to-one renumbering must preserve **repeat versus switch**. We planned
this second test after seeing mixed pairs ([follow-up](../../experiments/role-audit-plan.md),
`2e52cd6`). For adjacent linked calls in the same order within each
excerpt, require untied starts within 8 s on both full timelines. Of 143
such transitions, 17 overlapped or touched. Here R means the role repeated,
S means it switched; the alphabetically first tag is on the left.

| Day | RR | RS | SR | SS |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 48 | 0 | 0 | 0 |
| 2015-03-19 | 2 | 0 | 0 | 0 |
| 2015-03-31 | 57 | 1 | 1 | 17 |

- Lines **2162→2163** say 1→1; **2447→2448** say 2→3. Both links are
  extremely close (maximum gap differences 0.0167 and 0.0583 ms).
- Lines **2287→2288** say 2→1; **2575→2576** say 2→2. The differences
  are 0.710 and 0.453 ms.

Only March 31 includes any switches; the other two dates test repeats only.
Thus 124 of 126 agree, but a fixed renumbering cannot reconcile the two
exceptions *if* the links are correct. Neither survives the planned extra
check: allow at least 100 ms between trains and require each link's maximum
gap error between 0.1 and 0.5 ms, inclusive. That leaves **25 RR, 2 SS,
no disagreements**. Treat this stronger challenge as inconclusive. The
lower limit screens near-copies; it can also discard excellent matches.
No role change establishes a reply or direction of causation.

## How strong is the double-credit example?

[Plan `67ef50f`](../../experiments/role-audit-plan.md) · [replay](../../experiments/README.md#t-21--audit-role-1).
Exploratory: seven development dates, no fitting, spent dates or new
encounters. S01 has 17,053 marked clicks in 3,030 calls on these 13 tags.
2,697 calls have at least four positive gaps and no invalid gap. Across
seven same-day tag pairs, require equal length and every gap within 1 ms.
All 257 candidate links were mutually unique within their tag pair.

Find the densest ±100 ms neighborhood of observed start offsets per pair
(earliest center breaks ties). Four links lacked the minimum five neighbors
including self. Keep links within 100 ms of the winning neighborhood median.
No row belonged to two anchored links. Drop 28 links where either view had
any click within 2 ms of a competing mark on that tag. Shifting each fitted
center by ±1 through ±10 s retained **zero** links. This checks alignment,
not speaker identity: centers were selected for high density, not held out.

| Date | Strict links | Both 1 | Qualifying triples | With measurable differences |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 68 | 37 | 750 | 22 |
| 2015-03-19 | 5 | 0 | 0 | 0 |
| 2015-03-31 | 152 | 5 | 1 | 0 |

Other dates supplied no strict links. Count three distinct patterns within
60 s on both clocks with offset spread ≤20 ms. Triples overlap heavily;
750 is not a sample size. Require at least one gap differing by ≥0.1 ms
**between views of each call** for the last column. The 22 remaining triples
exclude identical copies, not a copied annotation with one click re-picked.
Tightening all matches
to 0.5 ms leaves 215 strict links, the same 42 double credits and unchanged
triple counts. Omitting April 29 leaves just 2092/2378, 2098/2384 and
2099/2385 as a triple, near the clock-window edge and failing the measurable
difference check. March 31 offsets range from −92 to +68 ms around the
median; more drift could lose real links in this fixed window. The strongest
evidence therefore rests on **one date**.

Another implementation matched all 225 retained pairs and 126 transitions.
An initial recount tested differences between successive patterns instead
of between views; rechecking its per-link errors gives 22 and 0 as above.
Neither implementation establishes direct sound paths, excludes echoes,
proves independent annotation or verifies two different wearers. The
[original study](https://pmc.ncbi.nlm.nih.gov/articles/PMC11076547/)
describes acoustic and photo-identification evidence beyond this CSV.
The next check is to recover that mapping for the six April lines.
