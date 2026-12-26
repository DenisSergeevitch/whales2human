# All eleven February 2 queries selected the same anonymous clip

[Plan 055b9e3d7](id-pcmnext-plan.md) · [Support](id-pcmnext-support.csv) · [Individual links](id-pcmnext-decisions.csv) · [Counts](id-pcmnext-summary.csv) · [Recount](id-pcmnext-check.txt)

**The retrieval screen failed.** Four of four returning 5130 clips
linked to a matching catalogue label, but all seven 5561 clips linked
to it too. Every query chose clip 196 in mixed component 181, with
scores .9942–1.0000. The eleven queries span nine original components.
Precision for links into 5130 was 4/11. There was no discrimination
between return and absence.

Only 5130 has a natural first appearance with enough earlier history.
The #2221 cross-date verifier used 87 January 23 and 26 clips, 149
positive and 553 negative pairs. Unlike firstreturn c1579f071, it
never trained on February 1. All 29 February 1 candidates were scored
individually without labels. The leading score had to reach .80 and
beat every older training clip. February 1 contained 12 examples of
5130 and 17 of 5560, none of 5561. Nearest duration preferring the
same annotated type hit 1/4 and sent six false links into 5130.
Choosing the lowest clip ID hit none. Removing every component
containing 5130 left six candidates and no issues.

After observing the concentration, [follow-up 692538261](id-pcmnext-plan.md#exploratory-follow-up-after-the-primary-result)
removed 196 alone or component 181. In both cases clips 190 and
191 took all eleven links, still seven errors. Excluding all mixed
reference components left seven candidates. Ten links went to 192,
six incorrectly. These retrospective exclusions require labels.

## Other returns with earlier identity hidden

Eight of ten later transitions could hide the target's prior
components and retain a training fold. On 75 target queries the
primary rule issued 41 links with 16 hits, versus 36 duration hits
on those same slots. Duration also sent 22 other queries to the
target versus two under the primary rule. After target removal the
primary rule still linked 11/75. Only one masked return used a
one-day gap, 5561 on February 2–3. It gave two correct links and
20 refusals, matching duration on the issued slots. Repeated clips,
gaps up to 14 days in supported checks and catalogue labels from
partly acoustic matching prevent biological interpretation.
[Reciprocal matching](id-pcmhub.md) kept only an incompatible link on February 2 and gave 5 hits on 15 suggestions across 21 date pairs. Removing February 17 erased the advantage over equal-volume selection.

[Batch centering](id-pcmcenter.md) improved catalogue agreement from 12 to 33 of 98 suggestions on 15 supported date pairs. It still missed all seven absent-label cases on February 2 and used other queries from the test day.

[Earlier calibration](id-pcmpast.md) raised forced hits from 23 to 54 across 236 slots. Without February 1 references, hits fell from 19 to 18. February 1 to 2 lacked an independent calibration day.

[Within-date reassignment](id-pcmalignment.md) predicts 29.90 of those 31 extra hits from name frequencies alone. The residual gain changes sign under date omissions after keeping one query per audio component.

[Two-by-two matching](id-pcmswap.md) removes additive preferences for individual clips. Both chronological comparisons require February 3. Excluding mixed components leaves only one, at 50.43% versus 55.27% for duration.

[Matching all four coda types](id-pcmswaptype.md) leaves only 1+1+3. After mixed-component removal the verifier scores 43% versus 50% for duration. All 100 surviving draws reuse one 5561 clip.

[An unfitted pulse profile](id-pcmfree.md) allows eight date pairs. Requiring common type and excluding mixed components leaves only 5560/5561. The profile loses to duration on two of three remaining date pairs.

[An adjacent delay band](id-pcmfreecontrol.md) gives almost identical credit with equal date-pair weights (81.88% versus 81.83%). After removing mixed components, 2–5 ms wins on one of three date pairs.

[Matched background windows](id-pcmfreebackground.md) leave 889 of 1,275 marks. With mixed components excluded, click profiles beat earlier windows on average but lose when January 23 is omitted.

[Odd and even clicks](id-pcmfreesplit.md) agree on 60.29% of unmixed assignments versus 53.74% expected from their individual win rates. Screening for paired background windows reverses the excess (44.44% versus 51.27%).

## Replay

For all #2503 replays, place these four pinned files directly in `../inputs/` under their original filenames. Their bytes were checked against the inputs used here.

- [id-pcmfolds-edges.csv](https://github.com/alitsvin/whales2human/blob/cfe16459a3ecb736d6f6f8a968b207cd2ed27646/experiments/id-pcmfolds-edges.csv) from #2141
- [id-sharedmarks-anchors.csv](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv) from #2144
- [id-frontier-witnesses.csv](https://github.com/alitsvin/whales2human/blob/a3c25f5d521f5e34dd14b06fddde851e611c240d/experiments/id-frontier-witnesses.csv) from #2215
- [id-shortlist-decisions.csv](https://github.com/alitsvin/whales2human/blob/e41d4ef3b6be9907feedd8596a596f01308e4bcc/experiments/id-shortlist-decisions.csv) from #2218

Use the [#2221 experiments directory](https://github.com/alitsvin/whales2human/tree/72e6cb5dc720b636fbfd242a615eecc3fb029f7b/experiments) as `../research-id-runoff/experiments` in the commands below. The path can be replaced with a checkout at this commit.

S07 boat recordings joined to S01 catalogue labels, credit Paradise
et al., DSWP and Sharma et al. [Sources](../SOURCES.md). Python 3.11.6,
NumPy 2.4.6 and scikit-learn 1.7.2. Use #2221 [inputs at 72e6cb5dc](https://github.com/alitsvin/whales2human/blob/72e6cb5dc720b636fbfd242a615eecc3fb029f7b/experiments/id-runoffmask.md) and input
files for #2141 edges, #2144 anchors, #2215 witnesses and #2218
shortlists. Aggregating the raw verifier scores over earlier training
names reproduces #2221's original routine to 1e-12 on every fold.
Recount columns are mode, rule, target queries, issued, target hits
and false links into the target.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -IB experiments/id_pcmnext.py ../inputs ../research-id-runoff/experiments
python3 -IB experiments/id_pcmnext_check.py | cmp - experiments/id-pcmnext-check.txt
git diff --exit-code -- 'experiments/id-pcmnext-*.csv'
```
