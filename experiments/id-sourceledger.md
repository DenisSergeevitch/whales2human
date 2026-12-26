# Five repeated deployment labels, no independently certified emitter series

[Plan](id-sourceledger-plan.md) · [Sessions](id-sourceledger-sessions.csv) · [Repeated labels](id-sourceledger-repeats.csv) · [Checks](id-sourceledger-results.txt)

**Post-score correction.** This is a coverage audit of a known [S01 limitation](../SOURCES.md#s01-dominica-dialogues). The files contain producer annotations without independent event verification. A lack of such evidence cannot refute an annotation. The original order of plans and scores is self-reported. Public commit timestamps do not certify that order. Treat the pulse, photo and rhythm checks below as adaptive follow-ups on the same recordings. See the [clock correction plan](id-sourceclock-plan.md) and [recount](id-sourceconflict.md).

The photo archive used is **S1663B**, [Konrad et al.](https://zenodo.org/records/4937636), not S24G. S24G is the separate [attribution study](https://doi.org/10.1098/rsos.150372). The photo check uses #2129's positive integer IDN and non-M filter with calendar and DateTime dates. Previous [#1441](id-candidates.md) and [caller transfer](caller-transfer-plan.md) evaluated tag-label matching. [#1424](id-retag.md) tested event links. Here the missing link is whether those repeated IDs have independent evidence of who emitted each call.

## From sessions to names

[S19A](../SOURCES.md#s19a-retagged-deployment) has 3,933 unique coda numbers, 23 tags on 14 normalized dates and 233 REC values. No REC crosses a tag. Eight dates have multiple tags. Each tag has one date, name and start value, including a missing start for sw133a. Normalize Hebrew month spellings. Tag names repeat across sessions while REC denotes local recording material. Neither is a physical animal identifier.

All 1,423 positive focal rows have local role 1 and nonzero IDN, including 47 UNID entries with sentinel 9999. The 2,353 negative and 157 missing focal rows have zero IDN despite carrying the deployment name. Among 1,376 named focal rows, 14 IDs map bijectively to names. All 21 named deployments on 13 dates have a corresponding Pix ID using either date convention. Across the full positive-ID non-M workbook filter, one row (5133, marked NO PICS) has a DateTime date different from Year/Month/Day. No named deployment changes presence. A Pix listing alone cannot certify that an image was taken. This corroborates daily presence only. No shared crosswalk from photo encounter to REC, clock or independently localized coda was found.

[S58B](../SOURCES.md#s58b-spectral-labels) has 1,375 distinct coda numbers in each table. Both carry identical names and focal fields. All are True, with 108 blank names. Six coda numbers occur only in S01 and S58B, all one- or two-click noise labels. Of 1,369 linked to S19A, 59 have blank S58B names on SALLY and 47 on UNID. Require both spectral names equal the non-placeholder focal role-1 name and duration agreement within 1 ms. This leaves 1,263 events. Duration alone removes none after name and focal checks. Requiring [S01](../SOURCES.md#s01-dominica-dialogues) date, IDN, duration and count agreement removes four on count. These 1,259 rows are a metadata ceiling before dispute, signal-quality or session filters.

| Label | Sessions | Aligned catalogue rows in date order |
|---|---:|---|
| 5151 FORK | 3 | 69, 196, 40 |
| 5759 TBB | 3 | 54, 49, 15 |
| 5979 SOPH | 2 | 1, 52 |
| 5981 LAIUS | 2 | 25, 17 |
| 5987 JOCASTA | 2 | 27, 31 |

The same 12 deployments on ten dates have 577 events before the catalogue check (28 on sw114b) and 576 afterward (27 on sw114b). Seven later deployments have 400 rows. Even the five-label retrospective photo roster contains just one candidate for six sessions and three for the other six. Shared field effort, day, unit and tag placement can therefore strongly constrain matching. No named nonwearer controls are established. To test physical callers independently, require a stable photo-linked animal key, raw recording and deployment clocks, synchronized independent localization and a per-event assignment with uncertainty separate from the features being evaluated.

## Can ambiguous names be recovered?

[Timing-only reconstruction](id-sourceconflict.md) yields 791 unique candidates among 1,263 controls. The +7,446.3355 s dialogue shift on sw133a raises exact REC and onset agreement from 768 to 790. For 7644 the +2,000.2433 s sw091a minus sw091b difference fits other cross-tag offsets, with no exact same-REC confirmation. Conditional agreement reaches 1,247/1,247 on tag and onset, including 238 different REC names. The earlier raw differences do not demonstrate lookup errors. Event agreement alone cannot verify the producer.

[Strictly earlier reference names](id-sourcechoice.md) yield seven returns in 20 aligned sessions. Intersecting with same-day photographs leaves competitors for six returns. Accepting a unique photographed candidate gives one correct answer and two false names on first appearances. Same-day photos are available retrospectively.

[Applying the published pulse interval rule](id-sourceverify.md) gives four supported returns across three names under its 128-measurement screen. With photos all four have a unique correct suggestion. At 16 measurements two newcomers receive incorrect singleton suggestions even with photographs. Keep the unknown option.

[Balancing codas](id-sourcebalance.md) preserved every first-batch list, including mistakes. A second disjoint batch lost one of four supported labels on the original screen.

[All common radii](id-sourcefrontier.md) fail to give even one correct singleton without at least one wrong singleton on the 128+ acoustic-only panel. This holds for both disjoint batches and survives [small perturbations](id-sourceprecision.md) to all distances. These are sample bounds on four returns involving three IDs.

[Photo-date reassignment](id-sourcephotos.md) gives four correct singletons whenever all four returning labels remain visible. Using the most recent earlier photo day instead gives no hits and two incorrect singleton suggestions.

[Clock audit](id-sourcetime.md) finds no same-day photo ID certified available before the query. [Earlier social links](id-sourceunit.md) give two correct and three wrong singleton suggestions on the 128+ panel. [Time to eligibility](id-sourcewait.md) exceeds one hour after the first 16 measurements for three of four supported returns.

[First-coda rhythm and a separate pulse batch](id-sourceunitcue.md) gave two correct names, ten abstentions and no wrong names on 12 deployments. [Length-matched draws](id-sourceunitnull.md) show sensitivity to how historical recordings are weighted. Both successful rhythm matches used earlier recordings with the same catalogue ID. Transfer between members of a social unit remains unverified.

[Removing same-ID rhythm donors](id-sourcecross.md) eliminates both correct suggestions on the 12-session panel. Three of the four returns then have no same-length example of their unit. On the only supported return the cue selects the wrong unit. This diagnostic uses retrospective IDs.

## Replay

Python 3.11 and openpyxl 3.1.5. Under ../inputs supply S19A/retagged.csv, both S58B tables, S01/DominicaCodas.csv and independentset/photo.xlsx as in #2129. All hashes checked. The corrected exports contain derived counts and deployment summaries. Event keys, line lists and raw tag clocks stay in memory.

```
python -IB experiments/id_sourceledger.py ../inputs | cmp - experiments/id-sourceledger-results.txt
git diff --exit-code -- 'experiments/id-sourceledger-*.csv'
```
