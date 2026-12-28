# Centering improves batch ranking mainly for 5560 and loses two 5130 links

[Plan 9b6d6798c](id-pcmcenter-plan.md) · [Support](id-pcmcenter-support.csv) · [Individual choices](id-pcmcenter-decisions.csv) · [Summary](id-pcmcenter-summary.csv) · [Recount](id-pcmcenter-check.txt)

**The planned batch screen passed on reused dates.** In 15 supported
date pairs, centered scores selected 33 correct links among 98 issued
(33.7%) versus 12 (12.2%) at the same volume per pair. False links
when the query label was absent fell from 49 to 48 of 229 missing
slots. Omitting each query day retained 5–23 extra hits with zero
or one fewer absent errors. Both methods still made many mistakes.

| Unmasked panel | Issued / slots | Raw hits / errors | Centered hits / errors | Absent errors raw → centered |
|---|---:|---:|---:|---:|
| Forced |345 / 345|58 / 287|81 / 264|229 → 229|
| Equal budget |98 / 345|12 / 86|33 / 65|49 → 48|
| Same forward slots |98 / 345|10 / 88|30 / 68|49 → 49|
| Budget without mixed A and B components |28 / 253|6 / 22|8 / 20|12 → 14|
| Budget without mixed components anywhere |34 / 253|8 / 26|11 / 23|15 → 13|

The largest individual reference received 70 of 98 links under raw
ranking and 17 under centering. The overall gain depends heavily on
one gallery and one query label. In an additional concentration check,
excluding February 1 as reference day left 7 versus 6 hits on eight
answers. On 5560 queries centered hits rose from 5 to 27. Outside
5560 there were six hits on 57 centered answers versus seven on 56
raw answers. These subgroup volumes need not match.

**February 1 to 2 failed for the newcomer.** All eleven raw links
went to 196. Centering linked only 207 and 208 correctly to 193.
Both queries belong to mixed components. Clips 204 and 206 went
to 176 under the wrong label. All seven missing 5561 queries still
received false links, six into 5130. Excluding mixed components on
both days left 0/7 correct versus 2/7 raw, or 1/7 versus 2/7 if
also excluding mixed training components.

The seven supported masked date pairs gave 37 versus 18 hits in
72 answers from 178 slots with 25 absent errors each. Removing
mixed references and queries gave 10 versus 8 hits in 17 answers,
with four versus three absent errors. Also filtering training gave
9 versus 6 hits in 19 answers, with six versus four absent errors.

## Scope and verification

For each reference clip subtract its average logit across query-day
clips outside the current query's original #2141 component. A single
#2221 verifier fit per fold uses strictly pre-reference history.
Raw forward volume sets the equal budget. No winner or budget ties
occurred. March 2 has one query, so centering is impossible there.
All other raw maxima and forward decisions reproduced pcmhub.
A direct leave-component-out mean agrees with matrix calculation
within 1e-12. The recount independently verifies outside counts
and both selectors from exported logits.

This is a retrospective **batch** test. It uses other query clips,
including later clips, and should not be read as a forecast. Test
labels only define diagnostics and evaluation, including retrospective
mixed exclusions. Slots reuse the same queries. S07 boat crops
linked to S01 catalogue labels cannot verify emitters. A useful next
check would use a separate earlier cohort for the candidate offsets
and test the effect outside the February 1 reference day.

## Replay

Credit Paradise et al., DSWP and Sharma et al. [Sources](../SOURCES.md).
Python 3.11.6, NumPy 2.4.6 and scikit-learn 1.7.2. Use #2221
[inputs at 72e6cb5dc](https://github.com/alitsvin/whales2human/blob/72e6cb5dc720b636fbfd242a615eecc3fb029f7b/experiments/id-runoffmask.md) and pcmhub 5bd1356b4 with #2141 edges, #2215 witnesses
and #2218 shortlists under inputs.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -IB experiments/id_pcmcenter.py ../inputs ../research-id-runoff/experiments experiments/id-pcmhub-decisions.csv
python3 -IB experiments/id_pcmcenter_check.py | cmp - experiments/id-pcmcenter-check.txt
git diff --exit-code -- 'experiments/id-pcmcenter-*.csv'
```
